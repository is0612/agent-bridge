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
TI_SID = 'S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464'
SYSTEM_SID = 'S-1-5-18'
ADMINS_SID = 'S-1-5-32-544'
OWNER_RIGHTS_SID = 'S-1-3-4'
ACCESS_MASKS = {'system_root': 0x200A0, 'ancestor': 0x200A0, 'parent': 0x200A4,
                'workspace': 0x1201FF, 'file': 0x13019F}


def same_identity(expected, observed):
    check(expected and expected == observed, 'filesystem object identity changed')


def no_reparse(flags):
    check(isinstance(flags, int) and 0 <= flags < 0xFFFFFFFF and not flags & 0x400,
          'unknown attributes or reparse point')


def root_role(path, role, identity, system_root, system_identity):
    if role != 'ancestor' or path != path.parent or path != system_root:
        return role
    same_identity(system_identity, identity)
    return 'system_root'


def windows_root_role(path, role, identity):
    # Derive the OS volume independently of environment variables, drive labels
    # and user-provided arguments. No exception for mounted folders or aliases.
    if role != 'ancestor' or path != path.parent:
        return role
    import ctypes as c
    from ctypes import wintypes as w
    kernel = c.WinDLL('kernel32', use_last_error=True)
    get_directory = kernel.GetSystemWindowsDirectoryW
    get_directory.argtypes, get_directory.restype = [w.LPWSTR, w.UINT], w.UINT
    get_volume = kernel.GetVolumePathNameW
    get_volume.argtypes, get_volume.restype = [w.LPCWSTR, w.LPWSTR, w.DWORD], w.BOOL
    directory, volume = c.create_unicode_buffer(32768), c.create_unicode_buffer(32768)
    check(0 < get_directory(directory, len(directory)) < len(directory), 'unknown system directory')
    check(get_volume(directory.value, volume, len(volume)), 'unknown system volume')
    root = Path(volume.value)
    check(root.is_absolute() and root == root.parent and len(root.drive) == 2 and
          Path(directory.value).anchor.casefold() == root.anchor.casefold(), 'ambiguous OS volume')
    if path != root:
        return role
    check(path.resolve(strict=True) == root and Path(directory.value).resolve(strict=True).anchor.casefold()
          == root.anchor.casefold(), 'noncanonical OS root')
    info = os.lstat(root)
    no_reparse(info.st_file_attributes)
    check(stat.S_ISDIR(info.st_mode) and info.st_ino and info.st_dev, 'unknown root identity')
    return root_role(path, role, identity, root, (info.st_dev, info.st_ino))


def check_owner(role, owner, current, service=None):
    check(role in ACCESS_MASKS and current and owner, 'unresolved owner or role')
    if owner == TI_SID:
        # LookupAccountSidW returns SidTypeWellKnownGroup (5) for this service SID.
        check(role == 'system_root' and service == ('nt service', 'trustedinstaller', 5),
              'unconfirmed system-root service owner')
    elif role in ('workspace', 'file'):
        check(owner == current, 'private object owner mismatch')
    else:
        check(owner in (current, SYSTEM_SID, ADMINS_SID), 'untrusted object owner')


def check_ace(role, current, kind, flags, sid, mask, *, owner=None,
              expected_identity=None, observed_identity=None):
    check(role in ACCESS_MASKS and current and sid and kind in (0, 1) and not flags & ~0x1F,
          'unsupported ACE or identity')
    # sid comes from IsValidSid and ConvertSidToStringSidW, never account lookup.
    if sid == OWNER_RIGHTS_SID:
        check(role in ('workspace', 'file') and owner == current,
              'OWNER RIGHTS requires a current-user-owned workspace or file')
        same_identity(expected_identity, observed_identity)
        check(not mask & ~(0x001F01FF | 0xF0000000), 'unclassified OWNER RIGHTS access mask')
    # AccessCheck processes DENY in token/ACL order. Never subtract it by hand
    # to cancel a suspicious ALLOW. TI is not a trusted ACE principal here.
    if kind == 1 or sid == OWNER_RIGHTS_SID or sid in (current, SYSTEM_SID, ADMINS_SID):
        return
    upper = role in ('ancestor', 'system_root')
    if upper and flags & 8:  # inherit-only: recheck on the actual descendants
        return
    allowed = 0x001200A9 | 0xA0000000 | (0x06 if upper else 0)
    check(not mask & ~allowed, 'untrusted write/control or unclassified access mask')


def check_grant(role, success, granted):
    requested = ACCESS_MASKS[role]
    check(success and granted & requested == requested, 'insufficient effective rights')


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
    no_reparse(flags)
    if path == path.parent:
        drive_type = kernel.GetDriveTypeW
        drive_type.argtypes = [wintypes.LPCWSTR]
        drive_type.restype = wintypes.UINT
        check(drive_type(str(path)) == 3, "only local fixed drives are allowed")
    return flags


def windows_acl_preflight(path, role, identity):
    """Read-only SID allowlist plus AccessCheck. No token impersonation or ACL edits."""
    import ctypes as c
    from ctypes import wintypes as w
    from contextlib import ExitStack
    api = c.WinDLL('advapi32', use_last_error=True)
    kernel = c.WinDLL('kernel32', use_last_error=True)
    P, D, B = c.c_void_p, w.DWORD, w.BOOL
    PP, PD = c.POINTER(P), c.POINTER(D)

    def bind(lib, name, result, *args):
        fn = getattr(lib, name)
        fn.argtypes, fn.restype = args, result
        return fn

    def require(ok):
        if not ok:
            raise c.WinError(c.get_last_error())

    free = bind(kernel, 'LocalFree', P, P)
    close = bind(kernel, 'CloseHandle', B, P)
    convert = bind(api, 'ConvertSidToStringSidW', B, P, PP)
    valid_sid = bind(api, 'IsValidSid', B, P)

    def sid_text(ptr):
        check(ptr and valid_sid(ptr), 'invalid SID')
        string = P()
        require(convert(ptr, c.byref(string)))
        try:
            check(string.value, 'missing SID string')
            return c.wstring_at(string.value)
        finally:
            free(string)

    with ExitStack() as cleanup:
        thread = bind(kernel, 'GetCurrentThread', P)()
        token = P()
        if bind(api, 'OpenThreadToken', B, P, D, B, PP)(thread, 8, True, c.byref(token)):
            close(token)
            raise RuntimeError('impersonating thread not supported')
        check(c.get_last_error() == 1008, 'cannot establish effective token')  # ERROR_NO_TOKEN
        process = bind(kernel, 'GetCurrentProcess', P)()
        require(bind(api, 'OpenProcessToken', B, P, D, PP)(process, 0xA, c.byref(token)))
        cleanup.callback(close, token)
        duplicate = P()
        require(bind(api, 'DuplicateToken', B, P, D, PP)(token, 2, c.byref(duplicate)))
        cleanup.callback(close, duplicate)
        user = c.create_string_buffer(1024)
        size = D()
        require(bind(api, 'GetTokenInformation', B, P, D, P, D, PD)(
            token, 1, user, c.sizeof(user), c.byref(size)))
        current = sid_text(c.cast(user, PP)[0])
        owner, group, acl, sd = P(), P(), P(), P()
        read_sd = bind(api, 'GetNamedSecurityInfoW', D, w.LPCWSTR, D, D, PP, PP, PP, PP, PP)
        error = read_sd(str(path), 1, 7, c.byref(owner), c.byref(group), c.byref(acl), None, c.byref(sd))
        if error:
            raise c.WinError(error)
        cleanup.callback(free, sd)
        check(sd.value and owner.value and group.value and acl.value, 'missing owner/group/DACL')
        check(bind(api, 'IsValidSecurityDescriptor', B, P)(sd) and
              bind(api, 'IsValidAcl', B, P)(acl), 'invalid security descriptor or DACL')
        owner_sid = sid_text(owner)
        service = None
        if role == 'system_root' and owner_sid == TI_SID:
            lookup = bind(api, 'LookupAccountSidW', B, w.LPCWSTR, P, w.LPWSTR, PD, w.LPWSTR, PD, PD)
            account, domain = c.create_unicode_buffer(512), c.create_unicode_buffer(512)
            n, m, usage = D(len(account)), D(len(domain)), D()
            require(lookup(None, owner, account, c.byref(n), domain, c.byref(m), c.byref(usage)))
            service = (domain.value.casefold(), account.value.casefold(), usage.value)
        check_owner(role, owner_sid, current, service)
        observed_identity = windows_object_identity(path)
        same_identity(identity, observed_identity)
        # ACL_SIZE_INFORMATION = three DWORDs. Only standard allow/deny ACEs
        # have SID at offset 8. Reject complex/object/conditional ACEs outright.
        info = (D * 3)()
        require(bind(api, 'GetAclInformation', B, P, P, D, D)(acl, info, c.sizeof(info), 2))
        check(info[0] > 0, 'empty DACL')
        get_ace = bind(api, 'GetAce', B, P, D, PP)
        for index in range(info[0]):
            entry = P()
            require(get_ace(acl, index, c.byref(entry)))
            check(entry.value, 'missing ACE')
            kind, flags = c.string_at(entry, 2)
            length = c.c_ushort.from_address(entry.value + 2).value
            check(kind in (0, 1) and not flags & ~0x1F and length >= 16, 'unsupported ACE')
            check(16 + 4 * c.c_ubyte.from_address(entry.value + 9).value <= length, 'short SID')
            sid = sid_text(entry.value + 8)
            mask = D.from_address(entry.value + 4).value
            check_ace(role, current, kind, flags, sid, mask, owner=owner_sid,
                      expected_identity=identity, observed_identity=observed_identity)

        # FILE_GENERIC_READ, WRITE, EXECUTE and FILE_ALL_ACCESS respectively.
        mapping = (D * 4)(0x120089, 0x120116, 0x1200A0, 0x1F01FF)
        requested = ACCESS_MASKS[role]
        privileges = c.create_string_buffer(4096)
        capacity, granted, allowed = D(c.sizeof(privileges)), D(), B()
        access = bind(api, 'AccessCheck', B, P, P, D, P, P, PD, PD, c.POINTER(B))
        require(access(sd, duplicate, requested, mapping, privileges, c.byref(capacity),
                       c.byref(granted), c.byref(allowed)))
        check_grant(role, allowed.value, granted.value)


def windows_object_identity(path):
    windows_attributes(path)
    info = os.lstat(path)
    no_reparse(info.st_file_attributes)
    check(info.st_ino != 0, 'filesystem cannot identify object')
    return info.st_dev, info.st_ino


def plain_object(path, directory, role='file'):
    if os.name == "nt":
        try:
            identity = windows_object_identity(path)
            role = windows_root_role(path, role, identity)
            windows_acl_preflight(path, role, identity)
            windows_attributes(path)
            info = os.lstat(path)
            no_reparse(info.st_file_attributes)
            same_identity(identity, (info.st_dev, info.st_ino))
        except Exception as exc:
            raise SystemExit(f'BLOCKED: Windows ACL verification failed ({role}): {exc}') from exc
    elif os.name == 'posix':
        info = os.lstat(path)
    else:
        raise RuntimeError("unsupported path inspection platform")
    check(not stat.S_ISLNK(info.st_mode), "symlink forbidden")
    if directory:
        check(stat.S_ISDIR(info.st_mode), "ordinary directory required")
    else:
        check(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "single regular file required")
    check(info.st_ino != 0, "filesystem cannot identify object")
    return info.st_dev, info.st_ino


def directory_identity(path, creating=False):
    check(path.is_absolute() and '..' not in path.parts, "absolute path without parent traversal required")
    if os.name == 'nt':
        check(len(path.drive) == 2 and path.drive[1] == ':', "device and UNC paths forbidden")
        for part in path.parts[1:]:
            check(':' not in part and part == part.rstrip(' .'), "noncanonical Windows name")
    repo = BASE.parents[3].stat()
    chain = []
    for part in (*reversed(path.parents), path):
        parent = path if creating else path.parent
        role = 'parent' if part == parent else ('workspace' if part == path else 'ancestor')
        identity = plain_object(part, True, role)
        check(identity != (repo.st_dev, repo.st_ino), "workspace must be outside this repository")
        chain.append(identity)
    return tuple(chain)


def new_workspace(path):
    try:
        check(path.is_absolute() and path.name and '..' not in path.parts, "fresh absolute path required")
        if os.name == 'nt':
            check(':' not in path.name and path.name == path.name.rstrip(' .'), "invalid leaf")
            check(not path.is_reserved(), 'reserved Windows name')
        parents = directory_identity(path.parent, creating=True)
        same_identity(parents, directory_identity(path.parent, creating=True))
        path.mkdir(mode=0o700, parents=False, exist_ok=False)
        identity = directory_identity(path)
        same_identity(parents, identity[:-1])
        return identity, {}  # per-run directory chain and identities of persistent files
    except Exception as exc:
        raise SystemExit(f"BLOCKED: cannot establish a safe new directory: {exc}") from exc


@contextmanager
def boundary_check():
    try:
        yield
    except Exception as exc:
        raise SystemExit(f'BLOCKED: unsafe or unverifiable experiment path: {exc}') from exc


def verify_file(path, identity, stream=None):
    chain, files = identity
    same_identity(chain, directory_identity(path.parent))
    observed = plain_object(path, False)
    if stream is not None:
        handle = os.fstat(stream.fileno())
        same_identity((handle.st_dev, handle.st_ino), observed)
        check(path not in files, 'unexpected duplicate file creation')
        files[path] = observed
    same_identity(files.get(path), observed)


def verify_database(path, identity, fresh=False):
    # SQLite owns the lifetime of these files. Check each visible sidecar at
    # boundaries, including before re-open. Transient files between checks and
    # the native SQLite open itself are not pinned by a Python file descriptor.
    with boundary_check():
        verify_file(path, identity)
        for suffix in ('-wal', '-shm', '-journal'):
            sidecar = path.with_name(path.name + suffix)
            try:
                os.lstat(sidecar)
            except FileNotFoundError:
                continue
            check(not fresh, 'unexpected pre-existing SQLite sidecar')
            plain_object(sidecar, False)
        same_identity(identity[0], directory_identity(path.parent))


def connect(path, identity, create=False):
    if create:
        with boundary_check():
            same_identity(identity[0], directory_identity(path.parent))
            with path.open('xb') as empty:
                verify_file(path, identity, empty)
    verify_database(path, identity, fresh=create)
    con = sqlite3.connect(path.as_uri() + '?mode=rw', uri=True, isolation_level=None)
    try:
        verify_database(path, identity)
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
        clone_insert(con, 'reviews', {'id': 'R_B'}, {'id': 'R_PRIOR_B', 'source_key': 'prior-B'})
        write_one(con, "INSERT INTO review_references VALUES('P_A','T_A','A_A','R_PRIOR','R_A')")
        write_one(con, "INSERT INTO review_references VALUES('P_B','T_B','A_B','R_PRIOR_B','R_B')")
        # All mutations must work on the same fixtures before the OPEN guard.
        link_changes = {
            'artifact update': ("UPDATE review_artifacts SET criterion_id='changed' WHERE review_id='R_A'", 'review artifact update'),
            'artifact delete': ("DELETE FROM review_artifacts WHERE review_id='R_A'", 'review artifact delete'),
            'reference update': ("UPDATE review_references SET review_id='R_A',source_review_id='R_PRIOR' WHERE review_id='R_PRIOR'", 'review reference update'),
            'reference delete': ("DELETE FROM review_references WHERE review_id='R_PRIOR'", 'review reference delete'),
            'artifact inbound': ("UPDATE review_artifacts SET project_id='P_A',task_id='T_A',attempt_id='A_A',"
                                 "review_id='R_PRIOR',artifact_id='AR_A' WHERE review_id='R_B'", 'review artifact update'),
            'reference inbound': ("UPDATE review_references SET project_id='P_A',task_id='T_A',attempt_id='A_A',"
                                  "review_id='R_A',source_review_id='R_PRIOR' WHERE review_id='R_PRIOR_B'", 'review reference update'),
            'artifact outbound': ("UPDATE review_artifacts SET project_id='P_B',task_id='T_B',attempt_id='A_B',"
                                  "review_id='R_PRIOR_B',artifact_id='AR_B' WHERE review_id='R_A'", 'review artifact update'),
            'reference outbound': ("UPDATE review_references SET project_id='P_B',task_id='T_B',attempt_id='A_B',"
                                   "review_id='R_B',source_review_id='R_PRIOR_B' WHERE review_id='R_PRIOR'", 'review reference update')}
        for sql, _ in link_changes.values():
            with probe(con):
                write_one(con, sql)
                healthy(con)
        clone_insert(con, 'task_events', {'id': 'EV_B'},
                     {'id': 'EV_B_SECOND', 'seq': 2, 'source_key': 'second-B'})
        transition('EV_CANCEL', 'DISPATCHING', 'CANCELLING')
        transition('EV_RESULT', 'CANCELLING', 'VERIFYING')
        write_one(con, "UPDATE task_attempts SET phase='VERIFYING',cancel_requested_ms=1700000001500 "
                  "WHERE id='A_A'")
        con.execute("INSERT INTO cancel_cases(id,project_id,task_id,attempt_id,cancel_event,result_event,"
                    "mode,status,evidence_hash,version,created_ms,updated_ms) VALUES "
                    "('CC_A','P_A','T_A','A_A','EV_CANCEL','EV_RESULT','ACTIVE','OPEN','h1',1,"
                    "1700000001600,1700000001600)")
        identity_values = {
            'id': 'CC_OTHER', 'project_id': 'P_B', 'task_id': 'T_B', 'attempt_id': 'A_B',
            'cancel_event': 'EV_B', 'result_event': 'EV_B', 'mode': 'LATE_OTHER'}
        for field, value in identity_values.items():
            with probe(con):
                checks['identity-' + field] = rejected(lambda: write_one(con,
                    'UPDATE cancel_cases SET ' + ident(field) + "=? WHERE id='CC_A'", (value,)),
                    1811, 'OPEN cancel case identity is immutable')
        with probe(con):
            checks['whole binding'] = rejected(lambda: write_one(con,
                "UPDATE cancel_cases SET project_id='P_B',task_id='T_B',attempt_id='A_B',"
                "cancel_event='EV_B',result_event='EV_B_SECOND' WHERE id='CC_A'"),
                1811, 'OPEN cancel case identity is immutable')
        checks['case delete'] = rejected(lambda: write_one(con, "DELETE FROM cancel_cases WHERE id='CC_A'"),
                                         1811, 'OPEN cancel case cannot be deleted')
        checks['replace'] = rejected(lambda: con.execute(
            "INSERT OR REPLACE INTO cancel_cases SELECT * FROM cancel_cases WHERE id='CC_A'"),
            1811, 'cancel case replacement forbidden')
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
        for label, (sql, guard) in link_changes.items():
            deny(label, lambda: write_one(con, sql), guard)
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
        with probe(con):
            checks['rebind on resolution'] = rejected(lambda: write_one(con,
                "UPDATE cancel_cases SET id='CC_MOVE',status='RESOLVED',verdict='SEND_TO_REVIEW',"
                "owner_ref='principal-owner-A',reason='fixture',decided_ms=1700000002000,"
                "decision_event='EV_DECISION',version=3 WHERE id='CC_A'"),
                1811, 'OPEN cancel case identity is immutable')
        # Structural control only: this synthetic row is not authorization.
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
        write_one(con, "INSERT INTO review_references VALUES('P_A','T_A','A_A','R_NEW','R_A')")
        check(fixture(con, 'review_references', {'review_id': 'R_PRIOR'})['source_review_id'] == 'R_A',
              'historical review reference changed')
        check(fixture(con, 'review_artifacts', {'review_id': 'R_A'})['artifact_id'] == 'AR_A',
              'historical artifact link changed')
        check(fixture(con, 'reviews', {'id': 'R_NEW'})['context_ref'] == 'RC_NEW', 'fresh review missing')
        check(fixture(con, 'tasks', task)['state'] == 'REVIEWING', 'not an automatic acceptance')
        checks['immutable decision'] = rejected(lambda: con.execute(
            "UPDATE cancel_cases SET status='OPEN' WHERE id='CC_A'"), 1811, 'resolved cancel cases are immutable')
        checks['resolved delete'] = rejected(lambda: con.execute(
            "DELETE FROM cancel_cases WHERE id='CC_A'"), 1811, 'resolved cancel cases are immutable')
        healthy(con)
    return {'denials': checks, 'both_directions': True, 'evidence_append': True,
            'after_resolution': 'REVIEWING', 'snapshot_unchanged': True}


def late_case_scenarios(con):
    """R01-C. Late results are evidence-only and never reopen or dispatch."""
    results = []
    with probe(con):
        for prefix, source_task, mode, closed_outcome, verdict, state in (
            ('LC', 'T_A', 'LATE_CANCELLED', 'CANCELLED', 'KEEP_CANCEL', 'CANCELLED'),
            ('LO', 'T_B', 'LATE_OTHER', 'FAILED', 'ACK_LATE', 'FAILED')):
            task_id, session_id, attempt_id = f'T_{prefix}', f'S_{prefix}', f'A_{prefix}'
            cancel_event, result_event = f'EV_{prefix}_C', f'EV_{prefix}_R'
            clone_insert(con, 'tasks', {'id': source_task},
                         {'id': task_id, 'business_key': f'late/{prefix}', 'state': state,
                          'version': 9, 'event_seq': 0, 'next_no': 2})
            clone_insert(con, 'agent_sessions', {'id': 'S_A' if prefix == 'LC' else 'S_B'},
                         {'id': session_id, 'task_id': task_id, 'external_ref': f'late-{prefix}',
                          'state': 'CLOSED', 'closed_ms': 1700000010000})
            clone_insert(con, 'task_attempts', {'id': 'A_A' if prefix == 'LC' else 'A_B'},
                         {'id': attempt_id, 'task_id': task_id, 'session_id': session_id, 'no': 1,
                          'dispatch_key': f'late-{prefix}', 'phase': 'CLOSED',
                          'outcome': closed_outcome, 'closed_ms': 1700000010000})
            project = 'P_A' if prefix == 'LC' else 'P_B'
            def event(key, seq, old, new):
                clone_insert(con, 'task_events', {'id': 'EV_A' if prefix == 'LC' else 'EV_B'},
                             {'id': key, 'task_id': task_id, 'attempt_id': attempt_id,
                              'seq': seq, 'source_key': key, 'before_state': old,
                              'after_state': new, 'task_version': 8 if seq == 1 else 9})
                write_one(con, 'UPDATE tasks SET event_seq=? WHERE id=?', (seq, task_id))
            event(cancel_event, 1, 'RUNNING', 'CANCELLING')
            event('STOP_' + prefix, 2, 'CANCELLING', state)
            write_one(con, 'INSERT INTO task_attempt_links VALUES(?,?,?)', (project, task_id, attempt_id))
            original = snapshot(con)
            old_task = fixture(con, 'tasks', {'id': task_id})
            event(result_event, 3, state, state)
            insert(con, 'cancel_cases', {
                'id': f'CC_{prefix}', 'project_id': 'P_A' if prefix == 'LC' else 'P_B',
                'task_id': task_id, 'attempt_id': attempt_id, 'cancel_event': cancel_event,
                'result_event': result_event, 'mode': mode, 'status': 'OPEN',
                'evidence_hash': f'late-{prefix}-before', 'version': 1,
                'created_ms': 1700000010100, 'updated_ms': 1700000010100})
            clone_insert(con, 'artifacts', {'id': 'AR_A' if prefix == 'LC' else 'AR_B'},
                         {'id': f'AR_{prefix}', 'task_id': task_id, 'attempt_id': attempt_id,
                          'object_key': f'late/{prefix}', 'source_key': f'late/{prefix}'})
            insert(con, 'case_artifacts', {'project_id': 'P_A' if prefix == 'LC' else 'P_B',
                   'task_id': task_id, 'attempt_id': attempt_id, 'case_id': f'CC_{prefix}',
                   'artifact_id': f'AR_{prefix}'})
            case_id = 'CC_' + prefix
            write_one(con, "UPDATE cancel_cases SET evidence_hash='late-expanded',version=2,"
                      "updated_ms=1700000010150 WHERE id=? AND version=1 AND status='OPEN'", (case_id,))
            errors = {}
            for target in ('QUEUED','DISPATCHING','RUNNING','VERIFYING','REWORK','DELIVERED',
                           'REVIEWING','PENDING_ACCEPTANCE','ACCEPTED'):
                errors[target] = rejected(lambda: write_one(con, 'UPDATE tasks SET state=? WHERE id=?',
                                           (target, task_id)), 1811, 'OPEN cancel case blocks task transition')
            errors['retry'] = rejected(lambda: clone_insert(con, 'task_attempts', {'id': attempt_id},
                {'id': 'NEXT', 'no': 2, 'dispatch_key': 'next', 'session_id': None, 'phase': 'PREPARED',
                 'closed_ms': None, 'outcome': None}), 1811, 'OPEN cancel case blocks new attempt')
            for action, sql in [('update', 'UPDATE task_attempts SET manifest_hash=\'different\' WHERE id=?'),
                                ('delete', 'DELETE FROM task_attempts WHERE id=?')]:
                errors[action] = rejected(lambda: write_one(con, sql, (attempt_id,)), 1811,
                                          'closed attempts are immutable')
            # Only invalid mode/verdict combinations are attempted. Never grant
            # an owner decision. The allowed outcome requires a separate business test.
            for wrong in sorted({'KEEP_CANCEL', 'ACK_LATE', 'SEND_TO_REVIEW', 'INVALID'} - {verdict}):
                with probe(con):
                    event('BAD_' + prefix, 4, state, state)
                    errors[wrong] = rejected(lambda: write_one(con,
                        "UPDATE cancel_cases SET status='RESOLVED',verdict=?,owner_ref=?,reason='invalid probe',"
                        "decided_ms=1700000010200,decision_event=?,version=3 WHERE id=? AND status='OPEN'",
                        (wrong, 'principal-owner-' + project[-1], 'BAD_' + prefix, case_id)), 275)
                    check('LATE_OTHER' in errors[wrong]['message'], 'wrong verdict constraint')
            current = snapshot(con)
            for table in original.keys() - {'tasks','task_events','sqlite_sequence','cancel_cases',
                                             'artifacts','case_artifacts'}:
                check(original[table] == current[table], 'late result modified ' + table)
            for table in ('task_events','cancel_cases','artifacts','case_artifacts'):
                check(len(current[table]) == len(original[table]) + 1 and
                      all(r in current[table] for r in original[table]), 'not append-only: ' + table)
            check(fixture(con, 'tasks', {'id': task_id}) == old_task | {'event_seq': 3},
                  'late result changed the task beyond its event cursor')
            case = fixture(con, 'cancel_cases', {'id': case_id})
            check((case['mode'], case['status'], case['version'], case['evidence_hash']) ==
                  (mode, 'OPEN', 2, 'late-expanded'), 'case binding, resolution or version drift')
            check(fixture(con, 'case_artifacts', {'case_id': case_id})['artifact_id'] == f'AR_{prefix}',
                  'late artifact not attached to the original case')
            healthy(con)
            results.append({'mode': mode, 'initial_state': state, 'final_state': state, 'denials': errors,
                            'only_permitted_verdict': verdict, 'owner_authorization': 'NOT_RUN',
                            'case_status': 'OPEN', 'closed_attempt_unchanged': True})
    return results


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
    run('R01-late-cases', lambda: late_case_scenarios(con))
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
        verify_database(archive, identity)
    write_one(con, "UPDATE tasks SET priority=priority+1 WHERE id='T_A'")
    check(snapshot(con) != before, 'post-backup marker missing')
    # No mutation probes on the archive. Restore into a second, fresh file.
    with closing(connect(archive, identity)) as saved, closing(
            connect(run_dir / 'restored.sqlite', identity, create=True)) as restored:
        saved.execute('PRAGMA query_only=ON')
        copy(saved, restored)
        verify_database(run_dir / 'restored.sqlite', identity)
        labels = repeatable_suite(restored, plan, 'restored')
        verify_database(run_dir / 'restored.sqlite', identity)
        check(labels == source_labels, 'source/restore coverage differs')
        check(snapshot(restored) == before == snapshot(saved), 'restore changed snapshot')
    return {'snapshot_equal': True, 'post_backup_change_absent': True,
            'restore_dispatch': 'LOCKED_BY_PROCEDURE_NO_DISPATCHER', 'rechecked': labels}


def acl_self_test():
    """Pure policy examples only. No Windows ACL, filesystem or SQLite operations."""
    from pathlib import PureWindowsPath
    system = PureWindowsPath('C:/')
    user, outsider = 'mock-user', 'mock-other'
    service = ('nt service', 'trustedinstaller', 5)
    obj = (7, 42)
    results = []

    def example(name, operation, blocked=False):
        try:
            operation()
        except AssertionError as exc:
            status, reason = 'BLOCKED', str(exc)
        else:
            status, reason = 'CONTINUE', ''
        expected = 'BLOCKED' if blocked else 'CONTINUE'
        results.append({'id': name, 'expected': expected, 'observed': status, 'reason': reason,
                        'status': 'PASS' if status == expected else 'FAIL'})

    def root(owner, account=service, path=system, identity=obj, role='ancestor'):
        actual = root_role(path, role, identity, system, obj)
        check_owner(actual, owner, user, account)
        return actual

    example('TI-system-root', lambda: root(TI_SID))
    example('SYSTEM-root', lambda: root(SYSTEM_SID))
    example('Administrators-root', lambda: root(ADMINS_SID))
    example('TI-other-drive', lambda: root(TI_SID, path=PureWindowsPath('D:/')), True)
    example('TI-ordinary-ancestor', lambda: root(TI_SID, path=system / 'Users'), True)
    example('TI-unresolved-service', lambda: root(TI_SID, None), True)
    example('TI-wrong-domain', lambda: root(TI_SID, ('mock', 'trustedinstaller', 5)), True)
    example('TI-wrong-SID-type', lambda: root(TI_SID, ('nt service', 'trustedinstaller', 1)), True)
    example('name-only', lambda: root(outsider), True)
    example('missing-owner', lambda: root(None), True)
    example('root-object-changed', lambda: root(TI_SID, identity=(7, 43)), True)
    example('parent-chain-changed', lambda: same_identity((obj,), ((8, 42),)), True)
    example('unknown-reparse', lambda: no_reparse(None), True)
    example('junction', lambda: no_reparse(0x410), True)
    example('plain-directory', lambda: no_reparse(0x10))
    for role in ('parent', 'workspace', 'file'):
        example(role + '-TI', lambda: root(TI_SID, role=role), True)
        example(role + '-user', lambda: check_owner(role, user, user))
        example(role + '-outsider', lambda: check_owner(role, outsider, user), True)
        example(role + '-write', lambda: check_ace(role, user, 0, 0, outsider, 2), True)
        example(role + '-inherited-write', lambda: check_ace(role, user, 0, 0x13, outsider, 4), True)
    example('root-ordinary-sibling', lambda: check_ace(root(TI_SID), user, 0, 0, outsider, 4))
    example('root-inherit-only', lambda: check_ace(root(TI_SID), user, 0, 11, outsider, 0xE0010000))
    example('root-TI-write-ACE', lambda: check_ace(root(TI_SID), user, 0, 0, TI_SID, 2 ** 30), True)
    for mask in (0x40, 0x10000, 0x40000, 0x80000, 0x100, 0x10000000):
        example('root-block-' + hex(mask), lambda: check_ace(root(TI_SID), user, 0, 0, outsider, mask), True)
    example('complex-ACE', lambda: check_ace(root(TI_SID), user, 5, 0, user, 1), True)
    example('unknown-ACE-flags', lambda: check_ace('parent', user, 0, 0x80, user, 1), True)
    for flags in (0, 0x10):
        def denied():
            check_ace('workspace', user, 1, flags, user, 2)
            check_grant('workspace', False, 0)
        example('mock-denied-' + hex(flags), denied, True)
    example('TI-insufficient-grant', lambda: check_grant(root(TI_SID), True, 0x80), True)
    example('TI-grant', lambda: check_grant(root(TI_SID), True, 0x200A0))

    owner_allow = (0, 0, OWNER_RIGHTS_SID, 0x001F01FF)

    def owner_rights(role='workspace', owner=user, observed=obj, entries=(owner_allow,)):
        for entry in entries:
            check_ace(role, user, *entry, owner=owner, expected_identity=obj,
                      observed_identity=observed)

    for role in ('workspace', 'file'):
        example('owner-rights-' + role, lambda: owner_rights(role))
        example('owner-rights-wrong-owner-' + role, lambda: owner_rights(role, outsider), True)
    for role in ('ancestor', 'parent', 'system_root'):
        example('owner-rights-' + role, lambda: owner_rights(role), True)
    example('owner-rights-missing-owner', lambda: owner_rights(owner=None), True)
    example('owner-rights-unresolved-sid',
            lambda: owner_rights(entries=((0, 0, None, owner_allow[3]),)), True)
    example('owner-rights-name-only',
            lambda: owner_rights(entries=((0, 0, 'OWNER RIGHTS', owner_allow[3]),)), True)
    example('owner-rights-with-untrusted-write',
            lambda: owner_rights(entries=(owner_allow, (0, 0x10, outsider, 2))), True)
    example('owner-rights-with-complex-ace',
            lambda: owner_rights(entries=(owner_allow, (5, 0, user, 1))), True)
    example('owner-rights-identity-changed', lambda: owner_rights(observed=(7, 43)), True)
    example('owner-rights-identity-unavailable', lambda: owner_rights(observed=None), True)
    example('owner-rights-unknown-mask',
            lambda: owner_rights(entries=((0, 0, OWNER_RIGHTS_SID, 0x00200000),)), True)
    example('owner-rights-unsupported-flags',
            lambda: owner_rights(entries=((0, 0x80, OWNER_RIGHTS_SID, 2),)), True)
    for flags in (0, 0x10):
        deny = (1, flags, OWNER_RIGHTS_SID, 2)
        example('owner-rights-deny-then-allow-' + hex(flags),
                lambda: owner_rights(entries=(deny, owner_allow)))
        example('owner-rights-allow-then-deny-' + hex(flags),
                lambda: owner_rights(entries=(owner_allow, deny)))
        example('owner-rights-deny-wrong-owner-' + hex(flags),
                lambda: owner_rights(owner=outsider, entries=(deny,)), True)

    print(json.dumps({'scope': 'simulated policy only', 'windows_acl': 'NOT_TESTED',
                      'V02': 'NOT_TESTED', 'cases': results}, indent=2))
    check(all(r['status'] == 'PASS' for r in results), 'policy example failed')


def windows_accesscheck_self_test():
    """Use native security descriptors in memory, without attaching them to objects."""
    if os.name != 'nt':
        print(json.dumps({'windows_accesscheck': 'NOT_TESTED', 'reason': 'requires Windows'}))
        return

    import ctypes as c
    from contextlib import ExitStack
    from ctypes import wintypes as w

    api = c.WinDLL('advapi32', use_last_error=True)
    kernel = c.WinDLL('kernel32', use_last_error=True)
    P, D, B = c.c_void_p, w.DWORD, w.BOOL
    PP, PD, PB = c.POINTER(P), c.POINTER(D), c.POINTER(B)

    def bind(lib, name, result, *args):
        fn = getattr(lib, name)
        fn.argtypes, fn.restype = args, result
        return fn

    def require(ok):
        if not ok:
            raise c.WinError(c.get_last_error())

    close = bind(kernel, 'CloseHandle', B, P)
    free = bind(kernel, 'LocalFree', P, P)
    valid_sid = bind(api, 'IsValidSid', B, P)
    sid_string = bind(api, 'ConvertSidToStringSidW', B, P, PP)

    def sid_text(sid):
        check(sid and valid_sid(sid), 'invalid SID in test input')
        text = P()
        require(sid_string(sid, c.byref(text)))
        try:
            return c.wstring_at(text.value)
        finally:
            free(text)

    with ExitStack() as cleanup:
        process = bind(kernel, 'GetCurrentProcess', P)()
        token, duplicate = P(), P()
        require(bind(api, 'OpenProcessToken', B, P, D, PP)(process, 0xA, c.byref(token)))
        cleanup.callback(close, token)
        require(bind(api, 'DuplicateToken', B, P, D, PP)(token, 2, c.byref(duplicate)))
        cleanup.callback(close, duplicate)
        user = c.create_string_buffer(1024)
        size = D()
        require(bind(api, 'GetTokenInformation', B, P, D, P, D, PD)(
            token, 1, user, c.sizeof(user), c.byref(size)))
        current = sid_text(c.cast(user, PP)[0])
        other = SYSTEM_SID if current != SYSTEM_SID else ADMINS_SID
        build = bind(api, 'ConvertStringSecurityDescriptorToSecurityDescriptorW',
                     B, w.LPCWSTR, D, PP, PD)
        get_owner = bind(api, 'GetSecurityDescriptorOwner', B, P, PP, PB)
        get_dacl = bind(api, 'GetSecurityDescriptorDacl', B, P, PB, PP, PB)
        get_ace = bind(api, 'GetAce', B, P, D, PP)
        acl_info = bind(api, 'GetAclInformation', B, P, P, D, D)
        access = bind(api, 'AccessCheck', B, P, P, D, P, P, PD, PD, PB)
        role = 'workspace'
        requested = ACCESS_MASKS[role]
        owner_allow = (0, OWNER_RIGHTS_SID, requested)
        owner_deny = (1, OWNER_RIGHTS_SID, 2)
        user_allow = (0, current, requested)
        user_deny = (1, current, 2)
        object_ace = (5, current, 2)
        cases = (
            ('owner-allow', current, (owner_allow,), 'PASS'),
            ('owner-deny', current, (owner_deny,), 'BLOCKED'),
            ('user-deny-before-owner-allow', current, (user_deny, owner_allow), 'BLOCKED'),
            ('owner-allow-before-user-deny', current, (owner_allow, user_deny), 'PASS'),
            ('owner-deny-before-user-allow', current, (owner_deny, user_allow), 'BLOCKED'),
            ('user-allow-before-owner-deny', current, (user_allow, owner_deny), 'PASS'),
            ('owner-mismatch', other, (owner_allow,), 'NOT_TESTED'),
            ('unsupported-ace', current, (owner_allow, object_ace), 'NOT_TESTED'),
        )
        results = []
        for name, owner, entries, expected in cases:
            tokens = {0: 'A', 1: 'D', 5: 'OA'}
            dacl = ''.join(f'({tokens[kind]};;{mask:#x};'
                           f'{"00000000-0000-0000-0000-000000000001" if kind == 5 else ""};;{sid})'
                           for kind, sid, mask in entries)
            sd = P()
            require(build(f'O:{owner}G:{current}D:{dacl}', 1, c.byref(sd), None))
            try:
                actual_owner, acl, present, defaulted = P(), P(), B(), B()
                require(get_owner(sd, c.byref(actual_owner), c.byref(defaulted)))
                require(get_dacl(sd, c.byref(present), c.byref(acl), c.byref(defaulted)))
                info = (D * 3)()
                check(present.value and acl.value, 'missing test DACL')
                require(acl_info(acl, info, c.sizeof(info), 2))
                check(info[0] == len(entries), 'unexpected test ACE count')
                decoded = []
                for index, (expected_kind, expected_sid, expected_mask) in enumerate(entries):
                    entry = P()
                    require(get_ace(acl, index, c.byref(entry)))
                    kind, flags = c.string_at(entry, 2)
                    mask = D.from_address(entry.value + 4).value
                    check((kind, flags, mask) == (expected_kind, 0, expected_mask),
                          'unexpected test ACE or order')
                    sid = sid_text(entry.value + 8) if kind in (0, 1) else None
                    check(sid is None or sid == expected_sid, 'unexpected test ACE SID or order')
                    decoded.append((kind, flags, sid, mask))

                owner_sid = sid_text(actual_owner)
                check(owner_sid == owner, 'unexpected test descriptor owner')
                policy, observed, reason, granted = 'PASS', 'NOT_TESTED', '', None
                try:
                    check_owner(role, owner_sid, current)
                    for entry in decoded:
                        # The synthetic identity exercises only the policy gate.
                        check_ace(role, current, *entry, owner=owner_sid,
                                  expected_identity=(1, 1), observed_identity=(1, 1))
                except AssertionError as exc:
                    policy, reason = 'BLOCKED', str(exc)
                else:
                    mapping = (D * 4)(0x120089, 0x120116, 0x1200A0, 0x1F01FF)
                    privileges = c.create_string_buffer(4096)
                    capacity, rights, allowed = D(c.sizeof(privileges)), D(), B()
                    require(access(sd, duplicate, requested, mapping, privileges, c.byref(capacity),
                                   c.byref(rights), c.byref(allowed)))
                    granted = hex(rights.value)
                    observed = 'PASS' if allowed.value and rights.value == requested else 'BLOCKED'
                expected_policy = 'BLOCKED' if expected == 'NOT_TESTED' else 'PASS'
                results.append({'id': name, 'policy': policy, 'accesscheck': observed,
                                'granted': granted, 'expected_accesscheck': expected, 'reason': reason,
                                'status': 'PASS' if (policy, observed) == (expected_policy, expected)
                                else 'FAIL'})
            finally:
                free(sd)
        print(json.dumps({'scope': 'native Windows AccessCheck with in-memory descriptors',
                          'other_tokens': 'NOT_TESTED', 'cases': results}, indent=2))
        check(all(row['status'] == 'PASS' for row in results), 'Windows AccessCheck case failed')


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
                             'path_check': 'Win32 attributes, SID, DACL, AccessCheck, identity' if os.name == 'nt' else 'POSIX lstat only'}
    REPORT['materials'] = {name: hashlib.sha256((BASE / name).read_bytes()).hexdigest()
                           for name in ('schema.sql', 'fixtures.sql', 'cases.json', 'run_validation.py')}
    REPORT['not_automated'] = ['TaskEvent.type: owner-deferred Q07', 'extended manual evidence and history cases',
                               'NOT_RUN: owner-authorized late-case adjudication and external effects',
                               'physical crash', 'Go driver', 'OS isolation', 'artifact file backup']
    try:
        with closing(connect(path, identity, create=True)) as con:
            check(con.execute('PRAGMA journal_mode=WAL').fetchone() == ('wal',), 'WAL unavailable')
            REPORT['environment']['source_id'] = con.execute('SELECT sqlite_source_id()').fetchone()[0]
            REPORT['environment']['compile_options'] = con.execute('PRAGMA compile_options').fetchall()
            for label, filename in [('D01-schema', 'schema.sql'), ('D02-fixtures', 'fixtures.sql')]:
                record(label, lambda: con.executescript((BASE / filename).read_text(encoding='utf-8')) and None)
                verify_database(path, identity)
            labels = repeatable_suite(con, plan, 'source')
            verify_database(path, identity)
            record('T02-commit', lambda: commit_group(path, con, identity))
            record('C01-C02', lambda: concurrency_case(path, con, identity))
            record('C03-claim', lambda: claim_case(path, con, identity))
            record('B01-B02', lambda: backup_case(con, run_dir, identity, plan, labels))
            verify_database(path, identity)
            REPORT['status'] = 'PARTIAL_PASS'
    except Exception as exc:
        REPORT.update(status='FAIL', fatal=str(exc))
        raise
    finally:
        # A security stop must not initiate further file creation.
        if not isinstance(sys.exception(), (SystemExit, KeyboardInterrupt)):
            with boundary_check():
                same_identity(identity[0], directory_identity(run_dir))
                report_path = run_dir / 'report.json'
                with report_path.open('x', encoding='utf-8') as stream:
                    verify_file(report_path, identity, stream)
                    json.dump(REPORT, stream, ensure_ascii=False, indent=2)
                    stream.flush()
                    verify_file(report_path, identity)


if __name__ == '__main__':
    if sys.argv[1:] == ['--acl-self-test']:
        acl_self_test()
    elif sys.argv[1:] == ['--windows-accesscheck-self-test']:
        windows_accesscheck_self_test()
    else:
        main()
