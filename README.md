# PurpleTeamWeb

Use PurpleTeamWeb to run defensive checks on your own Docker Compose app. It inspects your checkout, proposes changes for your approval, and verifies your app and a monitor-only HTTP detector in an isolated lab. The kit builds its detector from source and bundled frozen models.

See the [capstone evaluation](docs/evaluation.md), [support matrix](docs/support-matrix.md), and [MIT License](LICENSE).

## Install and verify

Use Git, Python 3.12, Docker Compose v2, and Docker Engine 28 or later in Linux-container mode. The detector builds for Linux x86-64. The examples use Bash. Cloning and building require internet access.

### Get the installer and runtime

```bash
git clone https://github.com/ThiagoMicki1/PurpleTeamWeb-Public.git
kit="$PWD/PurpleTeamWeb-Public"
python -m pip install -r "$kit/requirements-ci.txt"
docker build --platform linux/amd64 -t purpleteamweb-http:local "$kit"
export PURPLE_TEAM_LOCAL_HTTP_IMAGE_ID="$(docker image inspect --format '{{.Id}}' purpleteamweb-http:local)"
```

Clone the kit separately from your app. Keep `PURPLE_TEAM_LOCAL_HTTP_IMAGE_ID` set in the same shell during planning, application, and verification. The lab uses that exact local image. This path requires no GitHub account or registry credentials.

### Inspect and plan for your own app

Use a committed app checkout and a Compose file that references an app image available to your Docker engine. Prepare disposable configuration and test data for the isolated lab. The `--status` value describes your app's deployment state. Choose `live`, `prelaunch`, or `unknown`. If discovery needs input, pass the confirmed `--service`, `--port`, and `--health` values.

```bash
cd "/path/to/your-app"
compose=compose.yaml
status=prelaunch
installer="$kit/scripts/onboard_compose.py"
review="$(mktemp -d)"
python -B "$installer" inspect --compose "$compose" --status "$status"
python -B "$installer" plan --compose "$compose" --status "$status" --output "$review/install-plan.json"
python -m json.tool "$review/install-plan.json"
```

### Include monitoring in the plan

The plan above covers the isolated app checks. To include fixed-path monitoring, choose an ordinary route your app serves and regenerate the plan before approving it. Replace `/health` with your route. Fixed-path monitoring uses the path as its signal. To monitor a reviewed query or body field, use `--ids-input-profiles` with an approved configuration instead. The environment setting below preserves the HTTP route in Git Bash on Windows.

```bash
MSYS2_ARG_CONV_EXCL='--ids-route=' python -B "$installer" plan \
  --compose "$compose" --status "$status" --ids-route=/health --output "$review/install-plan.json"
python -m json.tool "$review/install-plan.json"
```

### Approve and apply

Review `profile`, `support`, `gaps`, `diff_preview`, and `approval_scope` in the plan. If `installable` is true and you approve the displayed changes, run the following from the same checkout. Replace `Your Name` with the owner's name. Apply requires approval for this exact plan within 24 hours.

```bash
python - "$review/install-plan.json" "$review/install-approval.json" "Your Name" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

plan = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if not plan["installable"]:
    raise SystemExit("Resolve the gaps in the install plan first.")
target = plan["target"]
approval = {
    "schema_version": "purpleteam-owner-approval/v1",
    "decision": "approve",
    "approved_by": sys.argv[3],
    "approved_at_utc": datetime.now(timezone.utc).isoformat(),
    "repository_id": target["repository_id"],
    "target_root": target["root"],
    "base_revision": target["base_revision"],
    "proposal_digest": plan["proposal_digest"],
    "scope": plan["approval_scope"],
    "simulation": False,
}
Path(sys.argv[2]).write_text(json.dumps(approval, indent=2), encoding="utf-8")
PY
python -B "$installer" apply --plan "$review/install-plan.json" \
  --approval "$review/install-approval.json"
python -B "$installer" verify
python -B "$installer" status
```

If your plan includes IDS, run the IDS check and look for monitoring readiness `ready`. Expect `status` to report `healthy`. Verification runs the isolated lab against your app image with disposable configuration.

```bash
python -B "$installer" verify --ids
```

To remove the files created by the installer, run the following commands.

```bash
python -B "$installer" rollback
python -B "$installer" status
```

After rollback, expect `not_installed`.

## Optional Express practice app

Use the included fixture if you want to try the workflow before running it on your own checkout. After setting up the kit, create a disposable app checkout and plan with the fixture's reviewed input profiles.

```bash
app="$(mktemp -d)"
cp -R "$kit/tests/compose-onboarding/express/." "$app/"
cp "$kit/tests/compose-onboarding/shared/form-search-profiles.json" "$app/input-profiles.json"
docker build --platform linux/amd64 -t purple-onboarding-express:local "$app"
git -C "$app" init --initial-branch=main
git -C "$app" add .
git -C "$app" -c user.name=PurpleTeamWeb -c user.email=fixture@example.invalid \
  commit -m "Add disposable Express fixture"
cd "$app"

installer="$kit/scripts/onboard_compose.py"
review="$(mktemp -d)"
python -B "$installer" inspect --compose compose.yaml --status prelaunch
python -B "$installer" plan --compose compose.yaml --status prelaunch \
  --service web --defensive-service defensive --ids-input-profiles input-profiles.json \
  --output "$review/install-plan.json"
python -m json.tool "$review/install-plan.json"
```

Continue to [approve and apply](#approve-and-apply).

## Verified scope

See [the support matrix](docs/support-matrix.md) for model limits and [the artifact rights record](docs/artifact-rights.md) for redistribution terms. Every selectable runtime model stays in monitor mode. The HTTP packages support shared or separate SQLi/XSS bundles and the CMDi/path extension; the flow package contains the synthetic DDoS attempt-02 bundle. No live blocking, network collector, login-abuse model, port-scan model, or LFI claim is included.

Pull requests verify the frozen catalog and run defensive regressions, a dependency audit, and redacted source and secrets checks.
