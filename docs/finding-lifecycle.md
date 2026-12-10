# Finding lifecycle

The fixture lifecycle in `lab/protection/finding_lifecycle.py` keeps each finding tied to one app revision, defensive test, owner approval, release, and image digest:

`open → assessed → confirmed → routed → gated → fixed → released → staged → retested → retired → monitoring`

Assessment requires reviewed source evidence, a defensive assertion, ordinary-use control, and a digest. Routing requires signed source metadata and monitor mode. A gate is limited to an isolated lab, one finding ID, one explicit approval ID, and at most ten minutes.

After a fix, the same regression must pass on the new app revision. Hosted release evidence must identify the exact source, release record, image manifest, and registered SBOM. Staging must use that image in an internal network with no published ports. The independent retest must use the same test identity after manual gate disable. A failed, stale, mismatched, or gate-active retest leaves the finding open. Retirement is scoped to the approved finding, and monitoring retains redacted evidence only.

`tests/test_finding_lifecycle.py` exercises the full chain and verifies that a failed retest preserves the staged finding. Use the [agent workflow](../AGENTS.md) to record and verify findings in your own app checkout.

The [live runbook](live-rollout.md) describes target-specific approval, suspension to monitoring, signed independent retests, and retirement checked against the currently running Docker image.
