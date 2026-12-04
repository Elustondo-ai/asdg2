"""A simulated GitHub Project and Issues kept in one JSON file, with injectable faults. No network is used.

It persists after every call, so a sync interrupted in one process can be resumed by another, exactly as
the CLI would meet a real outage. `external_edit` stands in for a person editing the board.
"""
from __future__ import annotations

import json
from pathlib import Path

from github_sync import GitHubUnavailable, GitHubWriteFailed


def new_board(repository, project_url, project=True):
    """An empty fixture; with project=False the sync must create the Project first."""
    return {'repository': repository, 'available': True, 'faults': [], 'next_number': 1, 'issues': [],
            'project': {'url': project_url, 'fields': ['Status']} if project else None, 'project_url': project_url,
            'calls': []}


class FixtureGitHub:
    def __init__(self, path):
        self.path = Path(path)

    def _load(self):
        return json.loads(self.path.read_text(encoding='utf-8'))

    def _save(self, data):
        self.path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')

    def _call(self, operation, change):
        """Run one write under the fault plan: 'before' rejects it, 'after' applies it and then loses the reply."""
        data = self._load()
        if not data.get('available', True):
            raise GitHubUnavailable('GitHub is unreachable (fixture).')
        mode = None
        for fault in data.get('faults', []):
            if fault['op'] == operation and fault.get('times', 1) > 0:
                if fault.get('skip', 0) > 0:
                    fault['skip'] -= 1
                    continue
                fault['times'] = fault.get('times', 1) - 1
                mode = fault['mode']
                break
        data['calls'].append(operation)
        if mode == 'before':
            self._save(data)
            raise GitHubWriteFailed(f'GitHub rejected {operation} (fixture fault).')
        result = change(data)
        self._save(data)
        if mode == 'after':
            raise GitHubWriteFailed(f'The connection dropped after {operation}; its outcome is unknown (fixture fault).')
        return result

    def identity(self):
        data = self._load()
        return {'repository': data['repository'], 'project': data['project_url']}

    def snapshot(self):
        data = self._load()
        if not data.get('available', True):
            raise GitHubUnavailable('GitHub is unreachable (fixture).')
        return {'repository': data['repository'], 'project': data['project'],
                'issues': [{k: issue[k] for k in ('number', 'title', 'body', 'state', 'url', 'in_project', 'fields')}
                           for issue in data['issues']]}

    def _issue(self, data, number):
        return next(issue for issue in data['issues'] if issue['number'] == number)

    def create_project(self):
        return self._call('create_project', lambda d: d.update(project={'url': d['project_url'], 'fields': ['Status']}))

    def create_field(self, field):
        return self._call('create_field', lambda d: d['project']['fields'].append(field))

    def create_issue(self, title, body):
        def change(data):
            number = data['next_number']
            data['next_number'] += 1
            url = f"https://github.com/{data['repository']}/issues/{number}"
            data['issues'].append({'number': number, 'title': title, 'body': body, 'state': 'OPEN', 'in_project': False, 'fields': {}, 'url': url})
            return {'number': number, 'url': url}
        return self._call('create_issue', change)

    def add_item(self, number):
        return self._call('add_item', lambda d: self._issue(d, number).update(in_project=True))

    def update_issue(self, number, key, value):
        return self._call('update_issue', lambda d: self._issue(d, number).update({key: value}))

    def set_field(self, number, field, value):
        return self._call('set_field', lambda d: self._issue(d, number)['fields'].update({field: value}))

    def external_edit(self, number, key, value):
        """A person edits an issue or its board field directly on GitHub."""
        data = self._load()
        issue = self._issue(data, number)
        (issue['fields'] if key[0].isupper() else issue)[key] = value
        self._save(data)

    def configure(self, **settings):
        data = self._load()
        data.update(settings)
        self._save(data)
