# V02 SQLite schema mapping

This directory is a test-only projection for the batch-01 SQLite validation. It
is anchored to design baseline `6efec6d3b68c6eed4c80fda35e2e966d6b33f466`.

## Scope

`schema.sql` covers the twelve frozen core entities plus `Review`, and adds the
relationship tables needed to make project ownership database-verifiable.
`ReviewContext`, `ProjectPrincipal`, `CancelCase`, `TaskAttemptLink`,
`ReviewArtifact`, `ReviewReference`, `ProjectBudget`, and the supporting budget,
input, receipt, and audit projections are included for validation only.

The schema intentionally does not claim to be a product migration. It does not
prove authentication, Windows isolation, event ordering, cancellation verdict
semantics, WAL behavior, or backup recovery. Those concerns remain separate
tests. Product migrations may choose different physical names after an
approved change request.

## Fixture IDs

Both projects are synthetic and use no real paths or credentials.

| Project | Supervisor | Executor | Task | Attempt | Session | Artifact | Review context | Review | Decision | Approval | Handoff | Memory | Event |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `P_A` | `GPT_A` | `EX_A` | `T_A` | `A_A` | `S_A` | `AR_A` | `RC_A` | `R_A` | `D_A` | `AP_A` | `H_A` | `M_A` | `EV_A` |
| `P_B` | `GPT_B` | `EX_B` | `T_B` | `A_B` | `S_B` | `AR_B` | `RC_B` | `R_B` | `D_B` | `AP_B` | `H_B` | `M_B` | `EV_B` |

All IDs are stable fixture labels, not product defaults. The fixture reviews are
`INDEPENDENT` and must never be treated as acceptance reviews.

`T_A2` and `S_A2` are an additional same-project task and session for wrong-task
binding tests. `A_A` and `A_B` are open PREPARED attempts. The result artifacts and
independent reviews are relation-only fixtures and do not represent a real
execution lifecycle. `H_A` and `H_B` are same-agent relation fixtures with both
attempt references populated. They are not evidence of a valid operational
handoff. Memory fixtures are ACTIVE and have approved decision references.

No test default grants a product default. The timestamp, synthetic paths, state,
role, review kind, and scope values are only deterministic fixture values.

The projection retains the key dictionary fields but omits exhaustive JSON
validation, optional timestamps on relationship tables, schema migration tooling,
policy/owner authentication, complete task-transition guards, full cancellation
verdict ordering, and automatic budget accounting. `resource_id` in a receipt is
an opaque display value and is not an operative relationship. The mapping makes
no claim that these omitted requirements are implemented.

Historical events, reviews, artifacts, approved decisions, handoffs, closed
attempts, and resolved cancellation cases have immutability guards. UPDATE
negative tests against those tables may be rejected by immutability before an
FK check. Such a result proves only the history guard. Use cloned INSERTs for
the five required cross-project FK cases, and test history UPDATE rejection
separately. Do not disable or remove the history guard to force an FK error.

## Required runner behavior

The future runner should load this schema into a fresh temporary database, enable
`PRAGMA foreign_keys=ON`, load fixtures, and then execute positive and negative
cases. It must not use a formal product database. For cross-project negative
cases, the expected failure is a database foreign-key constraint failure. The
runner should also verify that an open `CancelCase` blocks normal completion,
review, acceptance, and new-attempt insertion.
