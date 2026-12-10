# Guide the app owner through PurpleTeamWeb

Work from the owner's app checkout and keep the PurpleTeamWeb checkout separate. At each step, show the exact scope and change, what you verified, how to undo the change, and what the owner needs to provide or approve next. Record the approval before taking the corresponding action. Lab approval covers the lab. Live routing, the pilot, each temporary gate, and deployment of a fix each need their own approval.

Keep keys, evidence, and approval records outside both repositories unless the installer calls for a file inside the app checkout. Ask for local file paths and hashes. Keep keys and raw request values out of chat and reports. Use the owner's actual records, and leave unverified results open.

## 1. Clone, inspect, and plan the lab

- [ ] **Get from the owner:** The app checkout, Compose file, status (`live`, `prelaunch`, or `unknown`), image or build instructions, disposable settings and data, relevant routes, and the existing defensive test command and expected ordinary behavior.
- [ ] **Verify:** Locate or clone the kit beside the app. Check Git, Python 3.12, Docker Compose v2, and Docker Engine 28 or later running Linux containers. The detector builds for Linux x86-64. Record both Git revisions and the lab detector image ID. Run `inspect` from the app checkout. Confirm the service, internal port, and health path where inspection leaves a gap. [Clone and inspect commands](docs/local-setup.md)
- [ ] **Show for approval:** Present `install-plan.json`, its `proposal_digest`, exact file scope and diff, discovered checks, and remaining gaps. Get the owner's name and approval for that exact plan. If they want field-level lab monitoring, get their reviewed OpenAPI file or route list, run `discover-inputs`, and get field approval before running `approve-inputs` and adding its output to the plan. Ask for approval of the new digest if the plan changes. [Lab approval records](docs/approval-records.md#isolated-install-approval) · [Optional field approval](docs/approval-records.md#optional-lab-field-approval)
- [ ] **Apply and verify:** Use `apply`, then `verify` and `status`. If the plan includes monitoring, run `verify --ids`. Use disposable data. Record health and readiness, and keep the installer's `rollback` command with the approval. Follow the secure CI checklist when the owner asks to add repository checks. [Install and verify commands](docs/local-setup.md#approve-and-apply)

## Set up secure CI when requested

- [ ] **Get from the owner:** The GitHub repository and default branch, existing workflows, Dockerfile and isolated Compose files, build and defensive test commands, dependencies and scan scope, and who approves workflow changes and administers GitHub rules. Ask which branches and checks they want to protect.
- [ ] **Review and get approval:** Preview the CI proposal and show the exact workflow and policy diff, digest, scope, and gaps. If discovery reports a layout or file conflict, adapt the checks to the app's test command and existing workflow, then show that diff for approval. Use read-only pull request permissions and disposable settings and data.
- [ ] **Configure GitHub with the owner:** Review the allowed Actions, runners, read-only workflow permissions, and exact status check name from a pull request. Have the admin approve the required check, target branches, reviewer rules, and bypasses before changing repository settings.
- [ ] **Verify and report:** Check that the workflow runs the app tests, source and secret scans, isolated Compose validation, and the aggregate check. Verify that a failing or pending check blocks a trial pull request and a passing run clears the requirement. Verify `merge_group` if the app uses a merge queue. Record the workflow, check name, branch rules, and result. [CI commands and GitHub settings](docs/secure-ci.md)

## 2. Confirm findings and choose the five profiles

- [ ] **Get from the owner:** The app behavior each route should protect, normal requests that should continue to work, and the relevant source, configuration, and app-owned defensive tests.
- [ ] **Verify in the lab:** Review the approved source and dependencies. Run the app's defensive tests, and use Semgrep for a local source review if it is installed. A scanner match or detector alert is a lead. Confirm each finding using source or configuration evidence and an app-owned test. Record its finding ID, source location or affected control, stable test ID, expected security result, ordinary-use control, and app revision. Show any proposed source or test changes as a separate diff.

  ```sh
  semgrep scan --metrics=off --config "$kit/scripts/security_assessment_rules.yml" .
  ```

- [ ] **Review enrollment with the owner:** For each HTTP profile, choose a unique lowercase ID, one exact `GET` path, one query field, a byte limit, and one category from `sqli`, `xss`, `os_command_injection`, and `path_traversal`. Use distinct paths to enroll all four. For the `ddos` profile, choose one exact path, the service ID, and an aggregate requests-per-second cap informed by measured capacity. Keep health checks on a separate path. An eligible profile can stay in monitor mode while its finding or pilot evidence is pending. [Routing example](docs/live-rollout.md#prepare-the-origin-and-approve-routing) · [DDoS profile](docs/live-ddos.md#approve-and-start-monitoring)

## 3. Prepare the live origin and telemetry

- [ ] **Get from the owner:** Docker host, stable app container name and internal port, running image ID and full Git revision, HTTPS entry point and hostname, health path, operator ID, and fallback. Confirm who can change the ingress and who will independently verify the results. Put the SHA-256 digest of the verifier's key in `routing.json`. The verifier and authorized operator keep the key private.
- [ ] **Get the DDoS inputs:** Confirm the separate telemetry key's digest. For the bundled collector, confirm the native Linux Docker host, ingress interface, and app's dedicated IPv4 destination as seen on that interface. Use an external trusted feed for shared ingress, IPv6-only setups, or Docker Desktop. Confirm that the endpoint measurements support limiting the intended path. Keep upstream protection for network saturation. [Collector inputs and permissions](docs/live-ddos.md#what-you-need-to-provide)
- [ ] **Show for approval:** Present the complete `routing.json` with the eligible HTTP entries and the DDoS object when supported, its exact SHA-256, the origin and proxy changes, image identity, and fallback. Get approval to prepare the origin and start the loopback services. Get explicit approval for the collector's host networking and `NET_RAW` capability before starting it. If removing the origin's published port would disrupt the existing route, get approval for a working fallback or a maintenance window first.
- [ ] **Configure and verify:** Use the live runbook to isolate the origin and run `rollout configure` once with the complete file. For DDoS, use the receiver Compose file and add the collector Compose file when using the bundled collector. Check `rollout status` for the expected revision, image ID, and model version for every enrolled profile. Check origin isolation, proxy and app health, and the fallback before requesting a live ingress switch. When the collector can see ordinary traffic, check for an accepted signed window in `live logs collector flow`. [Origin and proxy commands](docs/live-rollout.md#prepare-the-origin-and-approve-routing) · [DDoS Compose commands](docs/live-ddos.md#approve-and-start-monitoring)

## 4. Switch ingress and run the pilot in monitor mode

- [ ] **Agree what to measure:** Ask for the approved traffic scope, pilot window, baseline, latency and error budgets, acceptable false-alert rate, and time allowed to restore the previous route. For DDoS, include the source of the labeled flow measurements and the evidence for the proposed cap.
- [ ] **Get a separate approval:** Show the exact ingress change, pilot scope, and fallback. Get approval for the cutover and pilot before sending live traffic through the proxy.
- [ ] **Verify and record:** Record the ordinary traffic and health checks, latency, errors, alerts on benign traffic, and time to restore the route. Have the independent verifier review the labeled route evidence, including precision, recall, and uncertainty as applicable, against the agreed budgets. For DDoS, have the verifier check the collector scope and cap before signing. Keep the profile in monitor mode when the evidence is incomplete. [Pilot and verifier records](docs/approval-records.md#gate-activation)

## 5. Enable each eligible gate

- [ ] **Get from the verifier:** The signed `pilot.json`, its detached signature, and the reviewed measurements report and its hash. Match the open finding, profile and stable test IDs, routing hash, running image and revision, and the profile's model version in `rollout status`. For `ddos`, require verified `telemetry_verified` and `rate_limit_verified` fields.
- [ ] **Show for approval:** For each finding, show the exact pilot hash, the route and effect of blocking, the outage behavior, the suspension command, and an expiry at most ten minutes away. The owner provides a separate, single-use `approval.json`. For HTTP gates, `deny` returns HTTP 503 on the requests that would be scored during an outage, and `forward` sends them through. DDoS uses `forward` and limits traffic only while the signed alert is fresh.
- [ ] **Enable and verify:** Run `rollout enable` with the approval, signed pilot, detached signature, and local verifier key path. Check the intended gate in `rollout status` and record the expiry, `approval_sha256`, and `rollout monitor PROFILE` suspension command. Repeat only for eligible findings with their own approvals. [Activation commands](docs/live-rollout.md#approve-one-temporary-gate)

## 6. Verify the deployed fix and retire a gate

- [ ] **Get from the owner:** The reviewed fix, the fixed image ID and its Git revision, the planned deployment window and fallback, and approval for the suspension and deployment.
- [ ] **Suspend and retest:** Run `rollout monitor PROFILE` before the independent verifier runs the same defensive test, ordinary-use control, and health check on the exact fixed image. Record `suspended_at` and the original `approval_sha256`. Repeating `monitor` starts a new retest window. Get the verifier's signed `retest.json`, detached signature, and reviewed release evidence hash. [Retest record](docs/approval-records.md#gate-retirement)
- [ ] **Deploy, reconcile, and retire:** Use the agreed fallback during replacement. Run `rollout reconcile` and confirm the observed image ID and source revision match the signed retest. Run `rollout retire PROFILE` with the signed record and check `rollout status` for `retired` on that finding. Reconcile each replacement or rollback before restoring ingress. [Deployment and retirement commands](docs/live-rollout.md#retest-deploy-and-retire-one-finding)

Report the last verified stage, which profiles remain in monitor mode, which gates are active or retired, and the exact missing item for each decision still open.
