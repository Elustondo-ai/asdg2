"""The Planner's home folder: plan, runtime state, receipts, review pages and sync state, written atomically."""
from __future__ import annotations

import json
import os
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from lifecycle import STATES

PLAN, RUNTIME, SYNC = 'plan.json', 'runtime.json', 'sync-state.json'
INACTIVE = {'active': False, 'sprint_id': None, 'items': {}, 'since': None}


class PlannerError(Exception):
    """A request the Planner cannot carry out as given; nothing was changed."""


def now():
    """UTC time; ASFG2_PLANNER_NOW pins it so receipts and tests are reproducible."""
    return os.environ.get('ASFG2_PLANNER_NOW') or datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def validate(plan):
    if not isinstance(plan, dict) or plan.get('schema_version') != 1:
        raise PlannerError('plan.json must have schema_version 1.')
    for key in ('project', 'items', 'sprints'):
        if key not in plan:
            raise PlannerError(f'plan.json is missing {key}.')
    for kind in ('items', 'sprints'):
        names = [entry.get('id') for entry in plan[kind]]
        if None in names or len(names) != len(set(names)):
            raise PlannerError(f'plan.json {kind} need unique ids.')
    for sprint in plan['sprints']:
        if sprint.get('state') not in STATES:
            raise PlannerError(f"Sprint {sprint['id']} has unknown state {sprint.get('state')!r}.")
    return plan


class Home:
    """One planning home. The workshop's is docs/planning/planner; tests use a copied fixture."""

    def __init__(self, path):
        self.root = Path(path).resolve()
        if not (self.root / PLAN).is_file():
            raise PlannerError(f'No {PLAN} in {self.root}.')

    def path(self, name):
        return self.root / name

    def read_json(self, name, default=None):
        path = self.path(name)
        if not path.exists():
            return default
        try:
            return json.loads(path.read_text(encoding='utf-8'))
        except ValueError as error:
            raise PlannerError(f'{name} is not valid JSON: {error}') from error

    def write_json(self, name, value):
        self.write_text(name, json.dumps(value, indent=2, ensure_ascii=False) + '\n')

    def write_text(self, name, text):
        path = self.path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary = tempfile.mkstemp(prefix='.planner-', dir=str(path.parent))
        try:
            with os.fdopen(descriptor, 'w', encoding='utf-8') as output:
                output.write(text)
                output.flush()
                os.fsync(output.fileno())
            os.replace(temporary, path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    @contextmanager
    def lock(self):
        import fcntl
        descriptor = os.open(str(self.path('.lock')), os.O_CREAT | os.O_RDWR, 0o600)
        try:
            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise PlannerError('Another Planner command is changing this plan; try again when it finishes.') from error
            yield
        finally:
            os.close(descriptor)

    def load_plan(self):
        return validate(self.read_json(PLAN))

    def save_plan(self, plan, expected_revision):
        """Compare-and-swap: refuse if someone saved the plan since it was read."""
        current = self.load_plan().get('revision', 0)
        if current != expected_revision:
            raise PlannerError(f'The plan changed while this command ran (revision {current}, expected {expected_revision}); nothing was written. Run it again.')
        plan['revision'] = expected_revision + 1
        self.write_json(PLAN, validate(plan))
        return plan['revision']

    def load_runtime(self):
        return self.read_json(RUNTIME, dict(INACTIVE))

    def save_runtime(self, runtime):
        self.write_json(RUNTIME, runtime)
        return self.load_runtime()  # The caller verifies this readback, never the value it meant to write.
