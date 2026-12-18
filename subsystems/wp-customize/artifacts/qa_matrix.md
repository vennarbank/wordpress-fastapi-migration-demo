[ERROR] QA run failed: Server error '503 Service Unavailable' for url 'http://qa-agent:3000/api/run'
For more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/503 :: {"error":"QA_SPEC_SANDBOX=auto but SANDBOX_BACKEND is local, so there is no container runtime to isolate the spec in. Set SANDBOX_BACKEND=docker (or podman), or set QA_SPEC_SANDBOX=off to accept host execution deliberately."}

## Gate budget
gate reject budget (FACTORY_MAX_GATE_ROUNDS) spent at round 8; verdict is error, so no further fix pass runs — operator decides

## Two-origin behavior diff
Two-origin behavior diff: NOT RUN — legacy origin: no serve command declared or derivable from the tree