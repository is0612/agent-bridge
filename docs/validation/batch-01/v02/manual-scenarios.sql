-- NOT RUN. Review each section separately after owner authorization.
-- Open only the newly created validation.sqlite from this batch.
-- This is a multi-connection recipe, not an executescript input.

-- T02: use a fresh run with no prior EV_T02. Execute on writer 1.
BEGIN IMMEDIATE;
UPDATE tasks SET version=version+1 WHERE project_id='P_A' AND id='T_A';
-- Insert a matching task_events row by cloning EV_A with a new id/source_key/seq
-- and the new version, using the schema column list. This statement must be
-- reviewed against schema.sql before execution. Do not omit the event to pass.
ROLLBACK;
-- Expected: task and event both unchanged. Repeat with COMMIT once a complete
-- event INSERT has been reviewed. Close and reopen, then compare both records.

-- C01 writer 1
BEGIN IMMEDIATE;
UPDATE tasks SET priority=priority+1 WHERE id='T_A';
-- Keep this transaction open while writer 2 executes the next section.

-- C01 writer 2, separate physical connection, not writer 1
-- PRAGMA foreign_keys=ON; PRAGMA busy_timeout=2000;
-- BEGIN IMMEDIATE;
-- Expected SQLITE_BUSY while writer 1 owns the write transaction.

-- C01 writer 1 after writer 2 has reported BUSY
ROLLBACK;
-- C01 writer 2 may now BEGIN IMMEDIATE and ROLLBACK successfully.

-- C03 is a transaction-group design. Read the same task version on W1 and W2.
-- Then W1, with :observed_version bound to its saved value:
BEGIN IMMEDIATE;
UPDATE tasks SET state='DISPATCHING',version=version+1,next_no=next_no+1
WHERE project_id='P_A' AND id='T_A2' AND state='QUEUED'
  AND version=:observed_version;
-- Require changes()=1. In the same transaction INSERT a PREPARED attempt,
-- pointer and event with unique keys and fixture-compatible agent/session.
-- This group is deliberately not completed by unchecked placeholder SQL.
ROLLBACK;
-- After a reviewed complete W1 group COMMIT, W2 runs the same conditional UPDATE
-- with the old observed_version. Require changes()=0 and whole-group ROLLBACK.
-- No second attempt, event or pointer may be created. Do not retry by refreshing
-- the version within this case. Record this case NOT_RUN until group SQL exists.
