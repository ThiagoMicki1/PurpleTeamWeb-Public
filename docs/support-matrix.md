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
| Gates | Separate isolated CMDi/path and synthetic flow gate fixtures and finding lifecycle checks | Fixture scope only. The installer for your app runs IDS in monitor-only mode |

Model records and SHA-256 values are in `catalog/catalog.json`. The public quickstart builds the HTTP detector from source and records the resulting local image ID in the installation plan.
