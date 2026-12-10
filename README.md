# PurpleTeamWeb

PurpleTeamWeb inspects a reviewed Docker Compose application, proposes a revision-bound installation, and verifies the app and a monitor-only HTTP detector in an isolated lab. The public kit builds its detector from source and bundled frozen models.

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

Keep `PURPLE_TEAM_LOCAL_HTTP_IMAGE_ID` set in the same shell during planning, application, and verification. The lab uses that exact local image. This path requires no GitHub account or registry credentials.

### Try it on the included Express app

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

### Use your own application

Start from the Git root of a reviewed, image-based Compose app with a committed revision and disposable configuration. Set `--status` to its deployment state. If discovery needs input, pass the owner-confirmed `--service`, `--port`, and `--health` values. Use `--ids-input-profiles` to select reviewed HTTP fields or `--ids-route` for fixed-path monitoring. Without an IDS option, the plan covers the isolated app checks.

```bash
installer="$kit/scripts/onboard_compose.py"
review="$(mktemp -d)"
python -B "$installer" inspect --compose compose.yaml --status prelaunch
python -B "$installer" plan --compose compose.yaml --status prelaunch \
  --output "$review/install-plan.json"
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

If you used the Express fixture or configured IDS in your own plan, run the IDS check and look for monitoring readiness `ready`. Expect `status` to report `healthy`.

```bash
python -B "$installer" verify --ids
```

To remove the files created by the installer, run the following commands.

```bash
python -B "$installer" rollback
python -B "$installer" status
```

After rollback, expect `not_installed`.

## Verified scope

See [the support matrix](docs/support-matrix.md) for model limits and [the artifact rights record](docs/artifact-rights.md) for redistribution terms. Every selectable runtime model stays in monitor mode. The HTTP packages support shared or separate SQLi/XSS bundles and the CMDi/path extension; the flow package contains the synthetic DDoS attempt-02 bundle. No live blocking, network collector, login-abuse model, port-scan model, or LFI claim is included.

Pull requests verify the frozen catalog and run defensive regressions, a dependency audit, and redacted source and secrets checks.
