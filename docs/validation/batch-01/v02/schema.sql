-- agent-bridge batch-01 V02 SQLite validation schema
-- Baseline: 6efec6d3b68c6eed4c80fda35e2e966d6b33f466
-- PREPARATION ONLY. Do not execute against a product database.
-- This is a standalone validation projection of the frozen data contract.
-- It is not the product migration and does not prove product completeness.
-- Test default: foreign_keys is enabled on this connection explicitly.
-- Product code must still enable and verify PRAGMA foreign_keys=ON per connection.

PRAGMA foreign_keys = ON;
BEGIN IMMEDIATE;

-- Global adapter catalogue. Adapter identity is not project-local.
CREATE TABLE agent_adapters (
  id TEXT NOT NULL PRIMARY KEY,
  kind TEXT NOT NULL,
  build TEXT NOT NULL,
  protocol TEXT NOT NULL,
  manifest_digest TEXT NOT NULL,
  enabled INTEGER NOT NULL CHECK (enabled IN (0,1)),
  created_ms INTEGER NOT NULL,
  UNIQUE (kind, build),
  UNIQUE (id, kind, build)
) STRICT;

-- Project-scoped principals make owner, supervisor, reviewer and handoff actors
-- foreign-key verifiable instead of relying on JSON or application checks.
CREATE TABLE projects (
  id TEXT NOT NULL PRIMARY KEY,
  name TEXT NOT NULL,
  root_identity TEXT NOT NULL,
  root_path TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('DRAFT','ACTIVE','PAUSED','ARCHIVED')),
  policy_rev INTEGER NOT NULL CHECK (policy_rev > 0),
  authority_epoch INTEGER NOT NULL CHECK (authority_epoch > 0),
  supervisor_id TEXT,
  version INTEGER NOT NULL DEFAULT 1 CHECK (version>0),
  created_ms INTEGER NOT NULL,
  updated_ms INTEGER NOT NULL,
  UNIQUE (root_identity),
  UNIQUE (id, supervisor_id),
  FOREIGN KEY (id,supervisor_id) REFERENCES agents(project_id,id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  CHECK (status<>'ACTIVE' OR supervisor_id IS NOT NULL)
) STRICT;

CREATE TABLE project_principals (
  project_id TEXT NOT NULL,
  principal TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('OWNER','SUPERVISOR','EXECUTOR','REVIEWER','DELEGATE')),
  enabled INTEGER NOT NULL CHECK (enabled IN (0,1)),
  created_ms INTEGER NOT NULL,
  PRIMARY KEY (project_id, principal),
  FOREIGN KEY (project_id) REFERENCES projects(id) ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE agents (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  adapter_id TEXT NOT NULL,
  principal TEXT NOT NULL,
  account_ref TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('SUPERVISOR','EXECUTOR','REVIEWER','DELEGATE')),
  health TEXT NOT NULL CHECK (health IN ('UNKNOWN','HEALTHY','UNHEALTHY','DISABLED')),
  caps_digest TEXT NOT NULL,
  checked_ms INTEGER NOT NULL,
  enabled INTEGER NOT NULL CHECK (enabled IN (0,1)),
  created_ms INTEGER NOT NULL,
  UNIQUE (project_id, id),
  UNIQUE (project_id, id, adapter_id),
  UNIQUE (project_id, id, principal),
  UNIQUE (project_id, principal, role),
  FOREIGN KEY (adapter_id) REFERENCES agent_adapters(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, principal) REFERENCES project_principals(project_id, principal)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id) REFERENCES projects(id) ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE decision_records (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  topic TEXT NOT NULL,
  rev INTEGER NOT NULL CHECK (rev > 0),
  content_hash TEXT NOT NULL,
  body TEXT NOT NULL,
  supersedes_id TEXT,
  owner_ref TEXT NOT NULL,
  approved_ms INTEGER NOT NULL,
  UNIQUE (project_id, id),
  UNIQUE (project_id, topic, rev),
  FOREIGN KEY (project_id) REFERENCES projects(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, owner_ref) REFERENCES project_principals(project_id, principal)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, supersedes_id) REFERENCES decision_records(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  CHECK (supersedes_id IS NULL OR supersedes_id <> id)
) STRICT;

CREATE TABLE tasks (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  business_key TEXT NOT NULL,
  spec_json TEXT NOT NULL,
  spec_hash TEXT NOT NULL,
  plan_id TEXT NOT NULL,
  criteria_json TEXT NOT NULL,
  state TEXT NOT NULL CHECK (state IN ('DRAFT','WAITING_APPROVAL','QUEUED','DISPATCHING',
    'ACKED','RUNNING','CANCELLING','UNKNOWN_DELIVERY','VERIFYING','DELIVERED','REVIEWING',
    'PENDING_ACCEPTANCE','REWORK','FAILED','ACCEPTED','CANCELLED')),
  priority INTEGER NOT NULL,
  deadline_ms INTEGER NOT NULL,
  pin_agent_id TEXT,
  next_no INTEGER NOT NULL CHECK (next_no > 0),
  event_seq INTEGER NOT NULL CHECK (event_seq >= 0),
  queued_offset INTEGER,
  wait_reason TEXT,
  parent_id TEXT,
  version INTEGER NOT NULL CHECK (version > 0),
  created_ms INTEGER NOT NULL,
  updated_ms INTEGER NOT NULL,
  UNIQUE (project_id, id),
  UNIQUE (project_id, business_key),
  FOREIGN KEY (project_id) REFERENCES projects(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, plan_id) REFERENCES decision_records(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, pin_agent_id) REFERENCES agents(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, parent_id) REFERENCES tasks(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE agent_sessions (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  agent_id TEXT NOT NULL,
  adapter_id TEXT NOT NULL,
  external_ref TEXT,
  state TEXT NOT NULL CHECK (state IN ('OPEN','CLOSED','UNKNOWN')),
  cursor TEXT,
  opened_ms INTEGER NOT NULL,
  closed_ms INTEGER,
  UNIQUE (project_id, id),
  UNIQUE (agent_id, external_ref),
  UNIQUE (project_id, task_id, agent_id, adapter_id, id),
  FOREIGN KEY (project_id, task_id) REFERENCES tasks(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, agent_id, adapter_id) REFERENCES agents(project_id, id, adapter_id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (adapter_id) REFERENCES agent_adapters(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
  CHECK ((state='CLOSED' AND closed_ms IS NOT NULL) OR (state<>'CLOSED' AND closed_ms IS NULL))
) STRICT;

CREATE TABLE task_attempts (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  no INTEGER NOT NULL CHECK (no > 0),
  agent_id TEXT NOT NULL,
  adapter_id TEXT NOT NULL,
  session_id TEXT,
  dispatch_key TEXT NOT NULL,
  input_hash TEXT NOT NULL,
  caps_digest TEXT NOT NULL,
  epoch INTEGER NOT NULL CHECK (epoch > 0),
  phase TEXT NOT NULL CHECK (phase IN ('PREPARED','INTENT','ACKED','RUNNING','CANCELLING',
    'UNKNOWN','VERIFYING','CLOSED')),
  last_confirmed_phase TEXT,
  lease_owner TEXT,
  lease_until_ms INTEGER,
  remote_ref TEXT,
  outcome TEXT CHECK (outcome IS NULL OR outcome IN ('DELIVERED','FAILED','CANCELLED','UNSENT')),
  manifest_hash TEXT,
  cancel_requested_ms INTEGER,
  reconciliation_ref TEXT,
  closed_ms INTEGER,
  created_ms INTEGER NOT NULL,
  updated_ms INTEGER NOT NULL,
  UNIQUE (project_id, task_id, id),
  UNIQUE (project_id, task_id, id, agent_id),
  UNIQUE (project_id, task_id, no),
  UNIQUE (dispatch_key),
  FOREIGN KEY (project_id, task_id) REFERENCES tasks(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, agent_id, adapter_id) REFERENCES agents(project_id, id, adapter_id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, agent_id, adapter_id, session_id)
    REFERENCES agent_sessions(project_id, task_id, agent_id, adapter_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  CHECK (session_id IS NOT NULL OR phase IN ('PREPARED','CLOSED'))
) STRICT;

CREATE UNIQUE INDEX one_open_attempt
  ON task_attempts(project_id, task_id) WHERE closed_ms IS NULL;
CREATE UNIQUE INDEX one_session_use
  ON task_attempts(project_id, session_id)
  WHERE closed_ms IS NULL AND session_id IS NOT NULL;

CREATE TABLE task_attempt_links (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  attempt_id TEXT NOT NULL,
  PRIMARY KEY (project_id, task_id),
  FOREIGN KEY (project_id, task_id) REFERENCES tasks(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, attempt_id) REFERENCES task_attempts(project_id, task_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE task_events (
  offset INTEGER PRIMARY KEY AUTOINCREMENT,
  id TEXT NOT NULL UNIQUE,
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  attempt_id TEXT,
  seq INTEGER NOT NULL CHECK (seq > 0),
  source_key TEXT NOT NULL,
  actor TEXT NOT NULL,
  -- The frozen contract does not yet define the complete type enumeration.
  -- Keep type open until the owner-approved list is added to the frozen contract.
  type TEXT NOT NULL,
  before_state TEXT NOT NULL CHECK (before_state IN ('DRAFT','WAITING_APPROVAL','QUEUED','DISPATCHING',
    'ACKED','RUNNING','CANCELLING','UNKNOWN_DELIVERY','VERIFYING','DELIVERED','REVIEWING',
    'PENDING_ACCEPTANCE','REWORK','FAILED','ACCEPTED','CANCELLED')),
  after_state TEXT NOT NULL CHECK (after_state IN ('DRAFT','WAITING_APPROVAL','QUEUED','DISPATCHING',
    'ACKED','RUNNING','CANCELLING','UNKNOWN_DELIVERY','VERIFYING','DELIVERED','REVIEWING',
    'PENDING_ACCEPTANCE','REWORK','FAILED','ACCEPTED','CANCELLED')),
  task_version INTEGER NOT NULL CHECK (task_version > 0),
  trace_id TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  UNIQUE (project_id, task_id, seq),
  UNIQUE (project_id, task_id, source_key),
  UNIQUE (project_id, id),
  UNIQUE (project_id, task_id, attempt_id, id),
  FOREIGN KEY (project_id, task_id) REFERENCES tasks(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, attempt_id) REFERENCES task_attempts(project_id, task_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

-- Frozen contract requires parent keys explicitly matching every composite FK.
-- These indexes are redundant with globally unique IDs but deliberately make
-- the project-bound references independently verifiable in SQLite.
CREATE UNIQUE INDEX task_events_project_id ON task_events(project_id,id);

CREATE TABLE approvals (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  attempt_id TEXT,
  binding_level TEXT NOT NULL CHECK (binding_level IN ('TASK','ATTEMPT')),
  target_agent_id TEXT,
  scope_hash TEXT NOT NULL,
  operation TEXT NOT NULL,
  policy_rev INTEGER NOT NULL,
  nonce TEXT NOT NULL UNIQUE,
  expires_ms INTEGER NOT NULL,
  decision TEXT NOT NULL CHECK (decision IN ('PENDING','APPROVED','REJECTED','REVOKED')),
  owner_ref TEXT,
  decided_ms INTEGER,
  consumed_ms INTEGER,
  revoked_ms INTEGER,
  UNIQUE (project_id, id),
  FOREIGN KEY (project_id, task_id) REFERENCES tasks(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, attempt_id) REFERENCES task_attempts(project_id, task_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, owner_ref) REFERENCES project_principals(project_id, principal)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id,target_agent_id) REFERENCES agents(project_id,id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id,task_id,attempt_id,target_agent_id)
    REFERENCES task_attempts(project_id,task_id,id,agent_id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  CHECK ((binding_level='TASK' AND attempt_id IS NULL) OR
         (binding_level='ATTEMPT' AND attempt_id IS NOT NULL)),
  CHECK ((decision='PENDING' AND decided_ms IS NULL) OR
         (decision<>'PENDING' AND decided_ms IS NOT NULL))
) STRICT;

CREATE TABLE artifacts (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  attempt_id TEXT NOT NULL,
  kind TEXT NOT NULL,
  object_key TEXT NOT NULL UNIQUE,
  digest TEXT NOT NULL,
  bytes INTEGER NOT NULL CHECK (bytes >= 0),
  media_type TEXT NOT NULL,
  classification TEXT NOT NULL,
  source_key TEXT NOT NULL,
  created_ms INTEGER NOT NULL,
  UNIQUE (project_id, task_id, attempt_id, id),
  UNIQUE (project_id, task_id, attempt_id, source_key),
  FOREIGN KEY (project_id, task_id, attempt_id) REFERENCES task_attempts(project_id, task_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE review_contexts (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  attempt_id TEXT NOT NULL,
  reviewer_id TEXT NOT NULL,
  principal TEXT NOT NULL,
  host_thread_ref TEXT NOT NULL,
  context_hash TEXT NOT NULL,
  epoch INTEGER NOT NULL CHECK (epoch > 0),
  expires_ms INTEGER NOT NULL,
  state TEXT NOT NULL CHECK (state IN ('OPEN','CLOSED','EXPIRED')),
  created_ms INTEGER NOT NULL,
  UNIQUE (project_id, task_id, attempt_id, id),
  UNIQUE (project_id, task_id, attempt_id, reviewer_id, id),
  FOREIGN KEY (project_id, task_id, attempt_id) REFERENCES task_attempts(project_id, task_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, reviewer_id, principal) REFERENCES agents(project_id, id, principal)
    ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE reviews (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  attempt_id TEXT NOT NULL,
  reviewer_id TEXT NOT NULL,
  principal TEXT NOT NULL,
  context_ref TEXT NOT NULL,
  kind TEXT NOT NULL CHECK (kind IN ('INDEPENDENT','ACCEPTANCE')),
  manifest_hash TEXT NOT NULL,
  findings_json TEXT NOT NULL,
  verdict TEXT NOT NULL CHECK (verdict IN ('PASS','FAIL','UNKNOWN')),
  source_key TEXT NOT NULL,
  decision_event TEXT,
  consolidated INTEGER NOT NULL CHECK (consolidated IN (0,1)),
  created_ms INTEGER NOT NULL,
  UNIQUE (project_id, task_id, attempt_id, id),
  UNIQUE (project_id, task_id, attempt_id, source_key),
  FOREIGN KEY (project_id, task_id, attempt_id) REFERENCES task_attempts(project_id, task_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, reviewer_id, principal) REFERENCES agents(project_id, id, principal)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, attempt_id, reviewer_id, context_ref)
    REFERENCES review_contexts(project_id, task_id, attempt_id, reviewer_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, attempt_id, decision_event)
    REFERENCES task_events(project_id, task_id, attempt_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  CHECK (kind='INDEPENDENT' OR consolidated=1)
) STRICT;

CREATE UNIQUE INDEX one_acceptance_review
  ON reviews(project_id, task_id, attempt_id)
  WHERE kind='ACCEPTANCE' AND verdict='PASS';

CREATE TABLE review_artifacts (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  attempt_id TEXT NOT NULL,
  review_id TEXT NOT NULL,
  criterion_id TEXT NOT NULL,
  artifact_id TEXT NOT NULL,
  PRIMARY KEY (project_id, task_id, attempt_id, review_id, criterion_id, artifact_id),
  FOREIGN KEY (project_id, task_id, attempt_id, review_id)
    REFERENCES reviews(project_id, task_id, attempt_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, attempt_id, artifact_id)
    REFERENCES artifacts(project_id, task_id, attempt_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE review_references (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  attempt_id TEXT NOT NULL,
  review_id TEXT NOT NULL,
  source_review_id TEXT NOT NULL,
  PRIMARY KEY (project_id, task_id, attempt_id, review_id, source_review_id),
  FOREIGN KEY (project_id, task_id, attempt_id, review_id)
    REFERENCES reviews(project_id, task_id, attempt_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, attempt_id, source_review_id)
    REFERENCES reviews(project_id, task_id, attempt_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  CHECK (review_id <> source_review_id)
) STRICT;

CREATE TABLE project_memories (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  topic TEXT NOT NULL,
  rev INTEGER NOT NULL CHECK (rev > 0),
  body TEXT NOT NULL,
  source_event TEXT,
  decision_id TEXT,
  status TEXT NOT NULL CHECK (status IN ('CANDIDATE','ACTIVE','RETIRED')),
  valid_until_ms INTEGER,
  UNIQUE (project_id, id),
  UNIQUE (project_id, topic, rev),
  FOREIGN KEY (project_id, source_event) REFERENCES task_events(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, decision_id) REFERENCES decision_records(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  CHECK (status<>'ACTIVE' OR decision_id IS NOT NULL)
) STRICT;

CREATE UNIQUE INDEX one_active_memory
  ON project_memories(project_id, topic) WHERE status='ACTIVE';

CREATE TABLE handoff_records (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  task_id TEXT,
  from_agent TEXT NOT NULL,
  to_agent TEXT NOT NULL,
  from_attempt TEXT,
  to_attempt TEXT,
  plan_id TEXT NOT NULL,
  kind TEXT NOT NULL CHECK (kind IN ('DELEGATE','RETURN','TAKEOVER')),
  epoch INTEGER NOT NULL CHECK (epoch > 0),
  reason TEXT NOT NULL,
  checkpoint_json TEXT NOT NULL,
  expires_ms INTEGER,
  created_ms INTEGER NOT NULL,
  UNIQUE (project_id, id),
  FOREIGN KEY (project_id, from_agent) REFERENCES agents(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, to_agent) REFERENCES agents(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, plan_id) REFERENCES decision_records(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id) REFERENCES tasks(project_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, from_attempt, from_agent)
    REFERENCES task_attempts(project_id, task_id, id, agent_id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, to_attempt, to_agent)
    REFERENCES task_attempts(project_id, task_id, id, agent_id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  CHECK ((from_attempt IS NULL AND to_attempt IS NULL) OR task_id IS NOT NULL),
  CHECK (kind<>'TAKEOVER' OR (task_id IS NOT NULL AND from_attempt IS NOT NULL))
) STRICT;

CREATE TABLE cancel_cases (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  attempt_id TEXT NOT NULL,
  cancel_event TEXT NOT NULL,
  result_event TEXT NOT NULL,
  mode TEXT NOT NULL CHECK (mode IN ('ACTIVE','LATE_CANCELLED','LATE_OTHER')),
  status TEXT NOT NULL CHECK (status IN ('OPEN','RESOLVED')),
  evidence_hash TEXT NOT NULL,
  version INTEGER NOT NULL CHECK (version > 0),
  created_ms INTEGER NOT NULL,
  updated_ms INTEGER NOT NULL,
  verdict TEXT,
  owner_ref TEXT,
  reason TEXT,
  decided_ms INTEGER,
  decision_event TEXT,
  UNIQUE (project_id, task_id, attempt_id, id),
  UNIQUE (project_id, task_id, attempt_id, result_event),
  FOREIGN KEY (project_id, task_id, attempt_id) REFERENCES task_attempts(project_id, task_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, owner_ref) REFERENCES project_principals(project_id, principal)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, attempt_id, cancel_event)
    REFERENCES task_events(project_id, task_id, attempt_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, attempt_id, result_event)
    REFERENCES task_events(project_id, task_id, attempt_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, task_id, attempt_id, decision_event)
    REFERENCES task_events(project_id, task_id, attempt_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  CHECK (cancel_event <> result_event),
  CHECK ((status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL
          AND decided_ms IS NULL AND decision_event IS NULL)
      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL
          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL
          AND decision_event IS NOT NULL AND (
            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))
            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')
            OR (mode='LATE_OTHER' AND verdict='ACK_LATE'))))
) STRICT;

CREATE UNIQUE INDEX one_open_cancel
  ON cancel_cases(project_id, task_id, attempt_id) WHERE status='OPEN';

-- Protect the original binding even during OPEN -> RESOLVED. Evidence and
-- decision fields still use the existing CHECKs and application authorization.
CREATE TRIGGER open_cancel_identity_immutable
BEFORE UPDATE OF id,project_id,task_id,attempt_id,cancel_event,result_event,mode ON cancel_cases
WHEN OLD.status='OPEN'
 AND (NEW.id IS NOT OLD.id OR NEW.project_id IS NOT OLD.project_id
      OR NEW.task_id IS NOT OLD.task_id OR NEW.attempt_id IS NOT OLD.attempt_id
      OR NEW.cancel_event IS NOT OLD.cancel_event OR NEW.result_event IS NOT OLD.result_event
      OR NEW.mode IS NOT OLD.mode)
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case identity is immutable'); END;

CREATE TRIGGER open_cancel_no_delete BEFORE DELETE ON cancel_cases
WHEN OLD.status='OPEN'
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case cannot be deleted'); END;

-- REPLACE may implicitly delete a row without firing a delete trigger.
CREATE TRIGGER cancel_cases_no_replacement BEFORE INSERT ON cancel_cases
WHEN EXISTS (SELECT 1 FROM cancel_cases c WHERE c.id=NEW.id OR
  (c.project_id=NEW.project_id AND c.task_id=NEW.task_id AND c.attempt_id=NEW.attempt_id
   AND (c.result_event=NEW.result_event OR (c.status='OPEN' AND NEW.status='OPEN'))))
BEGIN SELECT RAISE(ABORT, 'cancel case replacement forbidden'); END;

CREATE TABLE case_artifacts (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  attempt_id TEXT NOT NULL,
  case_id TEXT NOT NULL,
  artifact_id TEXT NOT NULL,
  PRIMARY KEY(project_id,task_id,attempt_id,case_id,artifact_id),
  FOREIGN KEY(project_id,task_id,attempt_id,case_id)
    REFERENCES cancel_cases(project_id,task_id,attempt_id,id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY(project_id,task_id,attempt_id,artifact_id)
    REFERENCES artifacts(project_id,task_id,attempt_id,id)
    ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE project_inputs (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  object_key TEXT NOT NULL UNIQUE,
  digest TEXT NOT NULL,
  bytes INTEGER NOT NULL CHECK (bytes >= 0),
  media_type TEXT NOT NULL,
  owner_ref TEXT NOT NULL,
  created_ms INTEGER NOT NULL,
  UNIQUE (project_id, id),
  FOREIGN KEY (project_id) REFERENCES projects(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, owner_ref) REFERENCES project_principals(project_id, principal)
    ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE task_inputs (
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  input_id TEXT NOT NULL,
  PRIMARY KEY(project_id,task_id,input_id),
  FOREIGN KEY(project_id,task_id) REFERENCES tasks(project_id,id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY(project_id,input_id) REFERENCES project_inputs(project_id,id)
    ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE budgets (
  id TEXT NOT NULL PRIMARY KEY,
  account_ref TEXT NOT NULL,
  window_id TEXT NOT NULL,
  unit TEXT NOT NULL,
  cap INTEGER NOT NULL CHECK (cap >= 0),
  reserved INTEGER NOT NULL CHECK (reserved >= 0),
  used INTEGER NOT NULL CHECK (used >= 0),
  unknown INTEGER NOT NULL CHECK (unknown >= 0),
  version INTEGER NOT NULL CHECK (version > 0),
  UNIQUE (account_ref, window_id, unit)
) STRICT;

CREATE TABLE project_budgets (
  project_id TEXT NOT NULL,
  budget_id TEXT NOT NULL,
  PRIMARY KEY (project_id, budget_id),
  FOREIGN KEY (project_id) REFERENCES projects(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (budget_id) REFERENCES budgets(id) ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE reservations (
  attempt_id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  task_id TEXT NOT NULL,
  budget_id TEXT NOT NULL,
  bound INTEGER NOT NULL CHECK (bound >= 0),
  settled INTEGER NOT NULL CHECK (settled >= 0),
  state TEXT NOT NULL CHECK (state IN ('RESERVED','SETTLED','UNKNOWN','RELEASED')),
  created_ms INTEGER NOT NULL,
  FOREIGN KEY (project_id, task_id, attempt_id) REFERENCES task_attempts(project_id, task_id, id)
    ON UPDATE RESTRICT ON DELETE RESTRICT,
  FOREIGN KEY (project_id, budget_id) REFERENCES project_budgets(project_id, budget_id)
    ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE command_receipts (
  project_id TEXT NOT NULL,
  principal TEXT NOT NULL,
  operation TEXT NOT NULL,
  idem_key TEXT NOT NULL,
  request_hash TEXT NOT NULL,
  resource_id TEXT NOT NULL,
  response_json TEXT NOT NULL,
  created_ms INTEGER NOT NULL,
  PRIMARY KEY (project_id, principal, operation, idem_key),
  FOREIGN KEY (project_id, principal) REFERENCES project_principals(project_id, principal)
    ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

CREATE TABLE audit_log (
  id TEXT NOT NULL PRIMARY KEY,
  project_id TEXT NOT NULL,
  principal TEXT NOT NULL,
  action TEXT NOT NULL,
  decision TEXT NOT NULL,
  reason TEXT NOT NULL,
  trace_id TEXT NOT NULL,
  created_ms INTEGER NOT NULL,
  FOREIGN KEY (project_id, principal) REFERENCES project_principals(project_id, principal)
    ON UPDATE RESTRICT ON DELETE RESTRICT
) STRICT;

-- Project-local event/history rows are append-only in this validation schema.
CREATE TRIGGER task_events_no_update BEFORE UPDATE ON task_events
BEGIN SELECT RAISE(ABORT, 'task_events are immutable'); END;
CREATE TRIGGER task_events_no_delete BEFORE DELETE ON task_events
BEGIN SELECT RAISE(ABORT, 'task_events are immutable'); END;
CREATE TRIGGER reviews_no_update BEFORE UPDATE ON reviews
BEGIN SELECT RAISE(ABORT, 'reviews are immutable'); END;
CREATE TRIGGER reviews_no_delete BEFORE DELETE ON reviews
BEGIN SELECT RAISE(ABORT, 'reviews are immutable'); END;
CREATE TRIGGER artifacts_no_update BEFORE UPDATE ON artifacts
BEGIN SELECT RAISE(ABORT, 'artifacts are immutable'); END;
CREATE TRIGGER artifacts_no_delete BEFORE DELETE ON artifacts
BEGIN SELECT RAISE(ABORT, 'artifacts are immutable'); END;
CREATE TRIGGER decisions_no_update BEFORE UPDATE ON decision_records
BEGIN SELECT RAISE(ABORT, 'decision_records are immutable'); END;
CREATE TRIGGER decisions_no_delete BEFORE DELETE ON decision_records
BEGIN SELECT RAISE(ABORT, 'decision_records are immutable'); END;
CREATE TRIGGER handoffs_no_update BEFORE UPDATE ON handoff_records
BEGIN SELECT RAISE(ABORT, 'handoff_records are immutable'); END;
CREATE TRIGGER handoffs_no_delete BEFORE DELETE ON handoff_records
BEGIN SELECT RAISE(ABORT, 'handoff_records are immutable'); END;
CREATE TRIGGER closed_attempts_no_update BEFORE UPDATE ON task_attempts
WHEN OLD.closed_ms IS NOT NULL
BEGIN SELECT RAISE(ABORT, 'closed attempts are immutable'); END;
CREATE TRIGGER closed_attempts_no_delete BEFORE DELETE ON task_attempts
WHEN OLD.closed_ms IS NOT NULL
BEGIN SELECT RAISE(ABORT, 'closed attempts are immutable'); END;
CREATE TRIGGER resolved_cancel_cases_no_update BEFORE UPDATE ON cancel_cases
WHEN OLD.status='RESOLVED'
BEGIN SELECT RAISE(ABORT, 'resolved cancel cases are immutable'); END;
CREATE TRIGGER resolved_cancel_cases_no_delete BEFORE DELETE ON cancel_cases
WHEN OLD.status='RESOLVED'
BEGIN SELECT RAISE(ABORT, 'resolved cancel cases are immutable'); END;

-- While an OPEN case exists, only VERIFYING <-> UNKNOWN_DELIVERY reconciliation
-- may change the task state. All other defined state transitions are blocked.
CREATE TRIGGER open_cancel_blocks_task_update
BEFORE UPDATE OF state ON tasks
WHEN EXISTS (SELECT 1 FROM cancel_cases c
             WHERE c.project_id=OLD.project_id AND c.task_id=OLD.id AND c.status='OPEN')
 AND OLD.state<>NEW.state
 AND NOT (OLD.state IN ('VERIFYING','UNKNOWN_DELIVERY')
          AND NEW.state IN ('VERIFYING','UNKNOWN_DELIVERY'))
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case blocks task transition'); END;

CREATE TRIGGER open_cancel_blocks_attempt_insert
BEFORE INSERT ON task_attempts
WHEN EXISTS (SELECT 1 FROM cancel_cases c
             WHERE c.project_id=NEW.project_id AND c.task_id=NEW.task_id AND c.status='OPEN')
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case blocks new attempt'); END;

-- Frozen P1-03: no dispatch or completion while unresolved. No-op metadata
-- writes and the corresponding two reconciliation phases remain possible.
CREATE TRIGGER open_cancel_blocks_attempt_progress
BEFORE UPDATE OF phase,closed_ms,outcome ON task_attempts
WHEN EXISTS (SELECT 1 FROM cancel_cases c
             WHERE c.project_id=OLD.project_id AND c.task_id=OLD.task_id AND c.status='OPEN')
 AND (NEW.closed_ms IS NOT OLD.closed_ms OR NEW.outcome IS NOT OLD.outcome
      OR (OLD.phase<>NEW.phase AND NOT (OLD.phase IN ('VERIFYING','UNKNOWN')
          AND NEW.phase IN ('VERIFYING','UNKNOWN'))))
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case blocks attempt progress'); END;

CREATE TRIGGER open_cancel_blocks_transition_event
BEFORE INSERT ON task_events
WHEN NEW.before_state<>NEW.after_state
 AND EXISTS (SELECT 1 FROM cancel_cases c
             WHERE c.project_id=NEW.project_id AND c.task_id=NEW.task_id AND c.status='OPEN')
 AND NOT (NEW.before_state IN ('VERIFYING','UNKNOWN_DELIVERY')
          AND NEW.after_state IN ('VERIFYING','UNKNOWN_DELIVERY'))
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case blocks transition event'); END;

-- Freeze contract says no ordinary review during an OPEN case. Evidence events,
-- artifacts and case_artifacts may still be appended for later adjudication.
CREATE TRIGGER open_cancel_blocks_review_context_insert
BEFORE INSERT ON review_contexts
WHEN EXISTS (SELECT 1 FROM cancel_cases c
             WHERE c.project_id=NEW.project_id AND c.task_id=NEW.task_id AND c.status='OPEN')
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case blocks review context'); END;

CREATE TRIGGER open_cancel_blocks_review_insert
BEFORE INSERT ON reviews
WHEN EXISTS (SELECT 1 FROM cancel_cases c
             WHERE c.project_id=NEW.project_id AND c.task_id=NEW.task_id AND c.status='OPEN')
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case blocks review'); END;

CREATE TRIGGER open_cancel_blocks_review_artifact_insert
BEFORE INSERT ON review_artifacts
WHEN EXISTS (SELECT 1 FROM cancel_cases c
             WHERE c.project_id=NEW.project_id AND c.task_id=NEW.task_id AND c.status='OPEN')
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case blocks review artifact link'); END;

CREATE TRIGGER open_cancel_blocks_review_reference_insert
BEFORE INSERT ON review_references
WHEN EXISTS (SELECT 1 FROM cancel_cases c
             WHERE c.project_id=NEW.project_id AND c.task_id=NEW.task_id AND c.status='OPEN')
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case blocks review reference'); END;

CREATE TRIGGER open_cancel_blocks_review_artifact_update
BEFORE UPDATE ON review_artifacts
WHEN EXISTS (SELECT 1 FROM cancel_cases c
             WHERE c.status='OPEN' AND ((c.project_id=OLD.project_id AND c.task_id=OLD.task_id)
                                    OR (c.project_id=NEW.project_id AND c.task_id=NEW.task_id)))
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case blocks review artifact update'); END;

CREATE TRIGGER open_cancel_blocks_review_artifact_delete
BEFORE DELETE ON review_artifacts
WHEN EXISTS (SELECT 1 FROM cancel_cases c
             WHERE c.project_id=OLD.project_id AND c.task_id=OLD.task_id AND c.status='OPEN')
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case blocks review artifact delete'); END;

CREATE TRIGGER open_cancel_blocks_review_reference_update
BEFORE UPDATE ON review_references
WHEN EXISTS (SELECT 1 FROM cancel_cases c
             WHERE c.status='OPEN' AND ((c.project_id=OLD.project_id AND c.task_id=OLD.task_id)
                                    OR (c.project_id=NEW.project_id AND c.task_id=NEW.task_id)))
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case blocks review reference update'); END;

CREATE TRIGGER open_cancel_blocks_review_reference_delete
BEFORE DELETE ON review_references
WHEN EXISTS (SELECT 1 FROM cancel_cases c
             WHERE c.project_id=OLD.project_id AND c.task_id=OLD.task_id AND c.status='OPEN')
BEGIN SELECT RAISE(ABORT, 'OPEN cancel case blocks review reference delete'); END;

-- The following semantics are intentionally left to separate tests:
-- * owner authorization and review-context freshness
-- * event time ordering and cancel-case verdict transition legality
-- * exact SQLite error classification under every compound constraint
-- * checkpoint, WAL, online backup and crash recovery behavior
COMMIT;
