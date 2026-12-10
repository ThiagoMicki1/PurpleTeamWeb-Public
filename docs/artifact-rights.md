# Artifact rights and release allowlist

The release ships only frozen model and preprocessing binaries, their runtime contracts, and code. It contains no datasets, request rows, training/validation/test inputs, holdouts, split-membership artifacts, raw audit data, or incident records.

The [MIT License](../LICENSE) covers the project code and documentation. Keep the source attribution below with the model bundles. The data sources retain their respective terms. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)

## Included model and preprocessing artifacts

| Bundle | Files and SHA-256 | Provenance and release basis |
| --- | --- | --- |
| HTTP shared v1 | `shared.joblib` `05a49b0bf0c70fa289b976010aa61b1c9ddf0902eb485c852f37dd229f5c2828`; `tfidf.joblib` `bd9ec5824b779b263e4b6ac17891ef64e9b43a86063abc1c04a8fffe145180cd` | Derived from [Multi-Class Web Attack Dataset v2](https://data.mendeley.com/datasets/zhzd5j9ffy/2), DOI `10.17632/zhzd5j9ffy.2`, whose record lists CC BY 4.0. Attribution: Marija Popović and Pavle Vuletić. The dataset and license are linked here; the model is identified as derived. |
| HTTP separate v1 | `sqli.joblib` `d2d50cc13c962c4fffb3a6e1b65f099358aaab9276598944bc6a2017b6582738`; `xss.joblib` `ed2894eaa1328321387a4521ff144d223e3719e69c75b3f191cada884fb00271`; `tfidf.joblib` `bd9ec5824b779b263e4b6ac17891ef64e9b43a86063abc1c04a8fffe145180cd` | Same source, attribution, and CC BY 4.0 basis as the shared bundle. |
| CMDi/path traversal v2 | `os_command_injection.joblib` `57a57f505adbebf194c657efd5335699ff1897dab97f17792eca664bd2e17828`; `path_traversal.joblib` `e484ba546580af53187b025f92218fff138294a9cac61acb30b39fce7c7c9945`; `tfidf.joblib` `3d5d0223845fc07b0529c44938d4870c7456cbe7437ee17c087216d9f6672e65` | Derived from [SR-BH 2020 multi-label dataset v1.2](https://doi.org/10.7910/DVN/OGOIXX), whose Harvard Dataverse record lists CC0 1.0. No rows are included. The shipped contract omits the source freeze's train/validation input hashes. |
| DDoS flow attempt-02 | `model.joblib` `d94492337b3247cfb8ebdee9ba32a6ffbf0e12ffdcd3cbf8aeaaecd27a1372cb` | Trained on project-generated synthetic flow summaries. No public packet capture or third-party flow data was acquired for this candidate. |

The HTTP contracts and DDoS runtime configuration have their own SHA-256 values in `catalog/catalog.json`. There are **9 model/preprocessing files across 5 categories** (SQLi, XSS, command injection, path traversal, and DDoS), and **4 bundle variants** (HTTP shared, HTTP separate, CMDi/path separate, and DDoS flow).

## Exclusions

- The Superviz26 SQLi model and profile router are excluded: the saved router evaluation failed its false-alert gate, and the reviewed source records do not establish redistribution rights for the additional fit data.
- Baseline, login-abuse, and port-scan variants are excluded from selectable coverage because their saved acceptance gates do not support an operating mode.
- Source datasets, training scripts, train/validation/test input files, holdouts, private split artifacts, raw incident records, and unredacted audit material are not in the release allowlist.

## Evidence boundary

The prior model evaluation used saved, redacted aggregate evidence. This build verifies only the named frozen model, preprocessing, contract, and runtime configuration artifacts against their recorded digests. It does not open or re-evaluate holdouts. See [support matrix](support-matrix.md) for the claims each bundle can support.
