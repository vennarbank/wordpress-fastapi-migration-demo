Verdict: changes_requested
Review comments: 4 | SAST findings: 0
Reasons: 3 blocking review comment(s)

- tests/test_widget.py:1 — Endpoint parity is still unmet: the generated app has no counterparts for GET /wp-includes/class-wp-widget.php, GET /wp-includes/widgets/class-wp-widget-text.php, or POST /wp-includes/class-wp-widget.php. The added tests exercise widget helpers but do not provide or verify the required FastAPI routes.
- app/main.py:66 — The required file-routed handlers were not ported: this diff defines no GET or POST routes for `/wp-includes/class-wp-widget.php` and no GET route for `/wp-includes/widgets/class-wp-widget-text.php`. Implement the required handlers and confirm their dynamic route patterns.
- app/main.py:76 — **[advisory]** Because `row.data` is client-controlled, a stored `id` key overrides the database ID in the response. The same merge order is used by the other entity responses; prevent payload data from overriding the authoritative ID.
- app/widget.py:115 — Visual text has already passed through `content_filter`, which represents `widget_text_content` and may already include `do_shortcode`. Applying `shortcode_filter` again can execute shortcodes twice, violating the requirement that visual-mode text passes through `widget_text_content` while the existing `widget_text` shortcode callback is suppressed.

## Remediation round
Fix pass build: passed after 2 attempt(s). Findings 4 -> 0. Files changed: app/main.py, app/widget.py, tests/test_widget.py.

Verdict: approved
Review comments: 0 | SAST findings: 0
Reasons: no blocking findings

