# Support matrix

| What you want to do | What you can use | When to check further |
| --- | --- | --- |
| Set up your app in the lab | Isolated checks for compatible HTTP apps that use Docker Compose, including Express apps | Review host networking, host bind mounts, or unclear service and health settings before proceeding |
| Review code and configuration | Agent guide, Semgrep rules, and GitHub Actions templates for compatible Express apps and the tested Django profile | Confirm scanner matches with source evidence and your app's tests |
| Monitor SQL injection and cross-site scripting (XSS) in the lab | Shared and separate HTTP models. Signed input profiles can send an approved field to its detector | The lab only monitors. Check that your app sends and decodes the chosen field as expected |
| Try command injection and path traversal detection | The bundled model and its isolated test fixture | The fixture covers command injection and path traversal in the lab. Local file inclusion and production use are outside that scope |
| Try the DDoS model | An offline check that scores synthetic flow summaries | The optional Compose demo has a startup issue on a fresh setup. Use the offline check for this release |
| Check who can read a basket | A Django test that lets an owner read their own basket and denies access to another user's basket. The test ID is `PT-BAC-001` | The app enforces the rule and can send a signed record of its decision |
| Check login abuse or port scans | Capstone research | These categories are outside the published model catalog |
| Monitor live traffic | A Compose proxy for one app behind the owner's HTTPS entry point. It scores approved GET query fields with the shared SQL injection and XSS model | Run a pilot on your app before enabling a block. The proxy forwards other traffic without scoring it |
| Add a temporary block, called a gate | One owner-approved finding, signed test results for the route, an outage choice, and an expiry. Retire it after checking the deployed fix | Approve again when the image changes. Command injection, path traversal, and DDoS gates run in isolated fixtures |

The local setup builds the HTTP detector from source and records its image ID in your installation plan. Model records and SHA-256 hashes are in the [catalog](../catalog/catalog.json).

The DDoS demo exits while opening its incident lock file, `/state/ids-incidents.lock`. The same permissions error occurs in v1.1.1. The bundled model still passes its [offline check](evaluation.md).
