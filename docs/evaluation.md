# Capstone evaluation

The capstone compared separate models for SQL injection and cross-site scripting with one model that detects both. We grouped related requests and used the same training and test splits for both approaches. We fixed the input processing, models, and alert thresholds before the final test. F1 combines precision and recall.

| Frozen candidate | Test macro F1 | SQL injection F1 | Cross-site scripting F1 | Benign reference-app alerts |
| --- | ---: | ---: | ---: | ---: |
| Separate | 0.9916 | 0.9884 | 0.9948 | 0 of 120 per family |
| Shared | 0.9949 | 0.9936 | 0.9961 | 0 of 120 per family |

The test on groups held out of training contained 2,407 requests. We separately measured false alerts on 120 routine requests to the pinned Juice Shop installation. That sample supports a count of false alerts. Estimating recall or precision on Juice Shop would also require labeled positive cases.

The local exercise verified two security checks in test apps, five ordinary routes, 14 retest rules, and 24 simulated protection decisions. We could still verify the incident record after restarting the proxy. The original test data and raw records remain under restricted access. [Model sources and licenses](artifact-rights.md)

Run these offline commands to check the bundled files and test the models on benign inputs. To set up your own app, use the [local setup guide](local-setup.md).

```sh
python -m pip install -r requirements-detector.txt -r requirements-ci.txt
python -B scripts/verify_catalog.py --self-check
```
