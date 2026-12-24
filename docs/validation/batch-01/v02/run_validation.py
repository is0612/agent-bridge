"""V02, NOT RUN. Requires separate authorization, a new private local directory
and synthetic fixtures. No production DB argument, network, subprocess or cleanup.
"""
import argparse
import hashlib
import itertools
import json
import os
import sqlite3
import stat
import sys
import time
from contextlib import closing, contextmanager
from pathlib import Path

BASE = Path(__file__).resolve().parent
REPORT = {"baseline": "6efec6d3b68c6eed4c80fda35e2e966d6b33f466", "results": []}
SERIAL = itertools.count()


def check(value, message):
    if not value:
        raise AssertionError(message)


def ident(name):
    check(name.replace("_", "").isalnum(), "invalid identifier")
    return '"' + name + '"'


def record(case_id, action):
    row = {"id": case_id, "status": "NOT_RUN"}
    REPORT["results"].append(row)
    started = time.monotonic()
    try:
        row["detail"] = action()
        row["status"] = "PASS"
    except Exception as exc:
        row.update(status="FAIL", error=str(exc), sqlite_code=getattr(exc, "sqlite_errorcode", None))
        raise
    finally:
        row["elapsed_ms"] = round((time.monotonic() - started) * 1000)


# R05. Inspect every path component before following it. The parent must be
# private and stable: preflight is not a handle-based, race-free sandbox.
def windows_attributes(path):
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    attributes = kernel.GetFileAttributesW
    attributes.argtypes = [wintypes.LPCWSTR]
    attributes.restype = wintypes.DWORD
    flags = attributes(str(path))
    if flags == 0xFFFFFFFF:
        raise ctypes.WinError(ctypes.get_last_error())
    check(not flags & stat.FILE_ATTRIBUTE_REPARSE_POINT, "Windows reparse point forbidden")
    if path == path.parent:
        drive_type = kernel.GetDriveTypeW
        drive_type.argtypes = [wintypes.LPCWSTR]
        drive_type.restype = wintypes.UINT
        check(drive_type(str(path)) == 3, "only local fixed drives are allowed")
    return flags


def plain_object(path, directory):
    if os.name == "nt":
        windows_attributes(path)  # lstat alone can follow non-name-surrogate tags.
    elif os.name != "posix":
        raise RuntimeError("unsupported path inspection platform")
    info = os.lstat(path)
    if os.name == "nt":
        check(not info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT,
              "Windows lstat reports a reparse point")
    check(not stat.S_ISLNK(info.st_mode), "symlink forbidden")
    if directory:
        check(stat.S_ISDIR(info.st_mode), "ordinary directory required")
    else:
        check(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "single regular file required")
    check(info.st_ino != 0, "filesystem cannot identify object")
    return info.st_dev, info.st_ino


def directory_identity(path):
    check(path.is_absolute() and '..' not in path.parts, "absolute path without parent traversal required")
    if os.name == 'nt':
        check(len(path.drive) == 2 and path.drive[1] == ':', "device and UNC paths forbidden")
        for part in path.parts[1:]:
            check(':' not in part and part == part.rstrip(' .'), "noncanonical Windows name")
    repo = BASE.parents[3].stat()
    chain = []
    for part in (*reversed(path.parents), path):
        identity = plain_object(part, True)
        check(identity != (repo.st_dev, repo.st_ino), "workspace must be outside this repository")
        chain.append(identity)
    return tuple(chain)


def new_workspace(path):
    try:
        check(path.is_absolute() and path.name and '..' not in path.parts, "fresh absolute path required")
        if os.name == 'nt':
            check(':' not in path.name and path.name == path.name.rstrip(' .'), "invalid leaf")
        parents = directory_identity(path.parent)
        path.mkdir(mode=0o700, parents=False, exist_ok=False)
        identity = directory_identity(path)
        check(identity[:-1] == parents, "parent changed during creation")
        return identity
    except Exception as exc:
        raise SystemExit(f"BLOCKED: cannot establish a safe new directory: {exc}") from exc


def connect(path, identity, create=False):
    check(directory_identity(path.parent) == identity, "workspace changed")
    if create:
        with path.open('xb'):
            pass
    plain_object(path, False)
    con = sqlite3.connect(path.as_uri() + '?mode=rw', uri=True, isolation_level=None)
    try:
        con.execute("PRAGMA foreign_keys=ON")
        check(con.execute("PRAGMA foreign_keys").fetchone() == (1,), "foreign keys disabled")
        con.execute("PRAGMA busy_timeout=2000")
        con.execute("PRAGMA synchronous=FULL")
        check(con.execute("PRAGMA synchronous").fetchone() == (2,), "FULL required")
        return con
    except BaseException:
        con.close()
        raise


def tables(con):
    return [r[0] for r in con.execute("SELECT name FROM sqlite_schema WHERE type='table' ORDER BY name")]


def snapshot(con):
    return {table: sorted(con.execute("SELECT * FROM " + ident(table)).fetchall(), key=repr)
            for table in tables(con)}


@contextmanager
def probe(con):
    """Nested probes roll back successes and failures, including sqlite_sequence."""
    before = snapshot(con)
    name = 'probe_' + str(next(SERIAL))
    con.execute('SAVEPOINT ' + name)
    try:
        yield
    finally:
        con.execute('ROLLBACK TO ' + name)
        con.execute('RELEASE ' + name)
        check(snapshot(con) == before, name + ': residual changes')


def rejected(operation, code, message=None):
    try:
        operation()
    except sqlite3.IntegrityError as exc:
        if exc.sqlite_errorcode != code or (message is not None and str(exc) != message):
            raise  # Keep the real extended code and message in the failure report.
        return {"expected_code": code, "actual_code": exc.sqlite_errorcode,
                "error_name": exc.sqlite_errorname, "message": str(exc)}
    raise AssertionError(f"write succeeded, expected SQLite {code}: {message}")


def write_one(con, sql, args=()):
    check(con.execute(sql, args).rowcount == 1, 'expected one affected row')


def healthy(con):
    check(con.execute("PRAGMA foreign_keys").fetchone() == (1,), "foreign keys disabled")
    check(con.execute("PRAGMA foreign_key_check").fetchall() == [], "foreign_key_check violations")
    check(con.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "integrity_check failed")


def core_coverage(con):
    required = {"projects", "agents", "agent_adapters", "agent_sessions", "tasks", "task_attempts",
                "task_events", "approvals", "artifacts", "project_memories", "decision_records",
                "handoff_records", "reviews"}
    check(required.issubset(tables(con)), "core entity missing")
    for table in required:
        check(con.execute("SELECT count(*) FROM " + ident(table)).fetchone()[0] > 0,
              "missing core fixture: " + table)
    healthy(con)
    return {"core_entities_with_fixtures": len(required)}


def predicate(values):
    return " AND ".join(ident(k) + "=?" for k in values), list(values.values())


def fixture(con, table, keys):
    where, args = predicate(keys)
    cursor = con.execute("SELECT * FROM " + ident(table) + " WHERE " + where, args)
    row = cursor.fetchone()
    check(row is not None and cursor.fetchone() is None, "one fixture row required: " + table)
    return dict(zip([c[0] for c in cursor.description], row))


def insert(con, table, values):
    write_one(con, "INSERT INTO " + ident(table) + " (" + ",".join(ident(k) for k in values) +
              ") VALUES (" + ",".join("?" for _ in values) + ")", list(values.values()))


def clone_insert(con, table, keys, changes):
    values = fixture(con, table, keys)
    values.pop('offset', None)
    check(changes.keys() <= values.keys(), 'unknown clone field: ' + table)
    insert(con, table, values | changes)


# R01. Create a case only inside a private SAVEPOINT. The baseline fixtures
# remain usable for N4 (review_artifacts), T01/T02, U01 and backup replay.
def open_case_guards(con, states):
    task = {'id': 'T_A'}
    attempt = {'id': 'A_A'}
    reference = {'id': 'R_A'}
    checks = {}

    def transition(key, old, new):
        # Preserve the fixture type as opaque data. Do not infer an event enum.
        write_one(con, "UPDATE tasks SET state=?,version=version+1,event_seq=event_seq+1 "
                  "WHERE id='T_A' AND state=?", (new, old))
        current = fixture(con, 'tasks', task)
        clone_insert(con, 'task_events', {'id': 'EV_A'},
                     {'id': key, 'source_key': key, 'seq': current['event_seq'],
                      'before_state': old, 'after_state': new, 'task_version': current['version']})

    def deny(label, operation, guard):
        with probe(con):
            checks[label] = rejected(operation, 1811, 'OPEN cancel case blocks ' + guard)

    def new_context():
        clone_insert(con, 'review_contexts', {'id': 'RC_A'},
                     {'id': 'RC_NEW', 'host_thread_ref': 'new-thread', 'created_ms': 1700000002200})

    def new_review(kind, context):
        clone_insert(con, 'reviews', reference, {'id': 'R_NEW', 'source_key': 'review-new',
                     'context_ref': context, 'kind': kind, 'consolidated': int(kind == 'ACCEPTANCE'),
                     'created_ms': 1700000002300})

    with probe(con):
        clone_insert(con, 'reviews', reference, {'id': 'R_PRIOR', 'source_key': 'prior'})
        transition('EV_CANCEL', 'DISPATCHING', 'CANCELLING')
        transition('EV_RESULT', 'CANCELLING', 'VERIFYING')
        write_one(con, "UPDATE task_attempts SET phase='VERIFYING',cancel_requested_ms=1700000001500 "
                  "WHERE id='A_A'")
        con.execute("INSERT INTO cancel_cases(id,project_id,task_id,attempt_id,cancel_event,result_event,"
                    "mode,status,evidence_hash,version,created_ms,updated_ms) VALUES "
                    "('CC_A','P_A','T_A','A_A','EV_CANCEL','EV_RESULT','ACTIVE','OPEN','h1',1,"
                    "1700000001600,1700000001600)")
        blocked = set(states) - {'VERIFYING', 'UNKNOWN_DELIVERY'}
        check(len(blocked) == 14, 'incomplete status matrix')
        for origin, target in [('VERIFYING', 'UNKNOWN_DELIVERY'), ('UNKNOWN_DELIVERY', 'VERIFYING')]:
            for state in sorted(blocked):
                deny(origin + '->' + state,
                     lambda: write_one(con, "UPDATE tasks SET state=? WHERE id='T_A'", (state,)),
                     'task transition')
            transition('EV_' + origin, origin, target)
            write_one(con, "UPDATE task_attempts SET phase=? WHERE id='A_A'",
                      ('UNKNOWN' if target == 'UNKNOWN_DELIVERY' else 'VERIFYING',))
        deny('new attempt', lambda: clone_insert(con, 'task_attempts', attempt,
             {'id': 'A_EXTRA', 'no': 90, 'dispatch_key': 'extra', 'session_id': None,
              'phase': 'PREPARED'}), 'new attempt')
        deny('close', lambda: con.execute("UPDATE task_attempts SET phase='CLOSED',closed_ms=1700000001900,"
             "outcome='FAILED' WHERE id='A_A'"), 'attempt progress')
        deny('intent', lambda: con.execute("UPDATE task_attempts SET phase='INTENT' WHERE id='A_A'"),
             'attempt progress')
        deny('transition event', lambda: clone_insert(con, 'task_events', {'id': 'EV_A'},
             {'id': 'EV_BAD', 'seq': 99, 'source_key': 'bad', 'before_state': 'VERIFYING',
              'after_state': 'FAILED'}), 'transition event')
        deny('context', new_context, 'review context')
        for kind in ('INDEPENDENT', 'ACCEPTANCE'):
            deny(kind, lambda: new_review(kind, 'RC_A'), 'review')
        deny('artifact link', lambda: clone_insert(con, 'review_artifacts',
             {'review_id': 'R_A', 'artifact_id': 'AR_A'}, {'criterion_id': 'open'}), 'review artifact link')
        deny('reference link', lambda: con.execute("INSERT INTO review_references(project_id,task_id,"
             "attempt_id,review_id,source_review_id) VALUES('P_A','T_A','A_A','R_A','R_PRIOR')"),
             'review reference')
        # Same-state evidence, followed by resolution in the same outer transaction.
        transition('EV_EVIDENCE', 'VERIFYING', 'VERIFYING')
        clone_insert(con, 'artifacts', {'id': 'AR_A'}, {'id': 'AR_OPEN', 'object_key': 'fixture/open',
                     'source_key': 'late'})
        write_one(con, "INSERT INTO case_artifacts(project_id,task_id,attempt_id,case_id,artifact_id) "
                  "VALUES('P_A','T_A','A_A','CC_A','AR_OPEN')")
        write_one(con, "UPDATE cancel_cases SET evidence_hash='h2',version=2,updated_ms=1700000001800 "
                  "WHERE id='CC_A' AND status='OPEN' AND version=1")
        check(fixture(con, 'case_artifacts', {'case_id': 'CC_A'})['artifact_id'] == 'AR_OPEN', 'evidence lost')
        transition('EV_DECISION', 'VERIFYING', 'VERIFYING')
        write_one(con, "UPDATE cancel_cases SET status='RESOLVED',verdict='SEND_TO_REVIEW',"
                  "owner_ref='principal-owner-A',reason='fixture',decided_ms=1700000002000,"
                  "decision_event='EV_DECISION',version=3,updated_ms=1700000002000 "
                  "WHERE id='CC_A' AND version=2 AND evidence_hash='h2' AND status='OPEN'")
        write_one(con, "UPDATE task_attempts SET phase='CLOSED',closed_ms=1700000002100,"
                  "outcome='DELIVERED',manifest_hash='digest-AR-A' WHERE id='A_A'")
        transition('EV_DELIVERY', 'VERIFYING', 'DELIVERED')
        new_context()
        transition('EV_REVIEW', 'DELIVERED', 'REVIEWING')
        new_review('INDEPENDENT', 'RC_NEW')
        clone_insert(con, 'review_artifacts', {'review_id': 'R_A', 'artifact_id': 'AR_A'},
                     {'review_id': 'R_NEW'})
        check(fixture(con, 'reviews', {'id': 'R_NEW'})['context_ref'] == 'RC_NEW', 'fresh review missing')
        check(fixture(con, 'tasks', task)['state'] == 'REVIEWING', 'not an automatic acceptance')
        checks['immutable decision'] = rejected(lambda: con.execute(
            "UPDATE cancel_cases SET status='OPEN' WHERE id='CC_A'"), 1811, 'resolved cancel cases are immutable')
        healthy(con)
    return {'denials': checks, 'both_directions': True, 'evidence_append': True,
            'after_resolution': 'REVIEWING', 'snapshot_unchanged': True}


# R02. Value domain probes only. Go, not a column CHECK, decides legal edges.
def enumeration_cases(con, domains):
    states = domains['task_states']
    tests = [('tasks', 'state', states), ('task_attempts', 'phase', domains['attempt_phases']),
             ('task_attempts', 'outcome', domains['attempt_outcomes']),
             ('task_events', 'before_state', states), ('task_events', 'after_state', states)]
    check([len(set(values)) for _, _, values in tests] == [16, 8, 4, 16, 16], 'enum cardinality drift')
    results = {}
    for table, column, values in tests:
        def change(value):
            if table == 'task_events':
                clone_insert(con, table, {'id': 'EV_B'}, {'id': 'EV_ENUM', 'seq': 90,
                             'source_key': 'enum', column: value})
            elif table == 'task_attempts':
                closed = value == 'CLOSED' if column == 'phase' else value is not None
                phase = value if column == 'phase' else ('CLOSED' if closed else 'PREPARED')
                outcome = value if column == 'outcome' else ('DELIVERED' if closed else None)
                write_one(con, "UPDATE task_attempts SET phase=?,outcome=?,closed_ms=? WHERE id='A_B'",
                          (phase, outcome, 1700000003100 if closed else None))
            else:
                write_one(con, "UPDATE tasks SET state=? WHERE id='T_B'", (value,))
        for valid in values:
            with probe(con):
                change(valid)
        with probe(con):
            invalid = rejected(lambda: change('!INVALID!'), 275)
            check(column in invalid['message'], 'wrong CHECK failure')
        with probe(con):
            if column == 'outcome':
                change(None)
                null_result = 'allowed'
            else:
                null_result = rejected(lambda: change(None), 1299)
        results[table + '.' + column] = {'valid': values, 'invalid': invalid, 'null': null_result}
    return results


# R03. Match column order, partial predicate and *actual* UNIQUE diagnostics.
def index_definition(con, table, columns, partial_name, condition):
    matches = []
    for _, name, unique, origin, partial in con.execute('PRAGMA index_list(' + ident(table) + ')'):
        keys = [r[2] for r in con.execute('PRAGMA index_info(' + ident(name) + ')')]
        if unique and keys == columns:
            matches.append((name, origin, partial))
    check(len(matches) == 1, 'missing or ambiguous UNIQUE: ' + repr(matches))
    name, origin, partial = matches[0]
    check(bool(partial) == bool(condition), 'wrong partial-index flag')
    if not condition:
        check(origin == 'u', 'expected a table UNIQUE constraint')
        return name, None
    check(name == partial_name and origin == 'c', 'wrong named index')
    ddl = con.execute("SELECT sql FROM sqlite_schema WHERE type='index' AND name=?", (name,)).fetchone()[0]
    expected = f"CREATE UNIQUE INDEX {name} ON {table}({','.join(columns)}) WHERE {condition}"
    check(''.join(ddl.lower().split()) == ''.join(expected.lower().split()), 'partial index definition drift')
    return name, ddl


def collision(con, table, columns, operation):
    message = 'UNIQUE constraint failed: ' + ', '.join(table + '.' + column for column in columns)
    with probe(con):
        return rejected(operation, 2067, message)


def session_index_case(con, ddl, columns):
    # In the full schema a valid session fixes task_id. Both partial indexes
    # necessarily conflict. ALSO exercise the exact, verified DDL in a separate
    # key-only unit table. Never drop an index or disable foreign keys.
    with probe(con):
        shared = {'id': 'A_SHARED', 'no': 87, 'dispatch_key': 'shared'}
        joint = rejected(lambda: clone_insert(con, 'task_attempts', {'id': 'A_B'}, shared), 2067)
        check(joint['message'] in ('UNIQUE constraint failed: task_attempts.project_id, task_attempts.task_id',
                                   'UNIQUE constraint failed: task_attempts.project_id, task_attempts.session_id'),
              'unexpected joint conflict')
        write_one(con, "UPDATE task_attempts SET phase='CLOSED',outcome='FAILED',closed_ms=1700000003100 "
                  "WHERE id='A_B'")
        clone_insert(con, 'task_attempts', {'id': 'A_B'}, shared | {'closed_ms': None,
                     'phase': 'PREPARED', 'outcome': None})
        healthy(con)
    with closing(sqlite3.connect(':memory:', isolation_level=None)) as unit:
        unit.execute('PRAGMA foreign_keys=ON')
        check(unit.execute('PRAGMA foreign_keys').fetchone() == (1,), 'FK initialization failed')
        unit.execute('CREATE TABLE task_attempts(project_id TEXT NOT NULL,session_id TEXT,closed_ms INTEGER) STRICT')
        unit.execute(ddl)
        sql = 'INSERT INTO task_attempts VALUES(?,?,?)'
        with probe(unit):
            write_one(unit, sql, ('P_B', 'S_B', None))
            write_one(unit, sql, ('P_B', 'S_B', 1))
            write_one(unit, sql, ('P_B', None, None))
            write_one(unit, sql, ('P_B', None, None))
            failure = collision(unit, 'task_attempts', columns, lambda: unit.execute(sql, ('P_B', 'S_B', None)))
    return {'scope': 'isolated exact index DDL', 'failure': failure, 'full_schema_joint': joint,
            'reuse_after_close': True, 'snapshot_unchanged': True}


def unique_case(con, spec):
    table, cols, name = spec['table'], spec['columns'], spec['name']
    check(spec['expected'] == 2067, 'wrong UNIQUE expectation')
    actual, ddl = index_definition(con, table, cols, name, spec.get('predicate'))
    if name == 'one_session_use':
        result = session_index_case(con, ddl, cols)
    else:
        def apply(bad):
            clone_insert(con, table, {'id': spec['source']}, spec['control'] | (spec['conflict'] if bad else {}))
        with probe(con):
            apply(False)
            healthy(con)
        result = {'scope': 'full schema', 'failure': collision(con, table, cols, lambda: apply(True)),
                  'control': 'allowed', 'snapshot_unchanged': True}
    return result | {'constraint': name, 'sqlite_index': actual, 'columns': cols}


# R04. Execute exactly the same control + mutation pairs on both databases.
def constraint_case(con, case, style):
    table, keys = case['table'], case['where']
    values = fixture(con, table, keys)
    check(case['overrides'].keys() <= values.keys(), 'unknown mutation columns')
    expected = 275 if case['id'] in ('N7a', 'N7b') else 787
    check(case['expected'] == expected, 'wrong case expectation')
    if table in ('handoff_records', 'decision_records'):
        check(style == 'insert', 'immutable rows require a cloned INSERT')
    for bad in (False, True):
        with probe(con):
            patch = case.get('control', {}) | (case['overrides'] if bad else {})
            where, args = predicate(keys)
            if style == 'insert':
                if table == 'task_attempt_links':
                    write_one(con, 'DELETE FROM task_attempt_links WHERE ' + where, args)
                fresh = {k: values[k] + '_PROBE' for k in ('id','nonce','external_ref','criterion_id')
                         if values.get(k) is not None}
                def operation():
                    insert(con, table, values | fresh | patch)
            else:
                check(style == 'update', 'unknown mutation style')
                if table == 'agent_sessions':
                    # Never mutate the referenced parent S_A: RESTRICT would mask the child FK.
                    insert(con, table, values | {'id': 'S_PROBE', 'external_ref': 'ext-S-PROBE'})
                    where, args = 'id=?', ['S_PROBE']
                changes = {key: values[key] for key in case['overrides']} | patch
                def operation():
                    write_one(con, 'UPDATE ' + ident(table) + ' SET ' +
                              ','.join(ident(k) + '=?' for k in changes) + ' WHERE ' + where,
                              list(changes.values()) + args)
            if bad:
                failure = rejected(operation, expected)
            else:
                operation()
                healthy(con)
    return {'method': style, 'control': 'allowed', 'failure': failure, 'snapshot_unchanged': True}


def immutable_handoff(con, operation):
    sql = {'update': "UPDATE handoff_records SET reason='changed' WHERE id='H_A'",
           'delete': "DELETE FROM handoff_records WHERE id='H_A'"}[operation]
    with probe(con):
        return rejected(lambda: con.execute(sql), 1811, 'handoff_records are immutable')


def rollback_case(con):
    before = snapshot(con)
    con.execute('BEGIN IMMEDIATE')
    try:
        write_one(con, "UPDATE tasks SET priority=priority+1,version=version+1 WHERE id='T_A'")
        seq, ver = con.execute("SELECT event_seq,version FROM tasks WHERE id='T_A'").fetchone()
        clone_insert(con, 'task_events', {'id': 'EV_A'}, {'id': 'EV_ROLLBACK', 'seq': seq+1,
                     'source_key': 'ROLLBACK', 'task_version': ver})
        error = rejected(lambda: clone_insert(con, 'approvals', {'id': 'AP_A'},
                         {'id': 'AP_ROLLBACK', 'nonce': 'NONCE_ROLLBACK', 'task_id': 'T_B',
                          'attempt_id': None, 'binding_level': 'TASK', 'target_agent_id': None}), 787)
        check(con.in_transaction, 'statement rejection did not leave an open transaction')
    finally:
        if con.in_transaction:
            con.execute('ROLLBACK')
    check(snapshot(con) == before, 'transaction not fully rolled back')
    return error | {'all_tables_unchanged': True}


def repeatable_suite(con, plan, scope):
    before = snapshot(con)
    labels = []
    def run(label, action):
        labels.append(label)
        record(scope + '/' + label, action)
    run('D02-integrity', lambda: core_coverage(con))
    for case in plan['cases']:
        for style in case['styles']:
            run(case['id'] + '-' + style, lambda: constraint_case(con, case, style))
    for op in ('update', 'delete'):
        run('H01-' + op, lambda: immutable_handoff(con, op))
    run('T01-rollback', lambda: rollback_case(con))
    run('R01-open', lambda: open_case_guards(con, plan['enumerations']['task_states']))
    run('R02-enums', lambda: enumeration_cases(con, plan['enumerations']))
    for spec in plan['unique_constraints']:
        run('U01-' + spec['name'], lambda: unique_case(con, spec))
    healthy(con)
    check(snapshot(con) == before, 'repeatable suite left changes')
    return labels


def validate_plan(plan):
    # Comparing two identical but incomplete manifests would hide missing tests.
    check(plan['baseline'] == REPORT['baseline'], 'wrong frozen baseline')
    methods = {case['id']: case['styles'] for case in plan['cases']}
    check(len(methods) == len(plan['cases']), 'duplicate relation ID')
    for required in ('N1', 'N2', 'N3', 'N4'):
        check(methods.get(required) == ['insert', 'update'], 'missing pair: ' + required)
    for required in ('N5a', 'N5b'):
        check(methods.get(required) == ['insert'], 'missing historical INSERT: ' + required)
    expected = {'UNIQUE(project_id, task_id, no)', 'one_session_use', 'one_open_attempt',
                'one_active_memory', 'UNIQUE(project_id, business_key)'}
    names = [spec['name'] for spec in plan['unique_constraints']]
    check(len(names) == len(expected) and set(names) == expected, 'incomplete U01 plan')


def commit_group(path, con, identity):
    before = con.execute("SELECT version,event_seq FROM tasks WHERE id='T_A'").fetchone()
    con.execute("BEGIN IMMEDIATE")
    try:
        write_one(con, "UPDATE tasks SET version=version+1,event_seq=event_seq+1 WHERE id='T_A'")
        clone_insert(con, "task_events", {"id": "EV_A"},
                     {"id": "EV_T02", "seq": before[1] + 1, "source_key": "T02", "task_version": before[0] + 1})
        con.execute("COMMIT")
    finally:
        if con.in_transaction:
            con.execute("ROLLBACK")
    with closing(connect(path, identity)) as reopened:
        check(reopened.execute("SELECT version,event_seq FROM tasks WHERE id='T_A'").fetchone() ==
              (before[0] + 1, before[1] + 1), "task group not durable")
        check(reopened.execute("SELECT task_version FROM task_events WHERE id='EV_T02'").fetchone() ==
              (before[0] + 1,), "event group not durable")
        healthy(reopened)
    return {"task_and_event_committed": True, "new_connection_fk": 1}


def claim_case(path, first, identity):
    # Prepare a new synthetic ready task, not an actual dispatch.
    first.execute("BEGIN IMMEDIATE")
    try:
        write_one(first, "UPDATE tasks SET state='QUEUED',version=version+1,event_seq=1 WHERE id='T_A2'")
        queued_version = first.execute("SELECT version FROM tasks WHERE id='T_A2'").fetchone()[0]
        clone_insert(first, "task_events", {"id": "EV_A"},
                     {"id": "EV_QUEUE_A2", "task_id": "T_A2", "attempt_id": None, "seq": 1,
                      "source_key": "QUEUE_A2", "type": "queued", "before_state": "DRAFT",
                      "after_state": "QUEUED", "task_version": queued_version})
        offset = first.execute("SELECT offset FROM task_events WHERE id='EV_QUEUE_A2'").fetchone()[0]
        write_one(first, "UPDATE tasks SET queued_offset=? WHERE id='T_A2'", (offset,))
        first.execute("COMMIT")
    finally:
        if first.in_transaction:
            first.execute("ROLLBACK")
    with closing(connect(path, identity)) as second:
        observed = [con.execute("SELECT version FROM tasks WHERE id='T_A2'").fetchone()[0]
                    for con in (first, second)]
        check(observed[0] == observed[1], "workers did not observe same version")
        outcomes = []
        for index, con in enumerate((first, second)):
            con.execute("BEGIN IMMEDIATE")
            try:
                count = con.execute("UPDATE tasks SET state='DISPATCHING',version=version+1,"
                                    "event_seq=event_seq+1,next_no=next_no+1 "
                                    "WHERE id='T_A2' AND project_id='P_A' AND state='QUEUED' AND version=?",
                                    (observed[index],)).rowcount
                outcomes.append(count)
                if not count:
                    continue
                clone_insert(con, "task_attempts", {"id": "A_A"},
                             {"id": "A_C03", "task_id": "T_A2", "no": 1,
                              "session_id": "S_A2", "dispatch_key": "K_C03"})
                write_one(con, "INSERT INTO task_attempt_links(project_id,task_id,attempt_id) VALUES('P_A','T_A2','A_C03')")
                clone_insert(con, "task_events", {"id": "EV_A"},
                             {"id": "EV_C03", "task_id": "T_A2", "attempt_id": "A_C03", "seq": 2,
                              "source_key": "CLAIM_C03", "task_version": observed[index] + 1})
                bound = con.execute("SELECT bound FROM reservations WHERE attempt_id='A_A'").fetchone()[0]
                write_one(con, "UPDATE budgets SET reserved=reserved+?,version=version+1 "
                          "WHERE id='BUD_A' AND cap-used-reserved-unknown>=?", (bound, bound))
                clone_insert(con, "reservations", {"attempt_id": "A_A"},
                             {"attempt_id": "A_C03", "task_id": "T_A2"})
                clone_insert(con, "command_receipts", {"project_id": "P_A", "idem_key": "idem-A"},
                             {"idem_key": "CLAIM_C03", "resource_id": "T_A2"})
                con.execute("COMMIT")
            finally:
                if con.in_transaction:
                    con.execute("ROLLBACK")
        check(outcomes == [1, 0], "claim did not have exactly one winner")
        check(first.execute("SELECT count(*) FROM task_attempts WHERE task_id='T_A2'").fetchone() == (1,),
              "duplicate claim attempt")
        healthy(first)
        return {"conditional_rows": outcomes, "attempts": 1, "atomic_budget_receipt_event": True}


def concurrency_case(path, first, identity):
    with closing(connect(path, identity)) as second, closing(connect(path, identity)) as reader:
        check(second.execute("PRAGMA journal_mode").fetchone() == ("wal",), "WAL required")
        old = reader.execute("SELECT priority FROM tasks WHERE id='T_A'").fetchone()[0]
        reader.execute("PRAGMA query_only=ON")
        first.execute("BEGIN IMMEDIATE")
        write_one(first, "UPDATE tasks SET priority=priority+1 WHERE id='T_A'")
        check(reader.execute("SELECT priority FROM tasks WHERE id='T_A'").fetchone() == (old,),
              "reader observed uncommitted data")
        started = time.monotonic()
        try:
            second.execute("BEGIN IMMEDIATE")
            raise AssertionError("second writer acquired lock")
        except sqlite3.OperationalError as exc:
            check((exc.sqlite_errorcode & 255) == 5, "expected SQLITE_BUSY")
        elapsed = round((time.monotonic() - started) * 1000)
        first.execute("COMMIT")
        check(reader.execute("SELECT priority FROM tasks WHERE id='T_A'").fetchone() == (old + 1,),
              "reader did not see committed data")
        second.execute("BEGIN IMMEDIATE")
        second.execute("ROLLBACK")
        try:
            reader.execute("UPDATE tasks SET priority=priority WHERE id='T_A'")
            raise AssertionError("query_only writer succeeded")
        except sqlite3.OperationalError as exc:
            check((exc.sqlite_errorcode & 255) == 8, "expected SQLITE_READONLY")
        write_one(first, "UPDATE tasks SET priority=? WHERE id='T_A'", (old,))
        return {"busy_elapsed_ms": elapsed, "read_isolation": True, "second_writer_after_release": True}


def backup_case(con, run_dir, identity, plan, source_labels):
    before = snapshot(con)
    deadline = time.monotonic() + 120
    def copy(source, target):
        source.backup(target, pages=64, progress=lambda *_: check(time.monotonic() < deadline, 'backup timeout'))
        healthy(target)
        check(snapshot(target) == before, 'backup snapshot differs')
    archive = run_dir / 'backup.sqlite'
    with closing(connect(archive, identity, create=True)) as target:
        copy(con, target)
    write_one(con, "UPDATE tasks SET priority=priority+1 WHERE id='T_A'")
    check(snapshot(con) != before, 'post-backup marker missing')
    # No mutation probes on the archive. Restore into a second, fresh file.
    with closing(connect(archive, identity)) as saved, closing(
            connect(run_dir / 'restored.sqlite', identity, create=True)) as restored:
        saved.execute('PRAGMA query_only=ON')
        copy(saved, restored)
        labels = repeatable_suite(restored, plan, 'restored')
        check(labels == source_labels, 'source/restore coverage differs')
        check(snapshot(restored) == before == snapshot(saved), 'restore changed snapshot')
    return {'snapshot_equal': True, 'post_backup_change_absent': True,
            'restore_dispatch': 'LOCKED_BY_PROCEDURE_NO_DISPATCHER', 'rechecked': labels}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--authorize-test-write', action='store_true')
    parser.add_argument('--run-dir', type=Path, required=True)
    args = parser.parse_args()
    if not args.authorize_test_write:
        parser.error('separate owner authorization and --authorize-test-write are required')
    if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 51, 3):
        raise SystemExit('BLOCKED: Python >=3.11 and SQLite >=3.51.3 required; do not install automatically')
    plan = json.loads((BASE / 'cases.json').read_text(encoding='utf-8'))
    validate_plan(plan)
    run_dir = args.run_dir
    identity = new_workspace(run_dir)
    path = run_dir / 'validation.sqlite'
    REPORT['environment'] = {'python': sys.version, 'sqlite': sqlite3.sqlite_version, 'os': sys.platform,
                             'path_check': 'Win32 attributes + lstat' if os.name == 'nt' else 'POSIX lstat only'}
    REPORT['materials'] = {name: hashlib.sha256((BASE / name).read_bytes()).hexdigest()
                           for name in ('schema.sql', 'fixtures.sql', 'cases.json', 'run_validation.py')}
    REPORT['not_automated'] = ['TaskEvent.type: owner-deferred Q07', 'extended manual evidence and history cases',
                               'physical crash', 'Go driver', 'OS isolation', 'artifact file backup']
    try:
        with closing(connect(path, identity, create=True)) as con:
            check(con.execute('PRAGMA journal_mode=WAL').fetchone() == ('wal',), 'WAL unavailable')
            REPORT['environment']['source_id'] = con.execute('SELECT sqlite_source_id()').fetchone()[0]
            REPORT['environment']['compile_options'] = con.execute('PRAGMA compile_options').fetchall()
            for label, filename in [('D01-schema', 'schema.sql'), ('D02-fixtures', 'fixtures.sql')]:
                record(label, lambda: con.executescript((BASE / filename).read_text(encoding='utf-8')) and None)
            labels = repeatable_suite(con, plan, 'source')
            record('T02-commit', lambda: commit_group(path, con, identity))
            record('C01-C02', lambda: concurrency_case(path, con, identity))
            record('C03-claim', lambda: claim_case(path, con, identity))
            record('B01-B02', lambda: backup_case(con, run_dir, identity, plan, labels))
            REPORT['status'] = 'PARTIAL_PASS'
    except Exception as exc:
        REPORT.update(status='FAIL', fatal=str(exc))
        raise
    finally:
        check(directory_identity(run_dir) == identity, 'report directory changed')
        with (run_dir / 'report.json').open('x', encoding='utf-8') as stream:
            json.dump(REPORT, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
