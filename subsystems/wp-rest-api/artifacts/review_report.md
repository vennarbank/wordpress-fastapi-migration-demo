Verdict: changes_requested
Review comments: 3 | SAST findings: 0
Reasons: 2 blocking review comment(s)

- app/main.py:169 — The required legacy endpoint parity is not implemented: these generic entity handlers do not provide the documented ability, widget, attachment, comment, application-password, block-directory/pattern, or other legacy controller routes and their behaviors. The diff also omits the legacy font-face and widget-type controller operations. This violates the requirement to expose and preserve the eight legacy handlers and their documented rules.
- app/main.py:246 — The catch-all only rejects PUT, PATCH, and DELETE. Unsupported base-controller operations must return invalid-method with HTTP 405, but unsupported GET and POST paths fall through to FastAPI's default 404/405 behavior rather than this documented response.
- app/main.py:44 — **[advisory]** A new SQLAlchemy engine and connection pool are created for every database-dependent request and are never disposed. This can leak connections and cause avoidable overhead under load; reuse an application-scoped engine.

## Remediation round
Fix pass build: passed after 1 attempt(s). Findings 3 -> 0. Files changed: app/main.py, tests/test_core.py.

Verdict: approved
Review comments: 0 | SAST findings: 0
Reasons: no blocking findings

