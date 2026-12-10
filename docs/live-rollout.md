# Live IDS and temporary gates

Use this profile after completing the [isolated app checks](../README.md#install-and-verify). It adds a loopback HTTP proxy on the same Docker host as your existing TLS ingress. The first supported topology is one Compose app container, one dedicated internal origin bridge, and one shared SQL injection and XSS detector. Each monitored route is an exact GET path with one owner-approved query field. Other requests keep their original method, URI, and body and go straight to the app.

For an agent-led setup, follow the [agent walkthrough](../AGENTS.md). The [approval record reference](approval-records.md) contains copyable JSON for gate activation and retirement.

## Prepare the origin and approve routing

1. Keep the app on its normal dependency networks. Connect its app service to a dedicated Docker bridge created with `docker network create --internal purpleteam-origin`. Add it as an external network in the app's Compose configuration and assign the app service the alias `purple-origin`. Remove app port publication from the approved deployment configuration. Keep TLS and the external hostname on the existing ingress.
2. Build the app from its reviewed commit with the OCI image label `org.opencontainers.image.revision` set to the full Git commit. Record the exact image ID approved for release. Identify the stable Compose container name and the existing ordinary health route. The installer verifies that the origin is running on the approved bridge, that its alias is unique there, and that its container publishes no ports. Verify all other origin access paths in the actual deployment.
3. Have the independent verifier generate a random key of at least 32 bytes. Provision the same key privately to the verifier and the operator. Record its SHA-256 in the routing configuration. Store the key and evidence outside the clone and outside the proxy's mounted state directory.

If the ingress currently uses the app's published port, agree on a fallback that still works after that port is removed, or schedule an owner-approved interruption. The app must be running without published ports before `rollout configure` will accept it.

Create a routing record such as `routing.json`. Substitute the app's actual identity and owner-reviewed route.

```json
{
  "app_id": "my-app",
  "origin_container": "myapp-web-1",
  "origin_network": "purpleteam-origin",
  "origin_port": 3000,
  "evidence_key_sha256": "<SHA-256 of the trusted verifier key>",
  "routes": [
    {"id": "product-search", "path": "/search", "field": "q", "category": "sqli", "max_bytes": 256}
  ]
}
```

From the kit root on the Docker host, give the owner the configuration and its SHA-256 for review. Keep the state directory on the Docker host with operator-only write access and read access for the NGINX worker. Use a protected directory outside the repositories.

```bash
kit="$PWD"
state="/opt/purpleteam/my-app"
mkdir -p "$state"
rollout() { python -B "$kit/scripts/live_rollout.py" --state-dir "$state" "$@"; }
rollout configure --config /path/to/routing.json \
  --owner owner-id --approved-sha256 APPROVED_ROUTING_SHA256

docker build --no-cache --platform linux/amd64 -t purpleteam-live:local "$kit"
export PURPLE_TEAM_LIVE_IMAGE="$(docker image inspect --format '{{.Id}}' purpleteam-live:local)"
export PURPLE_LIVE_STATE_DIR="$state"
export PURPLE_APP_ID=my-app PURPLE_ORIGIN_NETWORK=purpleteam-origin PURPLE_ORIGIN_PORT=3000
export PURPLE_INGRESS_PORT=8090
live() { docker compose -p my-app-purple -f "$kit/lab/live/compose.yaml" "$@"; }
live config --quiet
live build --no-cache proxy
live up -d --wait
curl --fail --silent http://127.0.0.1:8090/health
```

Use the same values as in the approved record. The two source builds apply current Alpine upgrades on top of their pinned bases. Record and scan the exact built images before the pilot. Connect the existing TLS ingress to the loopback proxy only after checking health, route boundaries, and rollback approval. Configure the ingress to set the approved app host and overwrite client-supplied forwarding headers. Check the baseline and then monitor ordinary authorized traffic in the agreed pilot window. Record workload and counts, latency and HTTP error budgets, benign false alerts, and time to restore the prior route. Live approval belongs to the app owner.

The proxy logs redacted route-profile IDs, findings, outcomes, latency and HTTP status. The detector records model version and classification. Use `live logs proxy detector` to review decisions. List or manage detector incidents with the existing operator commands. For example, run `live exec detector python -B /app/lab/protection/ids.py list`, or replace `list` with `acknowledge`, `investigate`, `document`, or `close` followed by the incident ID. The scoring network and origin are separate. Readiness and evidence for your app come from your approved pilot.

## Approve one temporary gate

Collect independent labeled evidence for the exact deployed image, route, input semantics, and model. Record precision, recall, benign false positives and uncertainty against the owner's agreed budgets. The trusted verifier signs the pilot record after reviewing the measurement report and the open finding. Keep the gate in monitor mode while any of that evidence is missing.

Records use UTF-8 JSON. Sign the exact file bytes using HMAC-SHA256 with the key approved by digest in the routing record. The detached signature file contains the lowercase hex HMAC. Evidence timestamps are UTC Unix seconds. Both evidence types include `app_id`, `policy_sha256` (the approved routing file digest), `model_version`, the live Docker `image_id`, its `revision`, `issued_at`, `finding_id`, `profile_id`, and a stable `test_id`. See current identities with `rollout status`.

The independent verifier can use the command below after producing and reviewing either record. Keep the signing key on the verifier and authorized operator systems.

```bash
python - /path/to/evidence.json /path/to/trusted-verifier.key /path/to/evidence.sig <<'PY'
from pathlib import Path
import hmac
import sys

record, key, signature = map(Path, sys.argv[1:])
signature.write_text(hmac.digest(key.read_bytes(), record.read_bytes(), "sha256").hex(), encoding="ascii")
PY
```

For activation, the signed pilot record adds `kind` set to `pilot`, `finding_state` set to `open`, the verified booleans `ordinary_traffic_pilot_passed`, `route_labels_reviewed`, and `eligibility_passed`, and the SHA-256 of the reviewed measurements in `measurements_sha256`. Record the owner's separate approval in a JSON file with the same `finding_id`, `profile_id`, and `test_id`, the exact `pilot_sha256`, the owner's ID in `approved_by`, `outage` set to `deny` or `forward`, and `expires_at` no more than 600 seconds ahead.

```bash
rollout enable --approval /path/to/approval.json --evidence /path/to/pilot.json \
  --signature /path/to/pilot.sig --key /path/to/trusted-verifier.key
```

A flagged, eligible request on that exact profile can receive HTTP 403 only during the approval window. Missing, repeated and oversized field values are outside the scoring scope and forward. Detector outages forward traffic in monitoring. An active enrolled gate with `outage` set to `deny` returns HTTP 503 for a scorable request during an outage. Other traffic continues to forward. The proxy correlates its decision with the redacted detector event by request ID.

## Retest, deploy, and retire one finding

1. Run `rollout monitor product-search` for the finding's profile before the independent retest. Run the same defensive assertion and ordinary-use control on the exact fixed image with the gate disabled. Bind the regression to the same finding, profile and test identity. Record the eligible release, artifact identity, and health result.
2. During the approved deployment window, switch ingress to its approved fallback while replacing the app container. Keep the stable name, origin alias, and reviewed configuration. Run `rollout reconcile` and check the observed image and revision before routing traffic back. Retirement checks the running Docker image and the image's OCI source revision. Reconcile every app replacement, including rollbacks.
3. The independent verifier signs a retest record with `kind` set to `retest`, the same finding, profile, test and `approval_sha256`, and the fixed image identity observed by Docker. Include `tested_at`, `release_evidence_sha256`, and the verified booleans `passed`, `independent_of_gate`, `ordinary_control_passed`, and `health_passed`. The test timestamp must be after the gate was switched to monitoring. An unchanged revision, missing result, or earlier retest keeps the finding open.

```bash
rollout retire product-search --evidence /path/to/retest.json \
  --signature /path/to/retest.sig --key /path/to/trusted-verifier.key
rollout status
```

Retirement applies to that finding only. Deployment reconciliation returns gates approved for a different image to monitoring until qualified again. Rolling back to the original affected image invalidates the retirement record and restores its unexpired original approval. An expired approval stays in monitoring. Use `rollout monitor PROFILE` for immediate suspension, or restore the approved prior ingress route and verify health if the proxy itself fails. Stop the added services with `live down` after restoring routing. This retains incident storage and the control state.

This profile was rehearsed with a disposable app and ordinary traffic. The capstone's Phase 5 exit still requires an independent operator and the owner's approved production observation window. [NGINX JavaScript module reference](https://nginx.org/en/docs/http/ngx_http_js_module.html)
