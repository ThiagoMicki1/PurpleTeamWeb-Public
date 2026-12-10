# Capstone evaluation

The capstone compared separate HTTP classifiers with one shared classifier for SQL injection and cross-site scripting. Both approaches used the same grouped splits. Preprocessing, models, and alert cutoffs were frozen before final evaluation.

| Frozen candidate | Test macro F1 | SQL injection F1 | Cross-site scripting F1 | Benign reference-app alerts |
| --- | ---: | ---: | ---: | ---: |
| Separate | 0.9916 | 0.9884 | 0.9948 | 0 of 120 per family |
| Shared | 0.9949 | 0.9936 | 0.9961 | 0 of 120 per family |

The unseen-group test contained 2,407 requests. The 120 reference-app requests were benign traffic from the pinned Juice Shop profile. That capture measured observed false alerts. It had no positive requests for estimating reference-app recall or precision.

The local defensive exercise independently verified two source-fixture invariants, five ordinary routes, 14 retest rules, and 24 simulated protection decisions. Incident verification survived a proxy restart. The original holdouts and raw records remain in restricted custody. [Model provenance and attribution](artifact-rights.md)

Use the [quickstart](../README.md#install-and-verify) for a fresh onboarding exercise. These offline commands verify the bundled artifacts and run benign model controls.

```sh
python -m pip install -r requirements-detector.txt -r requirements-ci.txt
python -B scripts/verify_catalog.py --self-check
```
