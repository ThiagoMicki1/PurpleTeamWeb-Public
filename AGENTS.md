# PurpleTeamWeb agent workflow

Use the app owner's Git checkout as the target and this checkout as the kit. Confirm which Compose file, source revision, image, and test data are in scope. Work from the target Git root and keep your review output outside it. Follow the [install guide](README.md#install-and-verify) for prerequisites and commands.

1. **Inspect and review.** Run `inspect` and record the app service, port, health path, and any unsupported features. Review the approved source and configuration for authentication and authorization checks, input boundaries, secret handling, and dependency or image findings. On compatible profiles, the CI proposal supplies Semgrep rules, secret scanning, a Compose policy check, and the app's own tests. Its release workflow can produce an SBOM and scan the associated image after approval.
2. **Record the evidence.** Give each candidate a source location, affected control, source revision, evidence, and proposed fix. Confirm findings with reviewed source and a defensive assertion in the isolated app. Use synthetic test data and ordinary application behavior. Treat scanner matches and IDS alerts as leads for review. Report missing tests and unsupported profiles as coverage gaps. Keep credentials, raw request bodies, and sensitive values out of reports.
3. **Plan and get approval.** Run `plan` and show the exact diff, approval scope, and gaps. Ask the owner to review the plan before applying it. Choose fixed-path IDS for ordinary routes or review an app's OpenAPI document or route manifest with `discover-inputs` before proposing field-level monitoring. Field selection requires explicit owner approval. The supported app install uses monitor-only IDS in the isolated lab.
4. **Verify and retest.** Run `verify` and, for an approved IDS plan, `verify --ids`. Review the app's defensive tests and the detector readiness result. Propose source fixes for the owner's review. Retest the defensive assertion and the ordinary-use control on the reviewed revision, and record the results. Use `rollback` to remove installer-managed files when requested.

For an initial local source scan, run the bundled Semgrep rules from the app checkout if Semgrep is installed. These rules cover selected Python, JavaScript, and TypeScript patterns. Check the reported locations against the app's source and record only the redacted evidence.

```sh
semgrep scan --metrics=off --config "$kit/scripts/security_assessment_rules.yml" .
```

The [model catalog](catalog/catalog.json) identifies the shipped bundles and their scope. Use the [finding lifecycle](docs/finding-lifecycle.md) for the isolated rehearsal. If the owner requests a live deployment, present the [live runbook](docs/live-rollout.md), request approval for the exact routing configuration, and use the owner's existing health and ordinary-traffic evidence. Gate approval is a separate decision for each finding. Use a trusted independent retest and the observed deployed image to retire a gate.
