# PurpleTeamWeb

PurpleTeamWeb helps you review the security of your own Docker Compose app. You start with an isolated copy, see the files the kit proposes adding, and decide what to approve. You can stop at the lab or continue to live monitoring behind your existing HTTPS entry point.

## Start with a coding agent

Give the agent the path to your app and a link to this repository. Use this prompt if you want it to guide the setup.

> Use PurpleTeamWeb on my app at `<path to my app>`. Clone the kit separately and follow `AGENTS.md`. Show me what you verified at each step, then ask for the information or approval you need to continue.

The [agent walkthrough](AGENTS.md) goes from the first checkout through gate retirement. The [owner and verifier records](docs/approval-records.md) show which files to prepare, who signs them, and where to get each value.

## Install and verify

Use Git, Python 3.12, Docker Compose v2, and Docker Engine 28 or later with Linux containers. The detector builds for Linux x86-64. You can clone and build the kit with public access to GitHub and the dependencies.

1. [Set up the isolated lab](docs/local-setup.md) for your app. Review the install plan before applying it, then run your app's checks using disposable configuration and test data.
2. [Set up live monitoring](docs/live-rollout.md) when you're ready to move beyond the lab. Approve the exact routing change and measure how it behaves with ordinary traffic. The intrusion detection system (IDS) records alerts while traffic continues to flow.
3. [Approve a temporary block](docs/live-rollout.md#approve-one-temporary-gate) for one confirmed finding if the monitored route qualifies. PurpleTeamWeb calls this rule a *gate*. You choose what happens if the detector goes down. The approval lasts up to ten minutes.
4. [Retire the gate](docs/live-rollout.md#retest-deploy-and-retire-one-finding) after an independent retest passes on the fixed image. The toolkit checks that the image tested is the one Docker is running.

## What works today

- The lab runs checks on compatible HTTP apps built with Docker Compose. The supported Express and Django profiles can also get GitHub Actions templates for defensive checks.
- The live proxy watches one app container behind an existing HTTPS entry point. It scores selected query fields on GET routes for SQL injection, cross-site scripting (XSS), command injection, and path traversal. Each app needs its own pilot before a gate can be approved.
- The separate [DDoS lab](docs/ddos-lab.md) lets you try the flow model before connecting an app.
- A scanner match or IDS alert gives you something to investigate. Confirm a finding with the app's source and a test of the behavior you expect to protect.

## Set up DDoS protection

Protect one app path with a temporary request limit. The bundled collector runs on native Linux Docker hosts. Give it the app's dedicated IPv4 ingress address, the interface that receives that traffic, and a separate signing key. Set the request cap from what your app can handle. Approve the routing, the collector's packet-capture permission, the limit, and the pilot window. The verifier checks the collector and the limit during the pilot. Then the owner approves a gate that expires within ten minutes. The gate limits traffic that reaches the proxy. Use your network provider's upstream protection for traffic that can saturate the connection. [Live DDoS setup and approvals](docs/live-ddos.md)

See the [support matrix](docs/support-matrix.md) for scope, the [capstone evaluation](docs/evaluation.md) for results, and [model sources and licenses](docs/artifact-rights.md) for attribution. The project code and documentation use the [MIT License](LICENSE).
