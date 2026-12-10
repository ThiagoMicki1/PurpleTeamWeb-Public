# PurpleTeamWeb

PurpleTeamWeb helps you review your own Docker Compose app in an isolated lab, then monitor selected routes behind your existing HTTPS entry point. A *gate* is a temporary control the app owner approves for a confirmed finding. The kit checks the deployed fix before retiring the gate.

## Start with a coding agent

Give the agent the path to your app and this repository. Use this prompt to work through the setup together.

> Set up PurpleTeamWeb for my app at `<path to my app>`. Clone the kit beside my app and follow `AGENTS.md`. Help me set up secure CI and configure all five gate types where my app supports them. At each step, show what you verified and ask for the specific information or approval you still need.

[Agent walkthrough](AGENTS.md)

## Install and verify

Use Git, Python 3.12, Docker Compose v2, and Docker Engine 28 or later with Linux containers. The detector builds for Linux x86-64. Run the setup commands in Bash and clone the kit beside your app checkout.

```bash
git clone https://github.com/ThiagoMicki1/PurpleTeamWeb-Public.git
kit="$(cd PurpleTeamWeb-Public && pwd)"
```

If you have already cloned the kit, keep using that checkout for the build and install commands. [Build the lab runtime](docs/local-setup.md#get-the-installer-and-runtime)

## Set up secure CI

Run your app's defensive tests, source and secret scans, and isolated Compose checks on pull requests. Use the managed installer when discovery produces an installable plan. You can also adapt the checks to your app's test command and existing workflow.

- **Provide** the GitHub repository, default branch, build and test commands, isolated Compose files, and someone who can edit repository rules.
- **Approve** the workflow changes, test and scan scope, and the check that should block merging.
- **Configure in GitHub** which Actions may run and require the aggregate check on the protected branches. Verify it on a pull request before relying on it.

[Secure CI commands and GitHub checklist](docs/secure-ci.md)

## What works today

| Gate type | Where it applies |
| --- | --- |
| SQL injection, cross-site scripting (XSS), command injection, and path traversal | One approved query field on an exact `GET` route. Choose one of these detectors per route. To configure all four, enroll four distinct routes with relevant inputs. |
| DDoS | One exact path across HTTP methods. The proxy limits requests only while the gate has a current approval and a fresh signed flow alert. |

For DDoS, the bundled collector uses a native Linux Docker host, the app's dedicated IPv4 ingress address, and the interface that receives that traffic. Shared ingress, IPv6-only setups, and Docker Desktop need an external signed feed. The gate limits requests that reach the proxy. Network saturation upstream needs provider-level protection. [DDoS setup](docs/live-ddos.md)

## Setup and approval checklist

| Step | What you provide | What you approve |
| --- | --- | --- |
| 1. Review your app in the lab | App checkout, Compose file, image or build instructions, launch status, disposable settings and data, and your usual defensive tests and healthy responses | The app scope, the exact install plan and file changes, and any optional lab input profiles |
| 2. Prepare live monitoring | Docker host, running container and port, image ID and Git revision, HTTPS hostname and entry point, health path, fallback, independent verifier and key hash, and actual values for the HTTP and DDoS profiles | The routing file's SHA-256, origin and proxy changes, and a fallback or maintenance window if changing the origin interrupts traffic |
| 3. Set up telemetry and pilot | For DDoS, the collector interface and dedicated IPv4 address or trusted external feed, a separate telemetry key, and a request cap based on measured app capacity. For every profile, ordinary traffic, labeled evidence, and the verifier's signed results | The collector's host-network access and packet-capture permission if you use it. Approve the ingress switch and pilot scope, duration, and acceptable effects on ordinary traffic. |
| 4. Enable one gate at a time | One confirmed open finding, its profile and defensive test IDs, the signed `pilot.json` and signature, and the report it refers to | A separate approval for that finding, including the exact pilot hash, outage behavior, and an expiry up to ten minutes away. DDoS uses `forward` if telemetry is unavailable. |
| 5. Verify the fix and retire | The fixed image ID and Git revision, reviewed release evidence, and the verifier's signed retest covering the defensive, ordinary-use, and health checks with the gate suspended | The suspension and deployment window, including the fallback. Reconcile the running image before retiring the gate. |

Start with the [isolated lab](docs/local-setup.md#inspect-and-plan-for-your-own-app). Prepare one complete [live routing file](docs/live-rollout.md#prepare-the-origin-and-approve-routing), including the [DDoS profile and collector](docs/live-ddos.md#approve-and-start-monitoring), before approving its hash. Use the [approval record examples](docs/approval-records.md) to authorize individual gates, and follow the [retirement commands](docs/live-rollout.md#retest-deploy-and-retire-one-finding) after deploying a fix. Keep profiles in monitor mode while the evidence or approval is missing.

See the [support matrix](docs/support-matrix.md), [capstone evaluation](docs/evaluation.md), and [model sources and licenses](docs/artifact-rights.md). The project code and documentation use the [MIT License](LICENSE).
