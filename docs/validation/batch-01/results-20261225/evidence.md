# V02 · 脱敏实测记录

本页由三份本地原始报告选取字段生成。保留正式运行的全部用例、原始断言详情和毫秒耗时。补测与中断单列，未合并计数。省略路径、对象身份、进程编号及机器配置。原件摘要见 [V02 复核说明](v02.md)。

## 正式运行的 66 项记录

```json
[
  {
    "id": "D01-schema",
    "status": "PASS",
    "detail": null,
    "elapsed_ms": 16
  },
  {
    "id": "D02-fixtures",
    "status": "PASS",
    "detail": null,
    "elapsed_ms": 0
  },
  {
    "id": "source/D02-integrity",
    "status": "PASS",
    "detail": {
      "core_entities_with_fixtures": 13
    },
    "elapsed_ms": 16
  },
  {
    "id": "source/N1-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/N1-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/N2-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 15
  },
  {
    "id": "source/N2-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/N3-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 16
  },
  {
    "id": "source/N3-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/N4-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 15
  },
  {
    "id": "source/N4-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 16
  },
  {
    "id": "source/N5a-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/N5b-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/N6-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 16
  },
  {
    "id": "source/N7a-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 275,
        "actual_code": 275,
        "error_name": "SQLITE_CONSTRAINT_CHECK",
        "message": "CHECK constraint failed: (from_attempt IS NULL AND to_attempt IS NULL) OR task_id IS NOT NULL"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/N7b-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 275,
        "actual_code": 275,
        "error_name": "SQLITE_CONSTRAINT_CHECK",
        "message": "CHECK constraint failed: (binding_level='TASK' AND attempt_id IS NULL) OR\n         (binding_level='ATTEMPT' AND attempt_id IS NOT NULL)"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 15
  },
  {
    "id": "source/N7b-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 275,
        "actual_code": 275,
        "error_name": "SQLITE_CONSTRAINT_CHECK",
        "message": "CHECK constraint failed: (binding_level='TASK' AND attempt_id IS NULL) OR\n         (binding_level='ATTEMPT' AND attempt_id IS NOT NULL)"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/N8a-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 16
  },
  {
    "id": "source/N8b-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/N8c-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 16
  },
  {
    "id": "source/N8d-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/H01-update",
    "status": "PASS",
    "detail": {
      "expected_code": 1811,
      "actual_code": 1811,
      "error_name": "SQLITE_CONSTRAINT_TRIGGER",
      "message": "handoff_records are immutable"
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/H01-delete",
    "status": "PASS",
    "detail": {
      "expected_code": 1811,
      "actual_code": 1811,
      "error_name": "SQLITE_CONSTRAINT_TRIGGER",
      "message": "handoff_records are immutable"
    },
    "elapsed_ms": 15
  },
  {
    "id": "source/T01-rollback",
    "status": "PASS",
    "detail": {
      "expected_code": 787,
      "actual_code": 787,
      "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
      "message": "FOREIGN KEY constraint failed",
      "all_tables_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/R01-open",
    "status": "PASS",
    "detail": {
      "denials": {
        "identity-id": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "identity-project_id": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "identity-task_id": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "identity-attempt_id": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "identity-cancel_event": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "identity-result_event": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "identity-mode": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "whole binding": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "case delete": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case cannot be deleted"
        },
        "replace": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "cancel case replacement forbidden"
        },
        "VERIFYING->ACCEPTED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->ACKED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->CANCELLED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->CANCELLING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->DELIVERED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->DISPATCHING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->DRAFT": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->FAILED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->PENDING_ACCEPTANCE": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->QUEUED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->REVIEWING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->REWORK": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->RUNNING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->WAITING_APPROVAL": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->ACCEPTED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->ACKED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->CANCELLED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->CANCELLING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->DELIVERED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->DISPATCHING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->DRAFT": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->FAILED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->PENDING_ACCEPTANCE": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->QUEUED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->REVIEWING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->REWORK": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->RUNNING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->WAITING_APPROVAL": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "new attempt": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks new attempt"
        },
        "close": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks attempt progress"
        },
        "intent": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks attempt progress"
        },
        "transition event": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks transition event"
        },
        "context": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review context"
        },
        "INDEPENDENT": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review"
        },
        "ACCEPTANCE": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review"
        },
        "artifact link": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review artifact link"
        },
        "reference link": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review reference"
        },
        "artifact update": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review artifact update"
        },
        "artifact delete": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review artifact delete"
        },
        "reference update": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review reference update"
        },
        "reference delete": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review reference delete"
        },
        "artifact inbound": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review artifact update"
        },
        "reference inbound": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review reference update"
        },
        "artifact outbound": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review artifact update"
        },
        "reference outbound": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review reference update"
        },
        "rebind on resolution": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "immutable decision": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "resolved cancel cases are immutable"
        },
        "resolved delete": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "resolved cancel cases are immutable"
        }
      },
      "both_directions": true,
      "evidence_append": true,
      "after_resolution": "REVIEWING",
      "snapshot_unchanged": true
    },
    "elapsed_ms": 94
  },
  {
    "id": "source/R01-late-cases",
    "status": "PASS",
    "detail": [
      {
        "mode": "LATE_CANCELLED",
        "initial_state": "CANCELLED",
        "final_state": "CANCELLED",
        "denials": {
          "QUEUED": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "DISPATCHING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "RUNNING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "VERIFYING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "REWORK": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "DELIVERED": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "REVIEWING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "PENDING_ACCEPTANCE": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "ACCEPTED": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "retry": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks new attempt"
          },
          "update": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "closed attempts are immutable"
          },
          "delete": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "closed attempts are immutable"
          },
          "ACK_LATE": {
            "expected_code": 275,
            "actual_code": 275,
            "error_name": "SQLITE_CONSTRAINT_CHECK",
            "message": "CHECK constraint failed: (status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL\n          AND decided_ms IS NULL AND decision_event IS NULL)\n      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL\n          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL\n          AND decision_event IS NOT NULL AND (\n            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))\n            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')\n            OR (mode='LATE_OTHER' AND verdict='ACK_LATE')))"
          },
          "INVALID": {
            "expected_code": 275,
            "actual_code": 275,
            "error_name": "SQLITE_CONSTRAINT_CHECK",
            "message": "CHECK constraint failed: (status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL\n          AND decided_ms IS NULL AND decision_event IS NULL)\n      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL\n          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL\n          AND decision_event IS NOT NULL AND (\n            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))\n            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')\n            OR (mode='LATE_OTHER' AND verdict='ACK_LATE')))"
          },
          "SEND_TO_REVIEW": {
            "expected_code": 275,
            "actual_code": 275,
            "error_name": "SQLITE_CONSTRAINT_CHECK",
            "message": "CHECK constraint failed: (status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL\n          AND decided_ms IS NULL AND decision_event IS NULL)\n      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL\n          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL\n          AND decision_event IS NOT NULL AND (\n            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))\n            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')\n            OR (mode='LATE_OTHER' AND verdict='ACK_LATE')))"
          }
        },
        "only_permitted_verdict": "KEEP_CANCEL",
        "owner_authorization": "NOT_RUN",
        "case_status": "OPEN",
        "closed_attempt_unchanged": true
      },
      {
        "mode": "LATE_OTHER",
        "initial_state": "FAILED",
        "final_state": "FAILED",
        "denials": {
          "QUEUED": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "DISPATCHING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "RUNNING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "VERIFYING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "REWORK": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "DELIVERED": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "REVIEWING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "PENDING_ACCEPTANCE": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "ACCEPTED": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "retry": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks new attempt"
          },
          "update": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "closed attempts are immutable"
          },
          "delete": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "closed attempts are immutable"
          },
          "INVALID": {
            "expected_code": 275,
            "actual_code": 275,
            "error_name": "SQLITE_CONSTRAINT_CHECK",
            "message": "CHECK constraint failed: (status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL\n          AND decided_ms IS NULL AND decision_event IS NULL)\n      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL\n          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL\n          AND decision_event IS NOT NULL AND (\n            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))\n            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')\n            OR (mode='LATE_OTHER' AND verdict='ACK_LATE')))"
          },
          "KEEP_CANCEL": {
            "expected_code": 275,
            "actual_code": 275,
            "error_name": "SQLITE_CONSTRAINT_CHECK",
            "message": "CHECK constraint failed: (status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL\n          AND decided_ms IS NULL AND decision_event IS NULL)\n      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL\n          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL\n          AND decision_event IS NOT NULL AND (\n            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))\n            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')\n            OR (mode='LATE_OTHER' AND verdict='ACK_LATE')))"
          },
          "SEND_TO_REVIEW": {
            "expected_code": 275,
            "actual_code": 275,
            "error_name": "SQLITE_CONSTRAINT_CHECK",
            "message": "CHECK constraint failed: (status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL\n          AND decided_ms IS NULL AND decision_event IS NULL)\n      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL\n          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL\n          AND decision_event IS NOT NULL AND (\n            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))\n            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')\n            OR (mode='LATE_OTHER' AND verdict='ACK_LATE')))"
          }
        },
        "only_permitted_verdict": "ACK_LATE",
        "owner_authorization": "NOT_RUN",
        "case_status": "OPEN",
        "closed_attempt_unchanged": true
      }
    ],
    "elapsed_ms": 16
  },
  {
    "id": "source/R02-enums",
    "status": "PASS",
    "detail": {
      "tasks.state": {
        "valid": [
          "DRAFT",
          "WAITING_APPROVAL",
          "QUEUED",
          "DISPATCHING",
          "ACKED",
          "RUNNING",
          "CANCELLING",
          "UNKNOWN_DELIVERY",
          "VERIFYING",
          "DELIVERED",
          "REVIEWING",
          "PENDING_ACCEPTANCE",
          "REWORK",
          "FAILED",
          "ACCEPTED",
          "CANCELLED"
        ],
        "invalid": {
          "expected_code": 275,
          "actual_code": 275,
          "error_name": "SQLITE_CONSTRAINT_CHECK",
          "message": "CHECK constraint failed: state IN ('DRAFT','WAITING_APPROVAL','QUEUED','DISPATCHING',\n    'ACKED','RUNNING','CANCELLING','UNKNOWN_DELIVERY','VERIFYING','DELIVERED','REVIEWING',\n    'PENDING_ACCEPTANCE','REWORK','FAILED','ACCEPTED','CANCELLED')"
        },
        "null": {
          "expected_code": 1299,
          "actual_code": 1299,
          "error_name": "SQLITE_CONSTRAINT_NOTNULL",
          "message": "NOT NULL constraint failed: tasks.state"
        }
      },
      "task_attempts.phase": {
        "valid": [
          "PREPARED",
          "INTENT",
          "ACKED",
          "RUNNING",
          "CANCELLING",
          "UNKNOWN",
          "VERIFYING",
          "CLOSED"
        ],
        "invalid": {
          "expected_code": 275,
          "actual_code": 275,
          "error_name": "SQLITE_CONSTRAINT_CHECK",
          "message": "CHECK constraint failed: phase IN ('PREPARED','INTENT','ACKED','RUNNING','CANCELLING',\n    'UNKNOWN','VERIFYING','CLOSED')"
        },
        "null": {
          "expected_code": 1299,
          "actual_code": 1299,
          "error_name": "SQLITE_CONSTRAINT_NOTNULL",
          "message": "NOT NULL constraint failed: task_attempts.phase"
        }
      },
      "task_attempts.outcome": {
        "valid": [
          "DELIVERED",
          "FAILED",
          "CANCELLED",
          "UNSENT"
        ],
        "invalid": {
          "expected_code": 275,
          "actual_code": 275,
          "error_name": "SQLITE_CONSTRAINT_CHECK",
          "message": "CHECK constraint failed: outcome IS NULL OR outcome IN ('DELIVERED','FAILED','CANCELLED','UNSENT')"
        },
        "null": "allowed"
      },
      "task_events.before_state": {
        "valid": [
          "DRAFT",
          "WAITING_APPROVAL",
          "QUEUED",
          "DISPATCHING",
          "ACKED",
          "RUNNING",
          "CANCELLING",
          "UNKNOWN_DELIVERY",
          "VERIFYING",
          "DELIVERED",
          "REVIEWING",
          "PENDING_ACCEPTANCE",
          "REWORK",
          "FAILED",
          "ACCEPTED",
          "CANCELLED"
        ],
        "invalid": {
          "expected_code": 275,
          "actual_code": 275,
          "error_name": "SQLITE_CONSTRAINT_CHECK",
          "message": "CHECK constraint failed: before_state IN ('DRAFT','WAITING_APPROVAL','QUEUED','DISPATCHING',\n    'ACKED','RUNNING','CANCELLING','UNKNOWN_DELIVERY','VERIFYING','DELIVERED','REVIEWING',\n    'PENDING_ACCEPTANCE','REWORK','FAILED','ACCEPTED','CANCELLED')"
        },
        "null": {
          "expected_code": 1299,
          "actual_code": 1299,
          "error_name": "SQLITE_CONSTRAINT_NOTNULL",
          "message": "NOT NULL constraint failed: task_events.before_state"
        }
      },
      "task_events.after_state": {
        "valid": [
          "DRAFT",
          "WAITING_APPROVAL",
          "QUEUED",
          "DISPATCHING",
          "ACKED",
          "RUNNING",
          "CANCELLING",
          "UNKNOWN_DELIVERY",
          "VERIFYING",
          "DELIVERED",
          "REVIEWING",
          "PENDING_ACCEPTANCE",
          "REWORK",
          "FAILED",
          "ACCEPTED",
          "CANCELLED"
        ],
        "invalid": {
          "expected_code": 275,
          "actual_code": 275,
          "error_name": "SQLITE_CONSTRAINT_CHECK",
          "message": "CHECK constraint failed: after_state IN ('DRAFT','WAITING_APPROVAL','QUEUED','DISPATCHING',\n    'ACKED','RUNNING','CANCELLING','UNKNOWN_DELIVERY','VERIFYING','DELIVERED','REVIEWING',\n    'PENDING_ACCEPTANCE','REWORK','FAILED','ACCEPTED','CANCELLED')"
        },
        "null": {
          "expected_code": 1299,
          "actual_code": 1299,
          "error_name": "SQLITE_CONSTRAINT_NOTNULL",
          "message": "NOT NULL constraint failed: task_events.after_state"
        }
      }
    },
    "elapsed_ms": 265
  },
  {
    "id": "source/U01-UNIQUE(project_id, task_id, no)",
    "status": "PASS",
    "detail": {
      "scope": "full schema",
      "failure": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: task_attempts.project_id, task_attempts.task_id, task_attempts.no"
      },
      "control": "allowed",
      "snapshot_unchanged": true,
      "constraint": "UNIQUE(project_id, task_id, no)",
      "sqlite_index": "sqlite_autoindex_task_attempts_4",
      "columns": [
        "project_id",
        "task_id",
        "no"
      ]
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/U01-one_open_attempt",
    "status": "PASS",
    "detail": {
      "scope": "full schema",
      "failure": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: task_attempts.project_id, task_attempts.task_id"
      },
      "control": "allowed",
      "snapshot_unchanged": true,
      "constraint": "one_open_attempt",
      "sqlite_index": "one_open_attempt",
      "columns": [
        "project_id",
        "task_id"
      ]
    },
    "elapsed_ms": 16
  },
  {
    "id": "source/U01-one_session_use",
    "status": "PASS",
    "detail": {
      "scope": "isolated exact index DDL",
      "failure": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: task_attempts.project_id, task_attempts.session_id"
      },
      "full_schema_joint": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: task_attempts.project_id, task_attempts.session_id"
      },
      "reuse_after_close": true,
      "snapshot_unchanged": true,
      "constraint": "one_session_use",
      "sqlite_index": "one_session_use",
      "columns": [
        "project_id",
        "session_id"
      ]
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/U01-one_active_memory",
    "status": "PASS",
    "detail": {
      "scope": "full schema",
      "failure": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: project_memories.project_id, project_memories.topic"
      },
      "control": "allowed",
      "snapshot_unchanged": true,
      "constraint": "one_active_memory",
      "sqlite_index": "one_active_memory",
      "columns": [
        "project_id",
        "topic"
      ]
    },
    "elapsed_ms": 0
  },
  {
    "id": "source/U01-UNIQUE(project_id, business_key)",
    "status": "PASS",
    "detail": {
      "scope": "full schema",
      "failure": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: tasks.project_id, tasks.business_key"
      },
      "control": "allowed",
      "snapshot_unchanged": true,
      "constraint": "UNIQUE(project_id, business_key)",
      "sqlite_index": "sqlite_autoindex_tasks_3",
      "columns": [
        "project_id",
        "business_key"
      ]
    },
    "elapsed_ms": 15
  },
  {
    "id": "T02-commit",
    "status": "PASS",
    "detail": {
      "task_and_event_committed": true,
      "new_connection_fk": 1
    },
    "elapsed_ms": 47
  },
  {
    "id": "C01-C02",
    "status": "PASS",
    "detail": {
      "busy_elapsed_ms": 2250,
      "read_isolation": true,
      "second_writer_after_release": true
    },
    "elapsed_ms": 2344
  },
  {
    "id": "C03-claim",
    "status": "PASS",
    "detail": {
      "conditional_rows": [
        1,
        0
      ],
      "attempts": 1,
      "atomic_budget_receipt_event": true
    },
    "elapsed_ms": 47
  },
  {
    "id": "B01-B02",
    "status": "PASS",
    "detail": {
      "snapshot_equal": true,
      "post_backup_change_absent": true,
      "restore_dispatch": "LOCKED_BY_PROCEDURE_NO_DISPATCHER",
      "rechecked": [
        "D02-integrity",
        "N1-insert",
        "N1-update",
        "N2-insert",
        "N2-update",
        "N3-insert",
        "N3-update",
        "N4-insert",
        "N4-update",
        "N5a-insert",
        "N5b-insert",
        "N6-insert",
        "N7a-insert",
        "N7b-insert",
        "N7b-update",
        "N8a-update",
        "N8b-update",
        "N8c-insert",
        "N8d-insert",
        "H01-update",
        "H01-delete",
        "T01-rollback",
        "R01-open",
        "R01-late-cases",
        "R02-enums",
        "U01-UNIQUE(project_id, task_id, no)",
        "U01-one_open_attempt",
        "U01-one_session_use",
        "U01-one_active_memory",
        "U01-UNIQUE(project_id, business_key)"
      ]
    },
    "elapsed_ms": 796
  },
  {
    "id": "restored/D02-integrity",
    "status": "PASS",
    "detail": {
      "core_entities_with_fixtures": 13
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/N1-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 16
  },
  {
    "id": "restored/N1-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 15
  },
  {
    "id": "restored/N2-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/N2-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 16
  },
  {
    "id": "restored/N3-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/N3-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 15
  },
  {
    "id": "restored/N4-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/N4-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 16
  },
  {
    "id": "restored/N5a-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 16
  },
  {
    "id": "restored/N5b-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/N6-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 15
  },
  {
    "id": "restored/N7a-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 275,
        "actual_code": 275,
        "error_name": "SQLITE_CONSTRAINT_CHECK",
        "message": "CHECK constraint failed: (from_attempt IS NULL AND to_attempt IS NULL) OR task_id IS NOT NULL"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/N7b-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 275,
        "actual_code": 275,
        "error_name": "SQLITE_CONSTRAINT_CHECK",
        "message": "CHECK constraint failed: (binding_level='TASK' AND attempt_id IS NULL) OR\n         (binding_level='ATTEMPT' AND attempt_id IS NOT NULL)"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 16
  },
  {
    "id": "restored/N7b-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 275,
        "actual_code": 275,
        "error_name": "SQLITE_CONSTRAINT_CHECK",
        "message": "CHECK constraint failed: (binding_level='TASK' AND attempt_id IS NULL) OR\n         (binding_level='ATTEMPT' AND attempt_id IS NOT NULL)"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/N8a-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/N8b-update",
    "status": "PASS",
    "detail": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 16
  },
  {
    "id": "restored/N8c-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/N8d-insert",
    "status": "PASS",
    "detail": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "elapsed_ms": 15
  },
  {
    "id": "restored/H01-update",
    "status": "PASS",
    "detail": {
      "expected_code": 1811,
      "actual_code": 1811,
      "error_name": "SQLITE_CONSTRAINT_TRIGGER",
      "message": "handoff_records are immutable"
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/H01-delete",
    "status": "PASS",
    "detail": {
      "expected_code": 1811,
      "actual_code": 1811,
      "error_name": "SQLITE_CONSTRAINT_TRIGGER",
      "message": "handoff_records are immutable"
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/T01-rollback",
    "status": "PASS",
    "detail": {
      "expected_code": 787,
      "actual_code": 787,
      "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
      "message": "FOREIGN KEY constraint failed",
      "all_tables_unchanged": true
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/R01-open",
    "status": "PASS",
    "detail": {
      "denials": {
        "identity-id": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "identity-project_id": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "identity-task_id": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "identity-attempt_id": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "identity-cancel_event": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "identity-result_event": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "identity-mode": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "whole binding": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "case delete": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case cannot be deleted"
        },
        "replace": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "cancel case replacement forbidden"
        },
        "VERIFYING->ACCEPTED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->ACKED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->CANCELLED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->CANCELLING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->DELIVERED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->DISPATCHING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->DRAFT": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->FAILED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->PENDING_ACCEPTANCE": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->QUEUED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->REVIEWING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->REWORK": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->RUNNING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "VERIFYING->WAITING_APPROVAL": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->ACCEPTED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->ACKED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->CANCELLED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->CANCELLING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->DELIVERED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->DISPATCHING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->DRAFT": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->FAILED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->PENDING_ACCEPTANCE": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->QUEUED": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->REVIEWING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->REWORK": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->RUNNING": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "UNKNOWN_DELIVERY->WAITING_APPROVAL": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks task transition"
        },
        "new attempt": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks new attempt"
        },
        "close": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks attempt progress"
        },
        "intent": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks attempt progress"
        },
        "transition event": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks transition event"
        },
        "context": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review context"
        },
        "INDEPENDENT": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review"
        },
        "ACCEPTANCE": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review"
        },
        "artifact link": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review artifact link"
        },
        "reference link": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review reference"
        },
        "artifact update": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review artifact update"
        },
        "artifact delete": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review artifact delete"
        },
        "reference update": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review reference update"
        },
        "reference delete": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review reference delete"
        },
        "artifact inbound": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review artifact update"
        },
        "reference inbound": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review reference update"
        },
        "artifact outbound": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review artifact update"
        },
        "reference outbound": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case blocks review reference update"
        },
        "rebind on resolution": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "OPEN cancel case identity is immutable"
        },
        "immutable decision": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "resolved cancel cases are immutable"
        },
        "resolved delete": {
          "expected_code": 1811,
          "actual_code": 1811,
          "error_name": "SQLITE_CONSTRAINT_TRIGGER",
          "message": "resolved cancel cases are immutable"
        }
      },
      "both_directions": true,
      "evidence_append": true,
      "after_resolution": "REVIEWING",
      "snapshot_unchanged": true
    },
    "elapsed_ms": 78
  },
  {
    "id": "restored/R01-late-cases",
    "status": "PASS",
    "detail": [
      {
        "mode": "LATE_CANCELLED",
        "initial_state": "CANCELLED",
        "final_state": "CANCELLED",
        "denials": {
          "QUEUED": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "DISPATCHING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "RUNNING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "VERIFYING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "REWORK": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "DELIVERED": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "REVIEWING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "PENDING_ACCEPTANCE": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "ACCEPTED": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "retry": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks new attempt"
          },
          "update": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "closed attempts are immutable"
          },
          "delete": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "closed attempts are immutable"
          },
          "ACK_LATE": {
            "expected_code": 275,
            "actual_code": 275,
            "error_name": "SQLITE_CONSTRAINT_CHECK",
            "message": "CHECK constraint failed: (status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL\n          AND decided_ms IS NULL AND decision_event IS NULL)\n      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL\n          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL\n          AND decision_event IS NOT NULL AND (\n            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))\n            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')\n            OR (mode='LATE_OTHER' AND verdict='ACK_LATE')))"
          },
          "INVALID": {
            "expected_code": 275,
            "actual_code": 275,
            "error_name": "SQLITE_CONSTRAINT_CHECK",
            "message": "CHECK constraint failed: (status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL\n          AND decided_ms IS NULL AND decision_event IS NULL)\n      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL\n          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL\n          AND decision_event IS NOT NULL AND (\n            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))\n            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')\n            OR (mode='LATE_OTHER' AND verdict='ACK_LATE')))"
          },
          "SEND_TO_REVIEW": {
            "expected_code": 275,
            "actual_code": 275,
            "error_name": "SQLITE_CONSTRAINT_CHECK",
            "message": "CHECK constraint failed: (status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL\n          AND decided_ms IS NULL AND decision_event IS NULL)\n      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL\n          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL\n          AND decision_event IS NOT NULL AND (\n            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))\n            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')\n            OR (mode='LATE_OTHER' AND verdict='ACK_LATE')))"
          }
        },
        "only_permitted_verdict": "KEEP_CANCEL",
        "owner_authorization": "NOT_RUN",
        "case_status": "OPEN",
        "closed_attempt_unchanged": true
      },
      {
        "mode": "LATE_OTHER",
        "initial_state": "FAILED",
        "final_state": "FAILED",
        "denials": {
          "QUEUED": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "DISPATCHING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "RUNNING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "VERIFYING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "REWORK": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "DELIVERED": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "REVIEWING": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "PENDING_ACCEPTANCE": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "ACCEPTED": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks task transition"
          },
          "retry": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "OPEN cancel case blocks new attempt"
          },
          "update": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "closed attempts are immutable"
          },
          "delete": {
            "expected_code": 1811,
            "actual_code": 1811,
            "error_name": "SQLITE_CONSTRAINT_TRIGGER",
            "message": "closed attempts are immutable"
          },
          "INVALID": {
            "expected_code": 275,
            "actual_code": 275,
            "error_name": "SQLITE_CONSTRAINT_CHECK",
            "message": "CHECK constraint failed: (status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL\n          AND decided_ms IS NULL AND decision_event IS NULL)\n      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL\n          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL\n          AND decision_event IS NOT NULL AND (\n            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))\n            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')\n            OR (mode='LATE_OTHER' AND verdict='ACK_LATE')))"
          },
          "KEEP_CANCEL": {
            "expected_code": 275,
            "actual_code": 275,
            "error_name": "SQLITE_CONSTRAINT_CHECK",
            "message": "CHECK constraint failed: (status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL\n          AND decided_ms IS NULL AND decision_event IS NULL)\n      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL\n          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL\n          AND decision_event IS NOT NULL AND (\n            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))\n            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')\n            OR (mode='LATE_OTHER' AND verdict='ACK_LATE')))"
          },
          "SEND_TO_REVIEW": {
            "expected_code": 275,
            "actual_code": 275,
            "error_name": "SQLITE_CONSTRAINT_CHECK",
            "message": "CHECK constraint failed: (status='OPEN' AND verdict IS NULL AND owner_ref IS NULL AND reason IS NULL\n          AND decided_ms IS NULL AND decision_event IS NULL)\n      OR (status='RESOLVED' AND verdict IS NOT NULL AND owner_ref IS NOT NULL\n          AND reason IS NOT NULL AND length(trim(reason)) > 0 AND decided_ms IS NOT NULL\n          AND decision_event IS NOT NULL AND (\n            (mode='ACTIVE' AND verdict IN ('KEEP_CANCEL','SEND_TO_REVIEW','INVALID'))\n            OR (mode='LATE_CANCELLED' AND verdict='KEEP_CANCEL')\n            OR (mode='LATE_OTHER' AND verdict='ACK_LATE')))"
          }
        },
        "only_permitted_verdict": "ACK_LATE",
        "owner_authorization": "NOT_RUN",
        "case_status": "OPEN",
        "closed_attempt_unchanged": true
      }
    ],
    "elapsed_ms": 32
  },
  {
    "id": "restored/R02-enums",
    "status": "PASS",
    "detail": {
      "tasks.state": {
        "valid": [
          "DRAFT",
          "WAITING_APPROVAL",
          "QUEUED",
          "DISPATCHING",
          "ACKED",
          "RUNNING",
          "CANCELLING",
          "UNKNOWN_DELIVERY",
          "VERIFYING",
          "DELIVERED",
          "REVIEWING",
          "PENDING_ACCEPTANCE",
          "REWORK",
          "FAILED",
          "ACCEPTED",
          "CANCELLED"
        ],
        "invalid": {
          "expected_code": 275,
          "actual_code": 275,
          "error_name": "SQLITE_CONSTRAINT_CHECK",
          "message": "CHECK constraint failed: state IN ('DRAFT','WAITING_APPROVAL','QUEUED','DISPATCHING',\n    'ACKED','RUNNING','CANCELLING','UNKNOWN_DELIVERY','VERIFYING','DELIVERED','REVIEWING',\n    'PENDING_ACCEPTANCE','REWORK','FAILED','ACCEPTED','CANCELLED')"
        },
        "null": {
          "expected_code": 1299,
          "actual_code": 1299,
          "error_name": "SQLITE_CONSTRAINT_NOTNULL",
          "message": "NOT NULL constraint failed: tasks.state"
        }
      },
      "task_attempts.phase": {
        "valid": [
          "PREPARED",
          "INTENT",
          "ACKED",
          "RUNNING",
          "CANCELLING",
          "UNKNOWN",
          "VERIFYING",
          "CLOSED"
        ],
        "invalid": {
          "expected_code": 275,
          "actual_code": 275,
          "error_name": "SQLITE_CONSTRAINT_CHECK",
          "message": "CHECK constraint failed: phase IN ('PREPARED','INTENT','ACKED','RUNNING','CANCELLING',\n    'UNKNOWN','VERIFYING','CLOSED')"
        },
        "null": {
          "expected_code": 1299,
          "actual_code": 1299,
          "error_name": "SQLITE_CONSTRAINT_NOTNULL",
          "message": "NOT NULL constraint failed: task_attempts.phase"
        }
      },
      "task_attempts.outcome": {
        "valid": [
          "DELIVERED",
          "FAILED",
          "CANCELLED",
          "UNSENT"
        ],
        "invalid": {
          "expected_code": 275,
          "actual_code": 275,
          "error_name": "SQLITE_CONSTRAINT_CHECK",
          "message": "CHECK constraint failed: outcome IS NULL OR outcome IN ('DELIVERED','FAILED','CANCELLED','UNSENT')"
        },
        "null": "allowed"
      },
      "task_events.before_state": {
        "valid": [
          "DRAFT",
          "WAITING_APPROVAL",
          "QUEUED",
          "DISPATCHING",
          "ACKED",
          "RUNNING",
          "CANCELLING",
          "UNKNOWN_DELIVERY",
          "VERIFYING",
          "DELIVERED",
          "REVIEWING",
          "PENDING_ACCEPTANCE",
          "REWORK",
          "FAILED",
          "ACCEPTED",
          "CANCELLED"
        ],
        "invalid": {
          "expected_code": 275,
          "actual_code": 275,
          "error_name": "SQLITE_CONSTRAINT_CHECK",
          "message": "CHECK constraint failed: before_state IN ('DRAFT','WAITING_APPROVAL','QUEUED','DISPATCHING',\n    'ACKED','RUNNING','CANCELLING','UNKNOWN_DELIVERY','VERIFYING','DELIVERED','REVIEWING',\n    'PENDING_ACCEPTANCE','REWORK','FAILED','ACCEPTED','CANCELLED')"
        },
        "null": {
          "expected_code": 1299,
          "actual_code": 1299,
          "error_name": "SQLITE_CONSTRAINT_NOTNULL",
          "message": "NOT NULL constraint failed: task_events.before_state"
        }
      },
      "task_events.after_state": {
        "valid": [
          "DRAFT",
          "WAITING_APPROVAL",
          "QUEUED",
          "DISPATCHING",
          "ACKED",
          "RUNNING",
          "CANCELLING",
          "UNKNOWN_DELIVERY",
          "VERIFYING",
          "DELIVERED",
          "REVIEWING",
          "PENDING_ACCEPTANCE",
          "REWORK",
          "FAILED",
          "ACCEPTED",
          "CANCELLED"
        ],
        "invalid": {
          "expected_code": 275,
          "actual_code": 275,
          "error_name": "SQLITE_CONSTRAINT_CHECK",
          "message": "CHECK constraint failed: after_state IN ('DRAFT','WAITING_APPROVAL','QUEUED','DISPATCHING',\n    'ACKED','RUNNING','CANCELLING','UNKNOWN_DELIVERY','VERIFYING','DELIVERED','REVIEWING',\n    'PENDING_ACCEPTANCE','REWORK','FAILED','ACCEPTED','CANCELLED')"
        },
        "null": {
          "expected_code": 1299,
          "actual_code": 1299,
          "error_name": "SQLITE_CONSTRAINT_NOTNULL",
          "message": "NOT NULL constraint failed: task_events.after_state"
        }
      }
    },
    "elapsed_ms": 234
  },
  {
    "id": "restored/U01-UNIQUE(project_id, task_id, no)",
    "status": "PASS",
    "detail": {
      "scope": "full schema",
      "failure": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: task_attempts.project_id, task_attempts.task_id, task_attempts.no"
      },
      "control": "allowed",
      "snapshot_unchanged": true,
      "constraint": "UNIQUE(project_id, task_id, no)",
      "sqlite_index": "sqlite_autoindex_task_attempts_4",
      "columns": [
        "project_id",
        "task_id",
        "no"
      ]
    },
    "elapsed_ms": 16
  },
  {
    "id": "restored/U01-one_open_attempt",
    "status": "PASS",
    "detail": {
      "scope": "full schema",
      "failure": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: task_attempts.project_id, task_attempts.task_id"
      },
      "control": "allowed",
      "snapshot_unchanged": true,
      "constraint": "one_open_attempt",
      "sqlite_index": "one_open_attempt",
      "columns": [
        "project_id",
        "task_id"
      ]
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/U01-one_session_use",
    "status": "PASS",
    "detail": {
      "scope": "isolated exact index DDL",
      "failure": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: task_attempts.project_id, task_attempts.session_id"
      },
      "full_schema_joint": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: task_attempts.project_id, task_attempts.session_id"
      },
      "reuse_after_close": true,
      "snapshot_unchanged": true,
      "constraint": "one_session_use",
      "sqlite_index": "one_session_use",
      "columns": [
        "project_id",
        "session_id"
      ]
    },
    "elapsed_ms": 15
  },
  {
    "id": "restored/U01-one_active_memory",
    "status": "PASS",
    "detail": {
      "scope": "full schema",
      "failure": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: project_memories.project_id, project_memories.topic"
      },
      "control": "allowed",
      "snapshot_unchanged": true,
      "constraint": "one_active_memory",
      "sqlite_index": "one_active_memory",
      "columns": [
        "project_id",
        "topic"
      ]
    },
    "elapsed_ms": 0
  },
  {
    "id": "restored/U01-UNIQUE(project_id, business_key)",
    "status": "PASS",
    "detail": {
      "scope": "full schema",
      "failure": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: tasks.project_id, tasks.business_key"
      },
      "control": "allowed",
      "snapshot_unchanged": true,
      "constraint": "UNIQUE(project_id, business_key)",
      "sqlite_index": "sqlite_autoindex_tasks_3",
      "columns": [
        "project_id",
        "business_key"
      ]
    },
    "elapsed_ms": 16
  }
]
```

## 补测

```json
{
  "D01": {
    "setup": {
      "foreign_keys": 1,
      "busy_timeout": 2000,
      "synchronous": 2,
      "journal_mode": "wal"
    },
    "T02-reopen/W1": {
      "foreign_keys": 1,
      "busy_timeout": 2000,
      "synchronous": 2,
      "journal_mode": "wal"
    },
    "W2": {
      "foreign_keys": 1,
      "busy_timeout": 2000,
      "synchronous": 2,
      "journal_mode": "wal"
    }
  },
  "commit": [
    [
      2,
      1
    ],
    [
      3,
      2
    ]
  ],
  "T02": {
    "N1-insert": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "N1-update": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "N2-insert": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "N2-update": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "N3-insert": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "N3-update": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "N4-insert": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "N4-update": {
      "method": "update",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "N5a-insert": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    },
    "N5b-insert": {
      "method": "insert",
      "control": "allowed",
      "failure": {
        "expected_code": 787,
        "actual_code": 787,
        "error_name": "SQLITE_CONSTRAINT_FOREIGNKEY",
        "message": "FOREIGN KEY constraint failed"
      },
      "snapshot_unchanged": true
    }
  },
  "C01": {
    "busy_code": 5,
    "elapsed_ms": 2234,
    "rollback_snapshot_equal": true,
    "old": 1,
    "w2_commit_seen_by_w1": 3
  },
  "U01": {
    "one_open_attempt": {
      "scope": "full schema",
      "failure": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: task_attempts.project_id, task_attempts.task_id"
      },
      "control": "allowed",
      "snapshot_unchanged": true,
      "constraint": "one_open_attempt",
      "sqlite_index": "one_open_attempt",
      "columns": [
        "project_id",
        "task_id"
      ]
    },
    "one_session_use": {
      "scope": "isolated exact index DDL",
      "failure": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: task_attempts.project_id, task_attempts.session_id"
      },
      "full_schema_joint": {
        "expected_code": 2067,
        "actual_code": 2067,
        "error_name": "SQLITE_CONSTRAINT_UNIQUE",
        "message": "UNIQUE constraint failed: task_attempts.project_id, task_attempts.session_id"
      },
      "reuse_after_close": true,
      "snapshot_unchanged": true,
      "constraint": "one_session_use",
      "sqlite_index": "one_session_use",
      "columns": [
        "project_id",
        "session_id"
      ]
    },
    "parallel_control": [
      [
        "T_A",
        "S_A"
      ],
      [
        "T_A2",
        "S_A2"
      ]
    ]
  },
  "integrity": "PASS",
  "db_sha256": "8151b418f1f51d1863d2b4cd677ac018ac463d22782b9b84e62395ec198815f8"
}
```

## 两次受控中断

```json
[
  {
    "mode": "before",
    "initial": 1,
    "recovered": 2,
    "snapshot_equal": true,
    "lock_ms": 0.0,
    "integrity_check": "ok",
    "foreign_key_check": 0,
    "write_rollback": "PASS",
    "status": "PASS",
    "exit": 1,
    "baseline": {
      "before.sqlite": {
        "bytes": 462848,
        "acl": "PASS",
        "sha256": "afe78f3e408d4ddb7046ee23503b8a36dd748f2c9d6fdd75ec08060a486c068a"
      }
    },
    "pre_reopen": {
      "before.sqlite": {
        "bytes": 462848,
        "acl": "PASS",
        "sha256": "afe78f3e408d4ddb7046ee23503b8a36dd748f2c9d6fdd75ec08060a486c068a"
      },
      "before.sqlite-shm": {
        "bytes": 32768,
        "acl": "PASS",
        "sha256": "22d7cadbd208f706a90609ab8fcd5a800ba406e2ece3903d05de05eb25695d18"
      },
      "before.sqlite-wal": {
        "bytes": 4152,
        "acl": "PASS",
        "sha256": "a68196cf6c8e3781677915ca9d09327d2d2406308eb5ca54943aa26b1d3363f9"
      }
    },
    "final": {
      "before.sqlite": {
        "bytes": 462848,
        "acl": "PASS",
        "sha256": "b2586ede6dbc0ac7c663a45d864d785b1056a1c7de6ba0bafb2c6b41a85c5a7a"
      }
    }
  },
  {
    "mode": "after",
    "initial": 1,
    "recovered": 3,
    "snapshot_equal": true,
    "lock_ms": 0.0,
    "integrity_check": "ok",
    "foreign_key_check": 0,
    "write_rollback": "PASS",
    "status": "PASS",
    "exit": 1,
    "baseline": {
      "after.sqlite": {
        "bytes": 462848,
        "acl": "PASS",
        "sha256": "afe78f3e408d4ddb7046ee23503b8a36dd748f2c9d6fdd75ec08060a486c068a"
      }
    },
    "pre_reopen": {
      "after.sqlite": {
        "bytes": 462848,
        "acl": "PASS",
        "sha256": "afe78f3e408d4ddb7046ee23503b8a36dd748f2c9d6fdd75ec08060a486c068a"
      },
      "after.sqlite-shm": {
        "bytes": 32768,
        "acl": "PASS",
        "sha256": "099b2d6105d42331d4251d8af4c4470a6242551d384b944982fc45b64b8bf3c7"
      },
      "after.sqlite-wal": {
        "bytes": 8272,
        "acl": "PASS",
        "sha256": "9de85b166ac607aa05d697d882a5ed83fc1b05c3a1eb4b15bd0343856ef45927"
      }
    },
    "final": {
      "after.sqlite": {
        "bytes": 462848,
        "acl": "PASS",
        "sha256": "e502b27429cfb3646e3b066fab2d2f775f1eae97663b1f7a25683ca849cd9212"
      }
    }
  }
]
```
