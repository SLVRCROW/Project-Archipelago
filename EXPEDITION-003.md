# Expedition 003 · The Cartographers

**The shell features helped on a few newly reported nuclei. They did not reliably identify a better forecasting rule.** No test reached N=184. Nothing here locates or excludes a maximum in nuclear stability.

## What changed since the Blind Navigator?

We trained on 176 unflagged central half-lives in the [NUBASE2020 survey](README.md). Unlike our earlier single-series fits, each model learns across elements. We compare three ridge regressions on log10 seconds with the historical NUBASE # estimates. The latter are expert systematics estimates, not observations or a controlled same-input model.

1. **Coordinates** uses proton and neutron counts.
2. **Bulk and pairing** adds a fissility proxy, neutron asymmetry and odd/even indicators.
3. **Shell** adds smooth features near N=152, N=162 and Z=108. [Shell structure studies](https://doi.org/10.1088/1674-1137/ad8d4b) motivate the locations. We chose the widths and regularization, not the paper.

These are physics-informed statistical approximations. They do not simulate nuclear deformation, fission dynamics, or competing partial decay rates. The fitted shell terms are unconstrained and cannot establish a shell closure. [Code](cartographers.py) and [protocol](CARTOGRAPHERS-PROTOCOL.md) were committed locally at d8ba1ed before scoring, then published with the results. The comparisons are retrospective. Features can reflect later scientific knowledge, and the four targets were deliberately selected from the literature.

## External check

All four targets were estimates in the training edition. The later observations were excluded from fitting. We use the original reports, not a claim about the latest recommended values.

| Nuclide | Published reference | Shell prediction | Scope |
|---|---:|---:|---|
| Lr-264 | 4.9 h (+2.1/−1.3) | 7.67 h | Isotope half-life |
| Sg-268 | 13 s (+17/−4) | 6.38 s | Spontaneous-fission proxy |
| Hs-272 | 0.16 s (+0.19/−0.06) | 0.267 s | Alpha proxy |
| Ds-276 | 0.15 ms (+0.10/−0.04) | 33.1 ms | Isotope half-life |

Sources are the abstracts of [Oganessian et al. 2022](https://doi.org/10.1103/PhysRevC.106.L031301) ([NNDC record](https://www.nndc.bnl.gov/discovery/abstracts/103/264.pdf)) and [Oganessian et al. 2023](https://doi.org/10.1103/PhysRevC.108.024611) ([JINR record](https://pubrepo.jinr.ru/entities/publication/f3d12261-236d-47e4-a443-5c7de3231e37)). The last three rows come from one study and are linked by decay chains. State assignments and possible unobserved branches remain limitations.

**The distinction that changes the ranking.** After reading the channel labels we separated two cases as a sensitivity analysis. For a channel of branching fraction b, total half-life equals b times partial half-life. Treating the latter as total assumes b=1. We make that assumption only in the expanded comparison. The two-case split was not specified in advance.

| Mean absolute log10 error (dex), lower is better | NUBASE # | Coordinates | Bulk and pairing | Shell |
|---|---:|---:|---:|---:|
| Isotope-level only (2) | **1.169** | 2.570 | 1.514 | 1.269 |
| Including channel proxies (4) | 1.275 | 1.630 | 1.036 | **0.767** |

The shell fit overpredicts Ds-276 by about 221 times. Even the top of the reported interval is more than 130 times below its prediction. All four methods miss that nucleus by more than two orders of magnitude at the central value. These unweighted comparisons do not propagate experimental uncertainties. With only two papers, rankings cannot establish general superiority. [All predictions, errors and paper omissions](EXTERNAL.md).

## Exploratory replay of Expedition 002

After external scoring we reused the old targets, training pooled models only on N at or below each cutoff across **all** elements. The carry-forward rule still sees its own series only. This tests the combined effect of pooling and model choice. It is not fresh validation.

At the eight-neutron distance the carry-forward rule averaged 3.108 dex, coordinates 1.890, bulk and pairing 2.056 and shell 2.142. Bulk and pairing came within a factor of ten most often (9/17). Coordinates had the lowest mean absolute log error. No rule won both criteria. [Individual errors and both distances](REPLAY.md).

## Reproduce and challenge

Run from the repository root with Python 3.11 or 3.12. First use retrieves the checksum-pinned NUBASE input. Later values are transcribed in [external.py](external.py). No additional packages are required for scoring.

```sh
python -m unittest -v
python cartographers.py
python external.py
python stress.py
git diff -- EXTERNAL.md REPLAY.md
```

Reviewers can check the reported time definitions, reproduce the fit with an unpenalized intercept, and suggest independent decay chains for future validation. Please report any overlap with these sources or later evaluations. Do not use these results to infer a lifetime for an unmeasured island candidate.
