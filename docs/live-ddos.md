# Set up the live DDoS gate

The DDoS gate limits the total HTTP requests reaching one exact app path. It returns HTTP 429 above the approved rate when a fresh flow alert and an active owner approval are both present. This protects work done by the app. Traffic that saturates the network before reaching this proxy still needs upstream protection from the hosting or network provider.

## What you need to provide

- The Docker host, running app image and Git revision, HTTPS entry point, origin details, and fallback from the [live setup guide](live-rollout.md).
- The app service ID and one exact path to protect. Choose a requests-per-second limit from the app's measured capacity and ordinary peak traffic. Keep health checks on a different path. The limit covers all HTTP methods on that normalized path, including requests with query strings. It is shared across workers of a single proxy.
- A trusted collector or exporter that can produce the nine flow measurements below for that service. It must have enough visibility to measure the approved service and justify using its signal for the chosen path. A general host total or ordinary HTTP access log alone cannot supply that evidence.
- A separate random telemetry key of at least 32 bytes for the collector and receiver. Keep it outside the repositories and outside the routing state directory. Give the flow container's user with UID and GID `65532` read access to that file. Keep the verifier key separate and private.

## Approve and start monitoring

Follow the live setup guide to prepare the app origin. Before running `rollout configure`, add the following top-level `ddos` object to `routing.json`. Replace the example route, service ID, key digest, and rate with values the owner has reviewed. Leave `routes` as an empty list if you only want the DDoS gate.

```json
{
  "path": "/search",
  "service_id": "store-ingress-flow",
  "telemetry_key_sha256": "<SHA-256 of the telemetry key file>",
  "requests_per_second": 50
}
```

Approve the SHA-256 of the complete routing file. If you already have a live setup, keep its records and configure the new routing file in a new state directory. Review the fallback before switching traffic or changing the proxy stack.

Set the environment from the [live runbook](live-rollout.md#prepare-the-origin-and-approve-routing). Before starting the proxy, build the flow image and include the DDoS Compose file in the same project. Run this from the kit root in Bash.

```bash
docker build --platform linux/amd64 -f Dockerfile.flow -t purpleteam-flow:local .
export PURPLE_TEAM_FLOW_IMAGE="$(docker image inspect --format '{{.Id}}' purpleteam-flow:local)"
export PURPLE_DDOS_KEY_FILE=/absolute/path/to/telemetry.key
export PURPLE_DDOS_PORT=9001
live() {
  docker compose -p my-app-purple -f "$kit/lab/live/compose.yaml" \
    -f "$kit/lab/live/ddos.compose.yaml" "$@"
}
live up -d --build --wait
```

Give the flow container's user read access to `state.json` and access to traverse the state directory. The receiver listens on `127.0.0.1` on the Docker host. Run the collector's sender there or connect it through an authenticated private tunnel. Leave this listener off the public HTTPS ingress. The collector needs the approved app, service, path, routing hash, and image ID shown by `rollout status`. After an app deployment, reconcile and update the collector's image ID.

## Send signed flow summaries

Send one JSON object per ten-second window to `POST http://127.0.0.1:9001/flow-summary`. Set the following fields.

| Field | Value |
| --- | --- |
| `schema_version`, `environment`, `window_seconds` | `1`, `"live"`, and `10` |
| `app_id`, `service_id`, `route` | Approved app ID, flow service ID, and exact app path |
| `policy_sha256`, `image_id` | `config_sha256` and `observed.image_id` from `rollout status` |
| `window_id`, `issued_at` | A unique ID of 32 lowercase hex characters and an ISO 8601 UTC timestamp at window close |
| `summary` | Numeric fields listed below |

Supply packets and bytes per second in `packets_per_second` and `bytes_per_second`. Supply whole counts in `flows_per_window` and `distinct_source_count_bucket`. Map distinct sources to the collector's documented bucket in the supported range of 0 to 65,535. Supply fractions between zero and one in `syn_fraction`, `udp_fraction`, and `icmp_fraction`, plus `mean_flow_duration_ms` and `bytes_per_packet`. Include every field. Confirm units, aggregation, and scope with the verifier before assessing model performance. The bundled model was trained on synthetic flow summaries.

Sign the exact UTF-8 JSON bytes with HMAC-SHA256 using the telemetry key. Send the lowercase hex signature in the `X-Purple-Signature` header. The collector can use the following Python command to send a window it has already written to a local file.

```bash
python - /path/to/window.json "$PURPLE_DDOS_KEY_FILE" "$PURPLE_DDOS_PORT" <<'PY'
from pathlib import Path
from urllib.request import Request, urlopen
import hmac
import sys

body = Path(sys.argv[1]).read_bytes()
key = Path(sys.argv[2]).read_bytes()
request = Request(f"http://127.0.0.1:{int(sys.argv[3])}/flow-summary", data=body, headers={
    "Content-Type": "application/json",
    "X-Purple-Signature": hmac.digest(key, body, "sha256").hex(),
})
with urlopen(request, timeout=3) as response:
    print(f"Flow receiver returned HTTP {response.status}")
PY
```

Expect HTTP 204 for a valid window. The receiver rejects stale, future-dated, repeated or out-of-order windows. Keep clocks synchronized and send summaries promptly. Use `live logs flow proxy` to read decision and enforcement records without raw summaries.

## Approve, suspend, and retire

1. Get the owner's approval for the pilot window, route, collector, cap, health checks, acceptable effect on ordinary traffic, and fallback. Measure normal traffic first. The verifier reviews the labeled windows, alert reliability, and how the cap behaves on a disposable setup before signing the [pilot record](approval-records.md#gate-activation).
2. Use `ddos` as the `profile_id` and `model_versions.ddos` from `rollout status`. Include `telemetry_verified` and `rate_limit_verified` as `true` in the signed pilot record. The owner supplies the approval with `outage` set to `forward` and an expiry at most ten minutes away. Follow the [gate activation commands](live-rollout.md#approve-one-temporary-gate). If there is no fresh alert, traffic continues to flow.
3. Run `rollout monitor ddos` to suspend immediately. Benign, missing, or older-than-20-second telemetry stops rate limiting even if the approval is still active. The cap counts requests in fixed one-second windows, so bursts around a window boundary may exceed the cap over a rolling second.
4. After the app fix is ready, have the independent verifier check the fixed image with the gate suspended. Reconcile the deployed image, then use [the normal retirement steps](live-rollout.md#retest-deploy-and-retire-one-finding) with profile `ddos`.
