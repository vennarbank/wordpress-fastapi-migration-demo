[ERROR] Could not serve app for QA: port 8000 is outside FACTORY_SERVE_PORT_RANGE=20000-20999, the ports the sandbox serves on and the QA agent may reach (item 281): the app hardcodes it. Make the app listen on the port the PORT environment variable names instead of a literal

## Gate budget
gate reject budget (FACTORY_MAX_GATE_ROUNDS) spent at round 8; verdict is error, so no further fix pass runs — operator decides

## Two-origin behavior diff
Two-origin behavior diff: NOT RUN — legacy origin: no serve command declared or derivable from the tree