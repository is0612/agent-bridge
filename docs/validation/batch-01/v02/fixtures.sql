-- agent-bridge batch-01 V02 fixtures
-- PREPARATION ONLY. This file assumes schema.sql has been loaded into a fresh
-- validation database. It contains no real paths, credentials, or live IDs.
-- IDs are stable test labels and are not product defaults.

BEGIN IMMEDIATE;

INSERT INTO agent_adapters
  (id,kind,build,protocol,manifest_digest,enabled,created_ms)
VALUES
  ('AD_DSH','deepseek-acp','fixture-dsh-1','ACP/1','sha256:fixture-dsh',1,1700000000000),
  ('AD_MOCK','mock-executor','fixture-mock-1','fixture/1','sha256:fixture-mock',1,1700000000001);

INSERT INTO projects
  (id,name,root_identity,root_path,status,policy_rev,authority_epoch,supervisor_id,created_ms,updated_ms)
VALUES
  ('P_A','Validation Project A','fixture-root-A','C:/agent-bridge-validation/A','DRAFT',1,1,NULL,1700000000100,1700000000100),
  ('P_B','Validation Project B','fixture-root-B','C:/agent-bridge-validation/B','DRAFT',1,1,NULL,1700000000101,1700000000101);

INSERT INTO project_principals (project_id,principal,role,enabled,created_ms) VALUES
  ('P_A','principal-owner-A','OWNER',1,1700000000110),
  ('P_A','principal-supervisor-A','SUPERVISOR',1,1700000000111),
  ('P_A','principal-executor-A','EXECUTOR',1,1700000000112),
  ('P_A','principal-reviewer-A','REVIEWER',1,1700000000113),
  ('P_B','principal-owner-B','OWNER',1,1700000000120),
  ('P_B','principal-supervisor-B','SUPERVISOR',1,1700000000121),
  ('P_B','principal-executor-B','EXECUTOR',1,1700000000122),
  ('P_B','principal-reviewer-B','REVIEWER',1,1700000000123);

INSERT INTO agents
  (id,project_id,adapter_id,principal,account_ref,role,health,caps_digest,checked_ms,enabled,created_ms)
VALUES
  ('GPT_A','P_A','AD_MOCK','principal-supervisor-A','fixture-account-A-supervisor','SUPERVISOR','HEALTHY','caps-supervisor-A',1700000000200,1,1700000000200),
  ('EX_A','P_A','AD_DSH','principal-executor-A','fixture-account-A-executor','EXECUTOR','HEALTHY','caps-executor-A',1700000000201,1,1700000000201),
  ('GPT_B','P_B','AD_MOCK','principal-supervisor-B','fixture-account-B-supervisor','SUPERVISOR','HEALTHY','caps-supervisor-B',1700000000202,1,1700000000202),
  ('EX_B','P_B','AD_DSH','principal-executor-B','fixture-account-B-executor','EXECUTOR','HEALTHY','caps-executor-B',1700000000203,1,1700000000203);

UPDATE projects SET supervisor_id='GPT_A', status='ACTIVE', updated_ms=1700000000210 WHERE id='P_A';
UPDATE projects SET supervisor_id='GPT_B', status='ACTIVE', updated_ms=1700000000211 WHERE id='P_B';

INSERT INTO decision_records
  (id,project_id,topic,rev,content_hash,body,supersedes_id,owner_ref,approved_ms)
VALUES
  ('D_A','P_A','validation-plan',1,'hash-D-A','Fixture plan A',NULL,'principal-owner-A',1700000000300),
  ('D_B','P_B','validation-plan',1,'hash-D-B','Fixture plan B',NULL,'principal-owner-B',1700000000301);

INSERT INTO tasks
  (id,project_id,business_key,spec_json,spec_hash,plan_id,criteria_json,state,priority,deadline_ms,pin_agent_id,next_no,event_seq,queued_offset,wait_reason,parent_id,version,created_ms,updated_ms)
VALUES
  ('T_A','P_A','fixture/task-A','{"goal":"fixture A"}','hash-T-A','D_A','[{"id":"c1","text":"fixture result"}]','DISPATCHING',1,1700000090000,'EX_A',2,1,NULL,NULL,NULL,2,1700000000400,1700000000402),
  ('T_B','P_B','fixture/task-B','{"goal":"fixture B"}','hash-T-B','D_B','[{"id":"c1","text":"fixture result"}]','DISPATCHING',1,1700000090001,'EX_B',2,1,NULL,NULL,NULL,2,1700000000401,1700000000403),
  ('T_A2','P_A','fixture/task-A2','{"goal":"fixture A2"}','hash-T-A2','D_A','[{"id":"c1","text":"fixture result"}]','DRAFT',1,1700000090002,'EX_A',1,0,NULL,NULL,NULL,1,1700000000404,1700000000404);

INSERT INTO agent_sessions
  (id,project_id,task_id,agent_id,adapter_id,external_ref,state,cursor,opened_ms,closed_ms)
VALUES
  ('S_A','P_A','T_A','EX_A','AD_DSH','fixture-ext-session-A','OPEN','cursor-A',1700000000500,NULL),
  ('S_B','P_B','T_B','EX_B','AD_DSH','fixture-ext-session-B','OPEN','cursor-B',1700000000501,NULL),
  ('S_A2','P_A','T_A2','EX_A','AD_DSH','fixture-ext-session-A2','OPEN',NULL,1700000000502,NULL);

INSERT INTO task_attempts
  (id,project_id,task_id,no,agent_id,adapter_id,session_id,dispatch_key,input_hash,caps_digest,epoch,phase,last_confirmed_phase,lease_owner,lease_until_ms,remote_ref,outcome,manifest_hash,cancel_requested_ms,reconciliation_ref,closed_ms,created_ms,updated_ms)
VALUES
  ('A_A','P_A','T_A',1,'EX_A','AD_DSH','S_A','dispatch-A','input-A','caps-executor-A',1,'PREPARED',NULL,'worker-A',1700000060000,NULL,NULL,NULL,NULL,NULL,NULL,1700000000600,1700000000602),
  ('A_B','P_B','T_B',1,'EX_B','AD_DSH','S_B','dispatch-B','input-B','caps-executor-B',1,'PREPARED',NULL,'worker-B',1700000060001,NULL,NULL,NULL,NULL,NULL,NULL,1700000000601,1700000000603);

INSERT INTO task_attempt_links (project_id,task_id,attempt_id) VALUES
  ('P_A','T_A','A_A'),('P_B','T_B','A_B');

INSERT INTO task_events
  (id,project_id,task_id,attempt_id,seq,source_key,actor,type,before_state,after_state,task_version,trace_id,payload_json)
VALUES
  ('EV_A','P_A','T_A','A_A',1,'fixture-event-A','EX_A','prepared','QUEUED','DISPATCHING',2,'trace-A','{"fixture":true}'),
  ('EV_B','P_B','T_B','A_B',1,'fixture-event-B','EX_B','prepared','QUEUED','DISPATCHING',2,'trace-B','{"fixture":true}');

INSERT INTO project_inputs
  (id,project_id,object_key,digest,bytes,media_type,owner_ref,created_ms)
VALUES
  ('IN_A','P_A','fixture/input-A','digest-IN-A',10,'text/plain','principal-owner-A',1700000000700),
  ('IN_B','P_B','fixture/input-B','digest-IN-B',10,'text/plain','principal-owner-B',1700000000701);

INSERT INTO artifacts
  (id,project_id,task_id,attempt_id,kind,object_key,digest,bytes,media_type,classification,source_key,created_ms)
VALUES
  ('AR_A','P_A','T_A','A_A','result','fixture/artifact-A','digest-AR-A',12,'text/plain','test','fixture-artifact-A',1700000000800),
  ('AR_B','P_B','T_B','A_B','result','fixture/artifact-B','digest-AR-B',12,'text/plain','test','fixture-artifact-B',1700000000801);

INSERT INTO review_contexts
  (id,project_id,task_id,attempt_id,reviewer_id,principal,host_thread_ref,context_hash,epoch,expires_ms,state,created_ms)
VALUES
  ('RC_A','P_A','T_A','A_A','GPT_A','principal-supervisor-A','fixture-host-thread-A','hash-RC-A',1,1700000100000,'OPEN',1700000000900),
  ('RC_B','P_B','T_B','A_B','GPT_B','principal-supervisor-B','fixture-host-thread-B','hash-RC-B',1,1700000100001,'OPEN',1700000000901);

INSERT INTO reviews
  (id,project_id,task_id,attempt_id,reviewer_id,principal,context_ref,kind,manifest_hash,findings_json,verdict,source_key,decision_event,consolidated,created_ms)
VALUES
  ('R_A','P_A','T_A','A_A','GPT_A','principal-supervisor-A','RC_A','INDEPENDENT','digest-AR-A','[{"criterion":"c1","verdict":"PASS"}]','PASS','fixture-review-A',NULL,0,1700000001000),
  ('R_B','P_B','T_B','A_B','GPT_B','principal-supervisor-B','RC_B','INDEPENDENT','digest-AR-B','[{"criterion":"c1","verdict":"PASS"}]','PASS','fixture-review-B',NULL,0,1700000001001);

INSERT INTO review_artifacts
  (project_id,task_id,attempt_id,review_id,criterion_id,artifact_id)
VALUES
  ('P_A','T_A','A_A','R_A','c1','AR_A'),
  ('P_B','T_B','A_B','R_B','c1','AR_B');

INSERT INTO handoff_records
  (id,project_id,task_id,from_agent,to_agent,from_attempt,to_attempt,plan_id,kind,epoch,reason,checkpoint_json,expires_ms,created_ms)
VALUES
  ('H_A','P_A','T_A','EX_A','EX_A','A_A','A_A','D_A','DELEGATE',1,'relation-only fixture A; not a real handoff','{"checkpoint":"A"}',1700000200000,1700000001100),
  ('H_B','P_B','T_B','EX_B','EX_B','A_B','A_B','D_B','DELEGATE',1,'relation-only fixture B; not a real handoff','{"checkpoint":"B"}',1700000200001,1700000001101);

INSERT INTO project_memories
  (id,project_id,topic,rev,body,source_event,decision_id,status,valid_until_ms)
VALUES
  ('M_A','P_A','fixture-topic',1,'Memory A','EV_A','D_A','ACTIVE',NULL),
  ('M_B','P_B','fixture-topic',1,'Memory B','EV_B','D_B','ACTIVE',NULL);

INSERT INTO approvals
  (id,project_id,task_id,attempt_id,binding_level,scope_hash,operation,policy_rev,nonce,expires_ms,decision,owner_ref,decided_ms,consumed_ms,revoked_ms)
VALUES
  ('AP_A','P_A','T_A','A_A','ATTEMPT','scope-A','readonly-execution',1,'nonce-A',1700000300000,'APPROVED','principal-owner-A',1700000001200,NULL,NULL),
  ('AP_B','P_B','T_B','A_B','ATTEMPT','scope-B','readonly-execution',1,'nonce-B',1700000300001,'APPROVED','principal-owner-B',1700000001201,NULL,NULL);

INSERT INTO budgets
  (id,account_ref,window_id,unit,cap,reserved,used,unknown,version)
VALUES
  ('BUD_A','fixture-account-A-executor','fixture-window','calls',10,1,0,0,1),
  ('BUD_B','fixture-account-B-executor','fixture-window','calls',10,1,0,0,1);

INSERT INTO project_budgets (project_id,budget_id) VALUES ('P_A','BUD_A'),('P_B','BUD_B');
INSERT INTO reservations
  (attempt_id,project_id,task_id,budget_id,bound,settled,state,created_ms)
VALUES
  ('A_A','P_A','T_A','BUD_A',1,0,'RESERVED',1700000001300),
  ('A_B','P_B','T_B','BUD_B',1,0,'RESERVED',1700000001301);

INSERT INTO command_receipts
  (project_id,principal,operation,idem_key,request_hash,resource_id,response_json,created_ms)
VALUES
  ('P_A','principal-supervisor-A','task_submit','idem-A','hash-request-A','T_A','{"state":"RUNNING"}',1700000001400),
  ('P_B','principal-supervisor-B','task_submit','idem-B','hash-request-B','T_B','{"state":"RUNNING"}',1700000001401);

INSERT INTO audit_log
  (id,project_id,principal,action,decision,reason,trace_id,created_ms)
VALUES
  ('AUD_A','P_A','principal-owner-A','fixture-approval','ALLOW','fixture only','trace-A',1700000001500),
  ('AUD_B','P_B','principal-owner-B','fixture-approval','ALLOW','fixture only','trace-B',1700000001501);

COMMIT;

-- Canonical fixture IDs for the V02 runner:
-- Projects P_A/P_B
-- Agents GPT_A, EX_A, GPT_B, EX_B
-- Tasks T_A/T_B
-- Attempts A_A/A_B
-- Sessions S_A/S_B
-- Events EV_A/EV_B
-- Artifacts AR_A/AR_B
-- Review contexts RC_A/RC_B
-- Reviews R_A/R_B (INDEPENDENT, never ACCEPTANCE)
-- Decisions D_A/D_B
-- Approvals AP_A/AP_B
-- Handoffs H_A/H_B
-- Memories M_A/M_B
-- Attempt links (P_A,T_A,A_A) and (P_B,T_B,A_B)
