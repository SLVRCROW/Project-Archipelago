# Expedition 002 · The Blind Navigator

**We would not use these rules to predict a half-life at N=184.** Even the best rule by mean absolute log error at a distance of eight neutrons missed 15 of 17 endpoints by more than a factor of ten. This experiment tests four simple extrapolators on known nuclei. It neither locates nor rules out an island of stability.

## What was hidden?

We withheld the highest unflagged N in each element and neutron parity series of the [NUBASE2020 evaluation](https://doi.org/10.1088/1674-1137/abddae) in our [survey window](README.md). For the long gap we also withheld intervening values. The [protocol](PROTOCOL.md) was committed locally as 9efe5ed before scoring and published with the results. The data were already public and we had seen examples during Expedition 001. Only the predictors were blinded.

Each rule predicts log10 of total half-life in seconds. A one-dex absolute error means a factor of ten in either direction. Scores use central values without uncertainty weighting. Lower mean absolute error wins under this protocol.

| Rule | Gap 2 mean error (dex) | Within 10× | Gap 8 mean error (dex) | Within 10× |
|---|---:|---:|---:|---:|
| Repeat last value | 1.9161 | 9/23 | **3.1083** | 2/17 |
| Training median | 2.5476 | 2/23 | 3.2283 | 1/17 |
| Least-squares line | **1.8293** | 12/23 | 5.1635 | 2/17 |
| Extend last two points | 2.2923 | 8/23 | 7.7861 | 1/17 |

## What changed our interpretation?

* **The short-range lead is fragile.** Omit Z=112 and the baseline beats the fitted line, 1.9427 versus 1.9618 dex. At gap 8 the median rule takes first place when Z=101 or Z=102 is omitted. These rankings are descriptive.
* **Distance matters even for the same endpoints.** Among the 14 common endpoints, all four mean errors increase. The line goes from 2.3088 to 5.8440 dex. The baseline wins both matched comparisons. Larger gaps also leave fewer training observations, so this comparison cannot isolate the effect of distance alone.
* **One extrapolation fails by 24 orders of magnitude.** For nobelium-260 the eight-neutron mask leaves only 5.08 microseconds at N=148 and 2.467 seconds at N=150. Both lines extend that steep change to log10(seconds) ≈ 23.14. The held-out value is 0.106 seconds. This explains why the fitted line has a smaller median error than the baseline at gap 8 while losing badly on mean error. Even without nobelium, its mean error remains higher than the baseline's.
* **The target region is poorly represented.** The line predicts about 13.5 s for flerovium-290 at gap 2 against an evaluated 80 s with reported dT of 60 s. No flerovium series qualifies at gap 8. The highest Z in that task is 113. No test evaluates N=184 or the proposed shell closures directly. The [shell-model comparison](https://arxiv.org/abs/nucl-th/9906030) motivates the coordinates only.

## Audit the run

Run the following from the repository root with Python 3.11 or 3.12. The analysis needs only the standard library. First use downloads the checksum-pinned table. Run the tests before regenerating files to check the published outputs.

```sh
python -m unittest -v
python navigator.py
git diff -- masks.csv scores.csv SCORES.md
```

[Training masks and exclusions](masks.csv) · [160 predictions and absolute errors](scores.csv) · [Full tables and sensitivity checks](SCORES.md) · [Code](navigator.py) · [Tests](test_navigator.py)

The tests perturb excluded half-lives and recompute every prediction with a separate formula using the same parser. Floating-point tails may vary by Python version. An independent raw-table extraction remains welcome. The tasks share endpoints and some fits have only two points. Selection by availability, state assignments, differing decay mechanisms and uncertainty are all limitations. No statistical significance or calibrated predictive interval is claimed.

**For reviewers:** Can you reproduce the nobelium failure from source lines 5507, 5531 and 5641? Which independently specified physical model would you compare on these masks? Please identify any inputs derived from held-out observations. Future rules designed after seeing these scores need fresh validation data.
