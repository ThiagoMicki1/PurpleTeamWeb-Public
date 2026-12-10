# PurpleTeamWeb agent workflow

Walk the owner through the stages below in order. Use their app checkout as the target and a separate checkout of PurpleTeamWeb as the kit. Discover what you can from approved local files. At each handoff, ask for the missing inputs or exact decision for that stage. Show the target, evidence, proposed change, and rollback before asking for approval. Keep evidence and approval files outside the repositories, except for installer inputs that explicitly belong inside the app checkout.

Use the [install commands](README.md#install-and-verify), [live runbook](docs/live-rollout.md), and [approval record reference](docs/approval-records.md). An approved install plan covers the isolated lab. Origin changes, ingress cutover, each gate, and deployment of the fix have their own owner decisions. Ask for paths to local credentials or evidence files when needed. Keep keys, request bodies, query values, and credentials out of chat and reports.

## 1. Start from a fresh clone

**Ask for** the app checkout path, which Compose file to use, and whether the app is live, prelaunch, or of unknown status. Confirm the owner has a disposable configuration and test data. Use the app repository's build instructions or an owner-approved image available to Docker.

**Do** the kit setup in the install guide. Verify Git, Python 3.12, Docker Compose v2, and Docker Engine 28 or later with Linux containers. Record the kit and app commits. From the app Git root, run `inspect` with the selected Compose path and status. Show the discovered service, internal port, ordinary health path, and gaps. Ask the owner to confirm those values when discovery is ambiguous. Continue with the local workflow while launch status is unknown.

## 2. Review the app and verify the isolated install

**Ask for** the in-scope routes or controls, the expected behavior, and the app's existing defensive test service or test command if it has one. For field-level lab IDS, ask for the reviewed OpenAPI file or route manifest and the exact field the owner approves for scoring.

**Do** a read-only review of the authorized source, dependencies, and Compose configuration. For an initial local source scan, run the bundled Semgrep rules from the app checkout if Semgrep is installed. Treat scanner matches and detector decisions as leads.

```sh
semgrep scan --metrics=off --config "$kit/scripts/security_assessment_rules.yml" .
```

For field-level lab IDS, run `discover-inputs` on the reviewed document and show the proposed method, route, field, input type, detector and byte limit. Use `approve-inputs` to produce the runtime configuration after the owner confirms those exact choices, then pass it to `plan --ids-input-profiles`. Follow the [field approval reference](docs/approval-records.md#optional-lab-field-approval).

**Ask for approval** of the exact installer plan. Run `plan`, show its diff, digest, scope, supported checks, and gaps, and obtain the owner's name and decision. Record that approval and run `apply`. Run `verify` and, when configured, `verify --ids`. If the plan changes, regenerate it and obtain approval for the new digest. Offer the generated security CI where the app profile supports it.

**Record** each confirmed finding's ID, app revision, source location, affected control, stable test ID, defensive assertion, and ordinary-use control. A finding needs reviewed source evidence and an app-owned assertion. Use only the approved isolated app and disposable data for runtime verification. Present app code or test changes to the owner as their own diff for approval.

## 3. Set up and pilot live IDS

**Ask for** the actual Docker host, stable app container name and internal port, running image ID and full source revision, existing TLS ingress and hostname, ordinary health path, and prior ingress target for rollback. Ask who can operate the ingress and who independently verifies the evidence. The verifier and authorized operator provision a shared signing key privately. You need its digest for routing configuration and a local key path for commands that verify evidence.

**Agree with the owner** on the pilot window, ordinary traffic scope, baseline, latency and error budgets, false-alert criteria, and rollback limit. Ask which exact GET path, query field, byte limit, and SQL injection or XSS category to enroll. Explain the [live profile's limits](docs/support-matrix.md) before proposing a cutover.

**Present two decisions.** First show the origin and proxy changes, `routing.json`, its exact SHA-256, and the expected running image. Obtain approval to prepare the origin and start the loopback proxy. If the current ingress depends on the app's published port, the owner must approve a working fallback or a maintenance window before removing that port. Then verify health and origin isolation, and ask for a separate decision to switch the existing ingress during the agreed pilot window.

**Verify** the owner-approved pilot with ordinary traffic and existing health telemetry. Record latency, errors, benign alerts, the monitored route and field, and restoration time. If the target or pilot data is unavailable, report the gap and keep the workflow at the last verified monitoring stage.

## 4. Approve one temporary gate

**Ask for** the open finding ID, its profile and stable test ID, and the signed pilot and eligibility record for the exact running image, approved route and shared model. The independent verifier supplies the underlying labeled measurements, their digest, and the detached signature. Use `rollout status` to compare the image, revision, policy hash, and model version. Missing or insufficient eligibility evidence keeps the route in monitor mode.

**Ask the owner to approve** this finding and profile, the pilot digest, the outage behavior, and the expiry. Show what `deny` means for a scorable request during detector outage and what `forward` preserves. The approval expires within ten minutes and is single-use. Use the [required files and fields](docs/approval-records.md#gate-activation). Run `rollout enable` with the owner approval, signed pilot, detached signature, and local key path. Confirm that the expected gate is active and record the expiry and the `monitor` rollback command.

## 5. Fix, deploy, and retire that finding

**Ask for** the reviewed fix and deployment approval, the fixed image ID and OCI revision, and the independent verifier's access to the same defensive test and ordinary-use control. Show the affected profile and get agreement on when to suspend its gate. Run `rollout monitor PROFILE` before the verifier retests. Record `suspended_at` and retain the original `approval_sha256`. Repeating `monitor` resets the timestamp used to qualify the retest.

**Have the verifier** run the same test and control against the exact fixed image with the gate disabled. Ask for `retest.json`, its detached signature, and the release evidence digest. Use the [retirement record reference](docs/approval-records.md#gate-retirement). With the owner's approved deployment and fallback, confirm the replacement origin, run `rollout reconcile`, and compare the observed image and revision with the signed result. Run `rollout retire PROFILE` only once those identities match. Use `rollout status` to confirm that finding is `retired` and record the fixed revision, image, and retest digest.

**Close the handoff** with the verified outcome, open findings, and exact missing input or approval for any pending stage. Reconcile every replacement or rollback before restoring approved ingress routing. Use `rollback` for installer-managed lab files and the [live runbook's fallback](docs/live-rollout.md#retest-deploy-and-retire-one-finding) for live routing.
