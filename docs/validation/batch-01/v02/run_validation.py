"""Independent, NOT RUN test preparation. Never accepts an existing database.

Execution requires separate owner authorization. No network, subprocess, cleanup,
production import, dependency installation, or DSH calls are implemented here.
"""
import argparse
import hashlib
import json
import sqlite3
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
REPORT = {"baseline": "6efec6d3b68c6eed4c80fda35e2e966d6b33f466", "results": []}


def check(value, message):
    if not value:
        raise AssertionError(message)


def ident(name):
    check(name.replace("_", "").isalnum(), "invalid identifier")
    return '"' + name + '"'


def connect(path, create=False):
    mode = "rwc" if create else "rw"
    con = sqlite3.connect(path.as_uri() + "?mode=" + mode, uri=True, isolation_level=None)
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
    data = {}
    for table in tables(con):
        rows = con.execute("SELECT * FROM " + ident(table)).fetchall()
        data[table] = sorted(rows, key=repr)
    return data


def healthy(con):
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


def clone_insert(con, table, where_values, changes):
    where, args = predicate(where_values)
    cursor = con.execute("SELECT * FROM " + ident(table) + " WHERE " + where, args)
    row = cursor.fetchone()
    check(row is not None and cursor.fetchone() is None, "one clone source required")
    values = dict(zip([c[0] for c in cursor.description], row))
    if "offset" in values:
        values.pop("offset")
    values.update(changes)
    con.execute("INSERT INTO " + ident(table) + " (" + ",".join(ident(k) for k in values) +
                ") VALUES (" + ",".join("?" for _ in values) + ")", list(values.values()))


def unique_cases(con):
    probes = [
        ("task_attempts", {"id": "A_A"}, {"id": "A_UNIQUE", "no": 99, "dispatch_key": "K_UNIQUE", "session_id": None}),
        ("project_memories", {"id": "M_A"}, {"id": "M_UNIQUE", "rev": 99}),
        ("tasks", {"id": "T_A"}, {"id": "T_UNIQUE"})
    ]
    before = snapshot(con)
    for table, where, changes in probes:
        con.execute("SAVEPOINT uq")
        try:
            try:
                clone_insert(con, table, where, changes)
                raise AssertionError("duplicate uniqueness succeeded")
            except sqlite3.IntegrityError as exc:
                check(exc.sqlite_errorcode == 2067, "expected SQLITE_CONSTRAINT_UNIQUE")
        finally:
            con.execute("ROLLBACK TO uq")
            con.execute("RELEASE uq")
        check(snapshot(con) == before, "unique probe left changes")
    return {"unique_constraints": len(probes), "actual_code": 2067,
            "session_uniqueness": "manual independent-case preparation required"}


def commit_group(path, con):
    before = con.execute("SELECT version,event_seq FROM tasks WHERE id='T_A'").fetchone()
    con.execute("BEGIN IMMEDIATE")
    try:
        con.execute("UPDATE tasks SET version=version+1,event_seq=event_seq+1 WHERE id='T_A'")
        clone_insert(con, "task_events", {"id": "EV_A"},
                     {"id": "EV_T02", "seq": before[1] + 1, "source_key": "T02", "task_version": before[0] + 1})
        con.execute("COMMIT")
    except BaseException:
        if con.in_transaction:
            con.execute("ROLLBACK")
        raise
    reopened = connect(path)
    try:
        check(reopened.execute("SELECT version,event_seq FROM tasks WHERE id='T_A'").fetchone() ==
              (before[0] + 1, before[1] + 1), "task group not durable")
        check(reopened.execute("SELECT task_version FROM task_events WHERE id='EV_T02'").fetchone() ==
              (before[0] + 1,), "event group not durable")
        healthy(reopened)
    finally:
        reopened.close()
    return {"task_and_event_committed": True, "new_connection_fk": 1}


def claim_case(path, first):
    # Prepare a new synthetic ready task. This is test setup, not a product
    # state transition service. All allocation effects stay in one transaction.
    first.execute("BEGIN IMMEDIATE")
    try:
        first.execute("UPDATE tasks SET state='QUEUED',version=version+1,event_seq=1 WHERE id='T_A2'")
        queued_version = first.execute("SELECT version FROM tasks WHERE id='T_A2'").fetchone()[0]
        clone_insert(first, "task_events", {"id": "EV_A"},
                     {"id": "EV_QUEUE_A2", "task_id": "T_A2", "attempt_id": None, "seq": 1,
                      "source_key": "QUEUE_A2", "type": "queued", "before_state": "DRAFT",
                      "after_state": "QUEUED", "task_version": queued_version})
        offset = first.execute("SELECT offset FROM task_events WHERE id='EV_QUEUE_A2'").fetchone()[0]
        first.execute("UPDATE tasks SET queued_offset=? WHERE id='T_A2'", (offset,))
        first.execute("COMMIT")
    except BaseException:
        if first.in_transaction:
            first.execute("ROLLBACK")
        raise
    second = connect(path)
    try:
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
                    con.execute("ROLLBACK")
                    continue
                clone_insert(con, "task_attempts", {"id": "A_A"},
                             {"id": "A_C03", "task_id": "T_A2", "no": 1,
                              "session_id": "S_A2", "dispatch_key": "K_C03"})
                con.execute("INSERT INTO task_attempt_links(project_id,task_id,attempt_id) VALUES('P_A','T_A2','A_C03')")
                clone_insert(con, "task_events", {"id": "EV_A"},
                             {"id": "EV_C03", "task_id": "T_A2", "attempt_id": "A_C03", "seq": 2,
                              "source_key": "CLAIM_C03", "task_version": observed[index] + 1})
                bound = con.execute("SELECT bound FROM reservations WHERE attempt_id='A_A'").fetchone()[0]
                count = con.execute("UPDATE budgets SET reserved=reserved+?,version=version+1 "
                                    "WHERE id='BUD_A' AND cap-used-reserved-unknown>=?", (bound, bound)).rowcount
                check(count == 1, "test budget unavailable")
                clone_insert(con, "reservations", {"attempt_id": "A_A"},
                             {"attempt_id": "A_C03", "task_id": "T_A2"})
                clone_insert(con, "command_receipts", {"project_id": "P_A", "idem_key": "idem-A"},
                             {"idem_key": "CLAIM_C03", "resource_id": "T_A2"})
                con.execute("COMMIT")
            except BaseException:
                if con.in_transaction:
                    con.execute("ROLLBACK")
                raise
        check(outcomes == [1, 0], "claim did not have exactly one winner")
        check(first.execute("SELECT count(*) FROM task_attempts WHERE task_id='T_A2'").fetchone() == (1,),
              "duplicate claim attempt")
        healthy(first)
        return {"conditional_rows": outcomes, "attempts": 1, "atomic_budget_receipt_event": True}
    finally:
        second.close()


def record(case_id, action):
    started = time.monotonic()
    try:
        detail = action()
        REPORT["results"].append({"id": case_id, "status": "PASS", "detail": detail})
    except Exception as exc:
        REPORT["results"].append({"id": case_id, "status": "FAIL", "error": str(exc),
                                  "sqlite_code": getattr(exc, "sqlite_errorcode", None)})
        raise
    finally:
        if REPORT["results"] and REPORT["results"][-1]["id"] == case_id:
            REPORT["results"][-1]["elapsed_ms"] = round((time.monotonic() - started) * 1000)


def predicate(values):
    return " AND ".join(ident(k) + "=?" for k in values), list(values.values())


def mutation(con, case, style, bad):
    table = case["table"]
    where, args = predicate(case["where"])
    cursor = con.execute("SELECT * FROM " + ident(table) + " WHERE " + where, args)
    row = cursor.fetchone()
    check(row is not None and cursor.fetchone() is None, "fixture must select exactly one row")
    values = dict(zip([c[0] for c in cursor.description], row))
    check(set(case["overrides"]).issubset(values), "case references missing column")
    if style == "insert":
        # Clone with fresh uniqueness keys. Never delete session/history parents.
        # The task pointer has no standalone ID and is replaced inside savepoint.
        if table == "task_attempt_links":
            con.execute("DELETE FROM " + ident(table) + " WHERE " + where, args)
        for key in ("id", "nonce", "external_ref", "source_key", "object_key", "dispatch_key"):
            if key in values and values[key] is not None:
                values[key] = str(values[key]) + "_PROBE"
        if table == "review_artifacts":
            values["criterion_id"] = str(values["criterion_id"]) + "_PROBE"
        if bad:
            values.update(case["overrides"])
        columns = ",".join(ident(k) for k in values)
        con.execute("INSERT INTO " + ident(table) + " (" + columns + ") VALUES (" +
                    ",".join("?" for _ in values) + ")", list(values.values()))
    else:
        changes = case["overrides"] if bad else {k: values[k] for k in case["overrides"]}
        con.execute("UPDATE " + ident(table) + " SET " +
                    ",".join(ident(k) + "=?" for k in changes) + " WHERE " + where,
                    list(changes.values()) + args)


def constraint_case(con, case, style):
    before = snapshot(con)
    details = []
    for bad in (False, True):
        con.execute("SAVEPOINT probe")
        actual = None
        try:
            mutation(con, case, style, bad)
        except sqlite3.Error as exc:
            actual = getattr(exc, "sqlite_errorcode", None)
            if not bad or actual != case["expected"]:
                raise
        finally:
            con.execute("ROLLBACK TO probe")
            con.execute("RELEASE probe")
        if bad:
            check(actual == case["expected"], "invalid relation unexpectedly succeeded")
        else:
            check(actual is None, "valid control failed")
        check(snapshot(con) == before, "savepoint left changes")
        details.append({"control": not bad, "actual_code": actual})
    return details


def rollback_case(con):
    before = snapshot(con)
    con.execute("BEGIN IMMEDIATE")
    try:
        con.execute("UPDATE tasks SET priority=priority+1,version=version+1 WHERE id='T_A'")
        seq, ver = con.execute("SELECT event_seq,version FROM tasks WHERE id='T_A'").fetchone()
        clone_insert(con, "task_events", {"id": "EV_A"},
                     {"id": "EV_ROLLBACK", "seq": seq + 1, "source_key": "ROLLBACK", "task_version": ver})
        # This invalid approval is deliberately executed after a valid write.
        row = con.execute("SELECT * FROM approvals WHERE id='AP_A'")
        values = dict(zip([c[0] for c in row.description], row.fetchone()))
        values.update(id="AP_ROLLBACK", nonce="NONCE_ROLLBACK", task_id="T_B", attempt_id=None,
                      binding_level="TASK", target_agent_id=None)
        con.execute("INSERT INTO approvals (" + ",".join(ident(k) for k in values) +
                    ") VALUES (" + ",".join("?" for _ in values) + ")", list(values.values()))
        raise AssertionError("invalid approval succeeded")
    except sqlite3.IntegrityError as exc:
        check(exc.sqlite_errorcode == 787, "wrong rollback failure")
        check(con.in_transaction, "test must observe statement failure before explicit rollback")
    finally:
        if con.in_transaction:
            con.execute("ROLLBACK")
    check(snapshot(con) == before, "transaction not fully rolled back")
    return {"actual_code": 787, "all_tables_unchanged": True}


def concurrency_case(path, first):
    second = connect(path)
    reader = connect(path)
    try:
        check(second.execute("PRAGMA journal_mode").fetchone() == ("wal",), "WAL required")
        old = reader.execute("SELECT priority FROM tasks WHERE id='T_A'").fetchone()[0]
        reader.execute("PRAGMA query_only=ON")
        first.execute("BEGIN IMMEDIATE")
        first.execute("UPDATE tasks SET priority=priority+1 WHERE id='T_A'")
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
        first.execute("UPDATE tasks SET priority=? WHERE id='T_A'", (old,))
        return {"busy_elapsed_ms": elapsed, "read_isolation": True, "second_writer_after_release": True}
    finally:
        for con in (first, second, reader):
            if con.in_transaction:
                con.execute("ROLLBACK")
        second.close()
        reader.close()


def backup_case(path, con, run_dir, cases):
    backup_path = run_dir / "backup.sqlite"
    target = connect(backup_path, create=True)
    try:
        before = snapshot(con)
        con.backup(target, pages=64, progress=lambda *_: check(time.monotonic() < deadline, "backup timeout"))
        healthy(target)
        check(snapshot(target) == before, "backup snapshot differs")
    finally:
        target.close()
    con.execute("UPDATE tasks SET priority=priority+1 WHERE id='T_A'")
    restored = connect(backup_path)
    try:
        check(snapshot(restored) == before, "old snapshot changed with source")
        healthy(restored)
        for case in cases:
            if case["id"] in ("N1", "N2", "N3", "N4", "N5a", "N5b"):
                constraint_case(restored, case, "update")
        return {"snapshot_equal": True, "post_backup_change_absent": True,
                "restore_dispatch": "LOCKED_BY_PROCEDURE_NO_DISPATCHER", "negative_rechecks": 6}
    finally:
        restored.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorize-test-write", action="store_true")
    parser.add_argument("--run-dir", type=Path, required=True)
    args = parser.parse_args()
    if not args.authorize_test_write:
        parser.error("separate owner authorization and --authorize-test-write are required")
    run_dir = args.run_dir.absolute()
    check(not run_dir.exists(), "run directory must not exist")
    check(run_dir.parent.is_dir(), "approved parent must already exist")
    for ancestor in (run_dir.parent, *run_dir.parent.parents):
        check(not ancestor.is_symlink() and not getattr(ancestor, "is_junction", lambda: False)(),
              "reparse parents are forbidden")
    check(not run_dir.is_relative_to(BASE.parents[3]), "use a separate workspace outside repository")
    if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 51, 3):
        raise SystemExit("BLOCKED: Python >=3.11 and SQLite >=3.51.3 required; do not install automatically")
    run_dir.mkdir()
    REPORT["environment"] = {"python": sys.version, "sqlite": sqlite3.sqlite_version}
    REPORT["materials"] = {name: hashlib.sha256((BASE / name).read_bytes()).hexdigest()
                           for name in ("schema.sql", "fixtures.sql", "cases.json", "run_validation.py")}
    con = None
    try:
        con = connect(run_dir / "validation.sqlite", create=True)
        check(con.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",), "WAL unavailable")
        REPORT["environment"]["source_id"] = con.execute("SELECT sqlite_source_id()").fetchone()[0]
        REPORT["environment"]["compile_options"] = con.execute("PRAGMA compile_options").fetchall()
        record("D01-schema", lambda: con.executescript((BASE / "schema.sql").read_text(encoding="utf-8")) and None)
        record("D02-fixtures", lambda: con.executescript((BASE / "fixtures.sql").read_text(encoding="utf-8")) and None)
        record("D02-integrity", lambda: core_coverage(con))
        cases = json.loads((BASE / "cases.json").read_text(encoding="utf-8"))["cases"]
        # First five required cases are child records safe to reinsert. Parent
        # history has dependencies and is verified by direct UPDATE only.
        insert_ids = {"N1", "N2", "N3", "N4", "N5a", "N5b", "N7a", "N7b"}
        for case in cases:
            if case["id"] not in insert_ids:
                REPORT["results"].append({"id": case["id"], "status": "NOT_RUN",
                                          "reason": "manual isolation of immutable-parent guards required"})
                continue
            styles = ("insert",) if case["table"] == "handoff_records" else ("insert", "update")
            for style in styles:
                record(case["id"] + "-" + style, lambda c=case, s=style: constraint_case(con, c, s))
        record("T01-rollback", lambda: rollback_case(con))
        record("T02-commit", lambda: commit_group(run_dir / "validation.sqlite", con))
        record("U01-partial", lambda: unique_cases(con))
        record("C01-C02", lambda: concurrency_case(run_dir / "validation.sqlite", con))
        record("C03-claim", lambda: claim_case(run_dir / "validation.sqlite", con))
        record("B01-B02", lambda: backup_case(run_dir / "validation.sqlite", con, run_dir, cases))
        REPORT["status"] = "PARTIAL_PASS"
        REPORT["not_automated"] = ["U01 independent session uniqueness", "N6-N8 historical guards",
                                    "physical crash", "Go driver", "OS isolation", "artifact file backup"]
    except Exception as exc:
        REPORT["status"] = "FAIL"
        REPORT["fatal"] = str(exc)
        raise
    finally:
        if con is not None:
            if con.in_transaction:
                con.execute("ROLLBACK")
            con.close()
        (run_dir / "report.json").write_text(json.dumps(REPORT, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    deadline = time.monotonic() + 120
    main()
