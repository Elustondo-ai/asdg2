"""Live GitHub Issues and Projects adapter for the Planner, built on the product's Project Plan Sync transport.

It reuses `cli_plan_github.GitHub` from the product for authentication (GH_TOKEN, GITHUB_TOKEN or `gh auth`),
bounded HTTPS without redirects, GraphQL error handling, pagination and Project lookup. It never creates a
Project and never deletes anything. Read failures become GitHubUnavailable; write failures GitHubWriteFailed.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'asdg/scripts/lib'))
from cli_files import Conflict  # noqa: E402
from cli_plan_github import FIELD_FRAGMENT, GitHub  # noqa: E402
from github_sync import DISPLAY, STATUSES, GitHubUnavailable, GitHubWriteFailed  # noqa: E402

PROJECT_URL = re.compile(r'https://github\.com/(users|orgs)/([A-Za-z0-9-]+)/projects/([1-9][0-9]*)(?:/views/[0-9]+)?/?')
REPOSITORY = re.compile(r'[A-Za-z0-9-]+/[A-Za-z0-9_.-]+')
KINDS = {'Status': 'SINGLE_SELECT', 'Order': 'NUMBER'}  # Every other Planner field is TEXT.
COLORS = ('GRAY', 'PURPLE', 'BLUE', 'YELLOW', 'ORANGE', 'RED', 'GREEN')
NAMES = {display: logical for logical, display in DISPLAY.items()}
VALUES = '''__typename
  ... on ProjectV2ItemFieldTextValue { text field { ... on ProjectV2Field { name } } }
  ... on ProjectV2ItemFieldNumberValue { number field { ... on ProjectV2Field { name } } }
  ... on ProjectV2ItemFieldSingleSelectValue { name field { ... on ProjectV2SingleSelectField { name } } }'''


def parse_target(repository, project_url):
    """The exact repository for Issues and the exact Project, or ValueError explaining the expected form."""
    if not isinstance(repository, str) or not REPOSITORY.fullmatch(repository):
        raise ValueError('The repository must be OWNER/REPO, for example Elustondo-ai/asdg2-sandbox.')
    match = PROJECT_URL.fullmatch(project_url or '')
    if not match:
        raise ValueError('The Project must be a URL like https://github.com/orgs/OWNER/projects/N or https://github.com/users/OWNER/projects/N.')
    kind, owner, number = match.groups()
    return {'repository': repository, 'owner': owner, 'number': int(number), 'project': f'https://github.com/{kind}/{owner}/projects/{number}'}


def _number_text(value):
    return '' if value is None else (str(int(value)) if float(value).is_integer() else str(value))


class LiveGitHub:
    def __init__(self, repository, project_url, client=None):
        self.target = parse_target(repository, project_url)
        self.client = client or GitHub()
        self._project, self._fields, self._nodes, self._items, self._created = None, {}, {}, {}, set()

    def identity(self):
        return {'repository': self.target['repository'], 'project': self.target['project']}

    @staticmethod
    def _read(call):
        try:
            return call()
        except Conflict as error:  # Includes the product's GitHubRejected.
            raise GitHubUnavailable(str(error)) from None

    @staticmethod
    def _write(call):
        try:
            return call()
        except Conflict as error:
            raise GitHubWriteFailed(str(error)) from None

    def _pages(self, query, variables, path):
        nodes, cursor, seen = [], None, set()
        while True:
            node = self.client._graphql(query, dict(variables, cursor=cursor)).get('node')
            if not node:
                raise Conflict('The GitHub Project became unavailable while it was being read.')
            page, cursor = self.client._connection(node.get(path), seen)
            nodes.extend(page)
            if cursor is None:
                return nodes

    def snapshot(self):
        return self._read(self._snapshot)

    def _snapshot(self):
        repo = self.target['repository']
        info = self.client._request('GET', '/repos/' + repo)
        if not isinstance(info, dict) or str(info.get('full_name', '')).lower() != repo.lower():
            raise Conflict(f'Repository {repo} is not accessible with the current GitHub credentials.')
        if info.get('has_issues') is False:
            raise Conflict(f'Issues are turned off in {repo}.')
        self._project = self.client._project({'owner': self.target['owner'], 'number': self.target['number'], 'title': ''})
        self._fields = self._read_fields()
        members = self._read_items()
        issues, page = [], 1
        while True:
            rows = self.client._request('GET', f'/repos/{repo}/issues?' + urlencode(
                {'state': 'all', 'sort': 'created', 'direction': 'asc', 'per_page': 100, 'page': page}))
            if not isinstance(rows, list):
                raise Conflict('GitHub returned an incomplete issue list.')
            for raw in rows:
                if 'pull_request' not in raw:
                    issues.append(self._issue(raw, members))
            if len(rows) < 100:
                break
            page += 1
        listed = {issue['number'] for issue in issues}
        for number in sorted(self._created - listed):  # GitHub's issue list can lag a fresh issue; its own endpoint does not.
            issues.append(self._issue(self.client._request('GET', f'/repos/{repo}/issues/{number}'), members))
        project = self._project
        return {'repository': repo, 'issues': issues,
                'project': {'id': project['id'], 'number': project['number'], 'title': project['title'], 'url': project['url'],
                            'fields': sorted(self._fields), 'views': self._read_views()}}

    def _issue(self, raw, members):
        self._nodes[raw['number']] = raw['node_id']
        member = members.get(raw['number'])
        return {'number': raw['number'], 'title': raw.get('title') or '', 'body': raw.get('body') or '',
                'state': str(raw.get('state', '')).upper(), 'url': raw['html_url'],
                'in_project': member is not None, 'fields': member['values'] if member else {}}

    def _read_fields(self):
        query = ('query($id:ID!,$cursor:String){node(id:$id){... on ProjectV2{fields(first:100,after:$cursor){nodes{'
                 + FIELD_FRAGMENT + '} pageInfo{hasNextPage endCursor}}}}}')
        found = {}
        for raw in self._pages(query, {'id': self._project['id']}, 'fields'):
            logical = NAMES.get(raw.get('name'))
            if not logical:
                continue
            if logical in found:
                raise Conflict(f"The Project has two fields named {raw['name']}.")
            expected = KINDS.get(logical, 'TEXT')
            if raw.get('dataType') != expected:
                raise Conflict(f"Project field '{raw['name']}' is {raw.get('dataType')}; the Planner needs {expected}. Rename that field or choose another Project.")
            found[logical] = {'id': raw['id'], 'type': expected}
            if expected == 'SINGLE_SELECT':
                found[logical]['options'] = {option['name']: option['id'] for option in raw.get('options', [])}
                missing = [status for status in STATUSES if status not in found[logical]['options']]
                if missing:
                    raise Conflict(f"Project field '{raw['name']}' lacks the options {missing}; add them in the Project settings or rename the field.")
        return found

    def _read_items(self):
        query = ('query($id:ID!,$cursor:String){node(id:$id){... on ProjectV2{items(first:50,after:$cursor){nodes{id isArchived '
                 'content{__typename ... on Issue{number repository{nameWithOwner}}} fieldValues(first:60){nodes{' + VALUES
                 + '} pageInfo{hasNextPage}}} pageInfo{hasNextPage endCursor}}}}}')
        members = {}
        for item in self._pages(query, {'id': self._project['id']}, 'items'):
            content = item.get('content') or {}
            if content.get('__typename') != 'Issue' or str((content.get('repository') or {}).get('nameWithOwner', '')).lower() != self.target['repository'].lower():
                continue
            if item.get('isArchived'):
                continue  # An archived item is hidden from every view; it does not count as visible membership.
            if content['number'] in members:
                raise Conflict(f"Issue #{content['number']} appears twice in the Project.")
            if item['fieldValues']['pageInfo']['hasNextPage']:
                raise Conflict(f"Issue #{content['number']} has more field values than the Planner reads.")
            values = {}
            for entry in item['fieldValues']['nodes']:
                logical = NAMES.get((entry.get('field') or {}).get('name'))
                if logical:
                    values[logical] = _number_text(entry['number']) if 'number' in entry else (entry.get('text') if 'text' in entry else entry.get('name')) or ''
            members[content['number']] = {'id': item['id'], 'values': values}
            self._items[content['number']] = item['id']
        return members

    def _read_views(self):
        query = 'query($id:ID!){node(id:$id){... on ProjectV2{views(first:50){nodes{name number layout}}}}}'
        try:
            nodes = self.client._graphql(query, {'id': self._project['id']})['node']['views']['nodes']
        except (Conflict, KeyError, TypeError):
            return []  # Views are a convenience; they never block a sync.
        return [{'name': v['name'], 'number': v['number'], 'layout': str(v.get('layout', '')).replace('_LAYOUT', '').lower(),
                 'url': f"{self._project['url']}/views/{v['number']}"} for v in nodes]

    def _ensure_project(self):
        if self._project is None:
            self.snapshot()
        return self._project['id']

    def create_project(self):
        raise GitHubWriteFailed('The Planner never creates a Project; record an existing one with sync-target.')

    def create_field(self, logical):
        kind = KINDS.get(logical, 'TEXT')
        values = {'projectId': self._ensure_project(), 'name': DISPLAY[logical], 'dataType': kind}
        if kind == 'SINGLE_SELECT':
            values['singleSelectOptions'] = [{'name': s, 'color': c, 'description': ''} for s, c in zip(STATUSES, COLORS)]
        query = 'mutation($input:CreateProjectV2FieldInput!){createProjectV2Field(input:$input){projectV2Field{' + FIELD_FRAGMENT + '}}}'
        self._write(lambda: self.client._graphql(query, {'input': values}))
        self._fields = {}

    def create_issue(self, title, body):
        raw = self._write(lambda: self.client._request('POST', f"/repos/{self.target['repository']}/issues", {'title': title, 'body': body}))
        self._nodes[raw['number']] = raw['node_id']
        self._created.add(raw['number'])
        return {'number': raw['number'], 'url': raw['html_url']}

    def add_item(self, number):
        project = self._ensure_project()
        node = self._nodes.get(number) or self._write(lambda: self.client._request('GET', f"/repos/{self.target['repository']}/issues/{number}"))['node_id']
        query = 'mutation($input:AddProjectV2ItemByIdInput!){addProjectV2ItemById(input:$input){item{id}}}'
        raw = self._write(lambda: self.client._graphql(query, {'input': {'projectId': project, 'contentId': node}}))
        self._items[number] = raw['addProjectV2ItemById']['item']['id']

    def update_issue(self, number, key, value):
        payload = {key: value.lower() if key == 'state' else value}
        self._write(lambda: self.client._request('PATCH', f"/repos/{self.target['repository']}/issues/{number}", payload))

    def set_field(self, number, logical, value):
        project = self._ensure_project()
        if logical not in self._fields:
            self._fields = self._write(self._read_fields)
        if number not in self._items:
            self._write(self._read_items)
        field, item = self._fields.get(logical), self._items.get(number)
        if field is None or item is None:
            raise GitHubWriteFailed(f'{DISPLAY[logical]} or issue #{number} is not in the Project yet; resume after a fresh read.')
        args = {'projectId': project, 'itemId': item, 'fieldId': field['id']}
        if value == '':
            query = 'mutation($input:ClearProjectV2ItemFieldValueInput!){clearProjectV2ItemFieldValue(input:$input){projectV2Item{id}}}'
        else:
            args['value'] = ({'number': float(value)} if field['type'] == 'NUMBER' else
                             {'singleSelectOptionId': field['options'][value]} if field['type'] == 'SINGLE_SELECT' else {'text': value})
            query = 'mutation($input:UpdateProjectV2ItemFieldValueInput!){updateProjectV2ItemFieldValue(input:$input){projectV2Item{id}}}'
        self._write(lambda: self.client._graphql(query, {'input': args}))
