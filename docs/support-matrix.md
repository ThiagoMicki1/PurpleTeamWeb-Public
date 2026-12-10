# Support matrix

| Area | Included support | Limit |
| --- | --- | --- |
| Application onboarding | Isolated checks for compatible image-based HTTP Compose apps, including user-owned Express apps | Host networking, host bind mounts, or ambiguous service and health details need manual review |
| Defensive review | Agent guide, Semgrep rules, and security CI templates for compatible Express apps and the reviewed Django profile | Scanner matches are review candidates. App security checks depend on source evidence and the app's own tests |
| SQL injection and XSS | Shared and separate frozen HTTP model bundles; signed, owner-approved input profiles can route bounded fields to a selected category | Monitor-only. A bundle score does not prove the target app exposes or correctly decodes that input |
| Command injection and path traversal | Separate frozen CMDi/path bundle and its isolated acceptance fixture | Acceptance-fixture use only. No production enforcement or LFI detection claim |
| DDoS | Synthetic attempt-02 flow-summary model; fixed bounded feature contract and inert control | No packet capture, network collector, live traffic claim, or automatic blocking |
| Broken access control | PT-BAC-001 owner/other-basket policy regression for the reviewed Django fixture and signed app-side policy event support | App policy enforces the denial. The event records policy telemetry |
| Login abuse and port scans | No selectable model bundle | Excluded from the catalog |
| Live IDS | Opt-in single-origin Compose proxy behind the owner's existing TLS ingress. Scores approved GET query fields with the shared SQLi/XSS model | Pilot readiness is app-specific. Other traffic forwards without scoring |
| Temporary gates | Separate owner approval, signed route eligibility, explicit outage policy, expiry, and per-finding retirement against the running image in the live profile | One finding per exact enrolled route, with reapproval on an image change. CMDi/path and flow gates are isolated fixtures |

Model records and SHA-256 values are in `catalog/catalog.json`. The public quickstart builds the HTTP detector from source and records the resulting local image ID in the installation plan.
