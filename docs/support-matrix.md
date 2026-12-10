# Support matrix

| Area | Included support | Limit |
| --- | --- | --- |
| Application onboarding | Reviewed Express Compose fixtures and the reviewed Django Compose profile | Other frameworks, host networking, host bind mounts, or ambiguous service/health details need manual work |
| SQL injection and XSS | Shared and separate frozen HTTP model bundles; signed, owner-approved input profiles can route bounded fields to a selected category | Monitor-only. A bundle score does not prove the target app exposes or correctly decodes that input |
| Command injection and path traversal | Separate frozen CMDi/path bundle and its isolated acceptance fixture | Acceptance-fixture use only. No production enforcement or LFI detection claim |
| DDoS | Synthetic attempt-02 flow-summary model; fixed bounded feature contract and inert control | No packet capture, network collector, live traffic claim, or automatic blocking |
| Broken access control | Express PT-BAC-001 owner/other-basket regression and signed app-side policy event example | App policy enforces the denial. The event is telemetry, not an ML finding |
| Login abuse and port scans | No selectable model bundle | Excluded from the catalog |
| Runtime behavior | Fail-open, redacted, isolated Compose lab with explicit owner approval required for a short disposable gate | Runtime gating remains disabled by default and is not a production control |

Model records and SHA-256 values are in `catalog/catalog.json`. The public quickstart builds the HTTP detector from source and records the resulting local image ID in the installation plan.
