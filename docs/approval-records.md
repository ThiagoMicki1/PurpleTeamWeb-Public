# Owner approvals and verifier records

Use these records with the [agent walkthrough](../AGENTS.md) and [live commands](live-rollout.md). The examples contain placeholders. Fill them from the app's actual results. Set a verification field to `true` only after the verifier checks that result.

## Isolated install approval

| Who | What to provide or approve |
| --- | --- |
| Agent | The app repository and checked-out revision, `install-plan.json`, its `proposal_digest`, and the proposed file changes and gaps |
| App owner | Their name and explicit approval of that digest and its exact file scope |

Use the [install approval command](../README.md#approve-and-apply) to populate `install-approval.json` from the reviewed plan. The installer requires the original repository ID, target root, base revision, proposal digest, scope and a UTC timestamp within 24 hours.

## Optional lab field approval

Generate a discovery proposal from an owner-reviewed OpenAPI 3.x file or route manifest. For OpenAPI, supply each exact path with `--route-scope`. Run these commands from the app checkout using the installer's absolute path from the [install guide](../README.md#inspect-and-plan-for-your-own-app).

```bash
MSYS2_ARG_CONV_EXCL='--route-scope=' python -B "$installer" discover-inputs --project-root "$PWD" \
  --openapi openapi.yaml --route-scope=/search > input-proposal.json
```

The owner supplies the SHA-256 of the exact proposal and an `approved_profiles` list naming only the fields they authorize. Each entry takes `id`, `method`, `route`, `field`, `input_type`, `detector`, and `max_bytes`. The method, route, field and input type must match one proposed field.

```json
{
  "schema_version": 1,
  "proposal_sha256": "<SHA-256 of input-proposal.json>",
  "approved_profiles": [
    {
      "id": "product-search",
      "method": "GET",
      "route": "/search",
      "field": "q",
      "input_type": "query",
      "detector": "sqli",
      "max_bytes": 256
    }
  ]
}
```

Save this as `input-approval.json`. The proposal, approval and generated configuration for this command belong in the app checkout. Keep them out of commits unless the owner approves committing them.

```bash
python -B "$installer" approve-inputs --proposal input-proposal.json \
  --approvals input-approval.json --output input-profiles.json
```

Add `--ids-input-profiles input-profiles.json` to the lab plan before asking the owner to approve it. This field approval applies to the isolated install. The live configuration has its own routing record and approval.

## Live routing approval

The agent prepares [`routing.json`](live-rollout.md#prepare-the-origin-and-approve-routing) and gives its SHA-256 to the owner. The routing record contains the app ID, stable origin container name, internal origin network, app port, trusted verifier key digest, and the exact approved routes. Each live route has a unique lowercase profile ID, an exact non-root GET path, one query field, `sqli` or `xss`, and a byte limit from 1 to 2,048.

The owner reviews the origin and proxy changes and supplies their operator ID and the approved file digest for `rollout configure`. An operator ID is a single identifier such as `alex-ops`. The owner separately approves the actual ingress cutover, pilot window, budgets and fallback. The signing key stays with the independent verifier and authorized operator. Give the agent its local path only when it needs to run a verification command.

## Gate activation

### Independent verifier provides `pilot.json` and `pilot.sig`

Use the identity shown by `rollout status`. The verifier checks the open finding and the app-specific pilot and labeled results for the enrolled route. `measurements_sha256` identifies the underlying measurement report. `issued_at` is a UTC Unix timestamp at most 24 hours old.

```json
{
  "kind": "pilot",
  "app_id": "<approved app ID>",
  "policy_sha256": "<SHA-256 of the approved routing.json>",
  "model_version": "<model version from rollout status>",
  "image_id": "<sha256: ID of the currently deployed app image>",
  "revision": "<40-character deployed Git commit>",
  "issued_at": 0,
  "finding_id": "<open finding ID>",
  "profile_id": "<enrolled route profile ID>",
  "test_id": "<stable defensive test ID>",
  "finding_state": "open",
  "ordinary_traffic_pilot_passed": false,
  "route_labels_reviewed": false,
  "eligibility_passed": false,
  "measurements_sha256": "<SHA-256 of the reviewed measurements report>"
}
```

The verifier [signs the exact bytes](live-rollout.md#approve-one-temporary-gate) and supplies `pilot.sig`. Keep the measurement report available for review. PowerShell's `Get-FileHash -Algorithm SHA256` or Bash's `sha256sum` can produce the digest of a local file. Store hashes as lowercase hexadecimal.

### Owner supplies `approval.json`

The finding, profile and test IDs must match the signed pilot. Use the SHA-256 of `pilot.json` as `pilot_sha256`. Choose `deny` to return HTTP 503 for a scorable request on the active route during detector outage, or `forward` to keep forwarding it. Set `expires_at` to a UTC Unix timestamp up to 600 seconds after activation. A changed or renewed approval requires another explicit owner decision.

```json
{
  "finding_id": "<same open finding ID>",
  "profile_id": "<same route profile ID>",
  "test_id": "<same stable defensive test ID>",
  "pilot_sha256": "<SHA-256 of the exact signed pilot.json bytes>",
  "approved_by": "<owner ID>",
  "outage": "<deny or forward>",
  "expires_at": 0
}
```

Run `rollout enable` with both JSON files, the detached signature and the approved verifier key path. Save the resulting `approval_sha256` from `rollout status` for the retirement record.

## Gate retirement

The owner approves the fix and deployment. The independent verifier supplies `retest.json` and `retest.sig` after the affected gate is switched to `monitor` and the same defensive test and ordinary-use control pass on the exact fixed image. Use the same finding, profile, test ID and recorded `approval_sha256`. Bind the report to the fixed image ID and full source revision. `release_evidence_sha256` identifies the reviewed release and test evidence.

```json
{
  "kind": "retest",
  "app_id": "<same app ID>",
  "policy_sha256": "<same approved routing.json SHA-256>",
  "model_version": "<model version from rollout status>",
  "image_id": "<sha256: ID of the fixed app image>",
  "revision": "<40-character fixed Git commit>",
  "issued_at": 0,
  "tested_at": 0,
  "finding_id": "<same finding ID>",
  "profile_id": "<same route profile ID>",
  "test_id": "<same stable defensive test ID>",
  "approval_sha256": "<gate approval_sha256 from rollout status>",
  "passed": false,
  "independent_of_gate": false,
  "ordinary_control_passed": false,
  "health_passed": false,
  "release_evidence_sha256": "<SHA-256 of the reviewed release evidence>"
}
```

Use UTC Unix seconds. `tested_at` must be at or after the recorded `suspended_at` and at or before `issued_at`. Sign the exact `retest.json` bytes using the trusted key. Reconcile the deployed image and check that its image ID and revision match the retest before running `rollout retire`. The operator supplies the retest, signature, and local key path. Check `rollout status` for `retired` on the intended profile.
