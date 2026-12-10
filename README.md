# PurpleTeamWeb

Use PurpleTeamWeb to run defensive checks on your own Docker Compose app. It inspects your checkout, proposes changes for your approval, and verifies your app and a monitor-only HTTP detector in an isolated lab. The kit builds its detector from source and bundled frozen models.

See the [capstone evaluation](docs/evaluation.md), [support matrix](docs/support-matrix.md), and [MIT License](LICENSE).

## Start with a coding agent

Give the agent the path to your app checkout and the [PurpleTeamWeb repository](https://github.com/ThiagoMicki1/PurpleTeamWeb-Public). You can start with this prompt.

> Use PurpleTeamWeb on my app at `<app checkout path>`. Clone the kit separately and follow `AGENTS.md` from the isolated review through live monitoring and eligible gate retirement. At each step, tell me what you verified and ask for the exact input or approval you need.

The [agent walkthrough](AGENTS.md) tells the agent when to ask for app details, deployment decisions, and independent evidence. Use the [approval record reference](docs/approval-records.md) for the required files and fields.

For an owner-approved deployment behind an existing TLS ingress, use the separate [live Compose runbook](docs/live-rollout.md). It covers monitor-only routing, approval-bound temporary blocking, and retirement after verifying the deployed fix.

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

## Verified scope

The clone includes the installer, offline model catalog, IDS runtime, defensive CI templates, the opt-in live profile, and isolated gate examples. The default app installer runs in monitor-only mode. See [the support matrix](docs/support-matrix.md) and [model provenance](docs/artifact-rights.md) for supported coverage.

Pull requests verify the frozen catalog and run defensive regressions, a dependency audit, and redacted source and secrets checks.
