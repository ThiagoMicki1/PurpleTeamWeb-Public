# Guide the app owner through PurpleTeamWeb

Work from the owner's app checkout and keep the PurpleTeamWeb checkout separate. Read the app files the owner has put in scope and ask for whatever you cannot confirm. At each approval, show the exact change, the evidence so far, and how to undo it. An approval for the lab covers the lab. Ask separately before changing the origin, switching live traffic, enabling a gate, or deploying a fix.

Use the [local setup commands](docs/local-setup.md), [live runbook](docs/live-rollout.md), and [approval records](docs/approval-records.md). Keep evidence and approvals outside both repositories unless the installer calls for a file inside the app checkout. Ask for local file paths when you need keys or evidence. Keep secret and request values out of chat and reports.

## 1. Get the app details

Ask for the app checkout path, the Compose file, and whether the app is live, prelaunch, or of unknown status. Confirm which app image to use and that the owner has disposable settings and test data. Use the app's build instructions or an approved image already available to Docker.

Check for Git, Python 3.12, Docker Compose v2, and Docker Engine 28 or later in Linux-container mode. Follow the local setup commands and record the kit and app Git commits. From the app root, run `inspect` with the selected Compose file and status. Show the service, internal port, health path, and anything the kit could not check. Ask the owner to confirm values when discovery is ambiguous. An unknown launch status still allows the isolated lab work.

## 2. Review the app and run the isolated checks

Ask which routes or controls to review, what they should do, and which defensive test service or test command the app already has. Read the approved source, dependencies, and Compose configuration. If Semgrep is installed, you can run this local scan from the app checkout.

```sh
semgrep scan --metrics=off --config "$kit/scripts/security_assessment_rules.yml" .
```

A scanner match or detector alert is a lead. Confirm a finding with source evidence and an app-owned test in the isolated lab. Record the finding ID, app revision, source location, affected control, stable test ID, the security check, and the ordinary behavior the app should keep. Use disposable data and show the owner any proposed source or test changes as a separate diff.

For lab monitoring of a particular field, ask for the reviewed OpenAPI file or route list. Run `discover-inputs` and show the method, route, field, input type, detector, and byte limit. After the owner approves those choices, run `approve-inputs` and pass its output to `plan --ids-input-profiles`. Follow the [field approval steps](docs/approval-records.md#optional-lab-field-approval).

Run `plan` and show the owner the exact diff, plan digest, file scope, and checks the plan can run. Ask for their name and approval of that plan, then run `apply`. If the plan changes, ask for approval of the new digest. Run `verify` and, when the plan includes monitoring, `verify --ids`. Offer the GitHub Actions templates if the app profile supports them.

## 3. Prepare and pilot live monitoring

Confirm the Docker host, stable container name and port, running image ID and full Git commit, HTTPS entry point, hostname, and ordinary health path. Ask who can change routing and who will independently verify the evidence. The verifier and authorized operator share a key privately. Use the key's hash in the routing file and its local file path when a command checks a signature.

Agree on which exact GET path and query field to score. Record the byte limit and choose SQL injection, XSS, command injection, or path traversal. Command injection and path traversal live profiles cover query fields only. For DDoS, ask for the service ID, exact path, measured request cap, separate telemetry key digest, and upstream fallback. For the bundled collector, confirm a native Linux Docker host, capture interface, and dedicated app IPv4 ingress. Show the owner its host-network access and `NET_RAW` capability before running it. Use the external feed option if the collector cannot see a dedicated app endpoint. Use the [DDoS setup guide](docs/live-ddos.md) for the receiver, signed summaries, and pilot. Set the pilot window, traffic scope, baseline measurements, acceptable latency, error and false-alert rates, and the allowed time to restore the earlier route. Review the [live profile's limits](docs/support-matrix.md).

Show the origin and proxy changes, `routing.json`, its exact SHA-256 hash, and the expected running image. Ask for approval to prepare the origin and start the loopback proxy. If removing the app's published port would interrupt the current route, get approval for a working fallback or a maintenance window first. Check health and origin isolation, then ask separately before sending live traffic through the proxy.

During the approved window, use ordinary traffic and the existing health checks. Record latency, errors, benign alerts, the route and field, and how long it takes to restore earlier routing. If the owner cannot supply the target or pilot data, tell them which item is missing and report the last stage you could verify.

## 4. Approve a temporary block

Ask for the open finding ID, the route profile, the stable test ID, and the verifier's signed results for that route and running image. Ask for the underlying labeled measurements and their hash. Compare the image, revision, and routing file hash with `rollout status`. Look up the profile ID under `model_versions` for the expected model version. Earlier SQLi/XSS state files show one shared `model_version`. Keep the route in monitor mode until the evidence supports blocking.

Show the owner the one finding and route this gate would protect, the pilot hash, the outage choice, and the expiry. `deny` returns HTTP 503 for a request on that active gate that the detector would normally score. `forward` lets it through. The approval is single-use and expires within ten minutes. Use the [gate approval fields](docs/approval-records.md#gate-activation). For the `ddos` profile, require signed confirmation that the collector and cap were verified. Ask the owner to approve `forward` for outages.

After approval, run `rollout enable` with the approval file, signed pilot, detached signature, and local key path. Confirm the intended gate is active. Record its expiry, approval hash, and the `monitor` command to suspend it.

## 5. Verify the deployed fix and retire the gate

Review the fix with the owner and obtain deployment approval. Record the fixed image ID and its Git commit from the OCI image label. Agree on when to suspend the gate, then run `rollout monitor PROFILE` before the independent verifier runs the same security test and ordinary-use control against that image. Save `suspended_at` and the original `approval_sha256`. Repeating `monitor` starts a new retest window.

Ask the verifier for `retest.json`, its detached signature, and the release evidence hash. Use the [retirement fields](docs/approval-records.md#gate-retirement). Replace the origin during the approved deployment window and use the agreed fallback. Run `rollout reconcile` and compare the observed image ID and commit with the signed result. When both match, run `rollout retire PROFILE` and check that `rollout status` reports `retired` for that finding.

Report which findings closed, which remain open, and the exact item needed for the next decision. Reconcile every replacement or rollback before restoring ingress. Use `rollback` to remove files the lab installer added. For live traffic, use the [fallback in the runbook](docs/live-rollout.md#retest-deploy-and-retire-one-finding).
