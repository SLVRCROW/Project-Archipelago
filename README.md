# Project Archipelago
### The Infinite Cathedral · A map of the superheavy nuclear landscape

**Where do the data stop, and where do nuclear models disagree?** Rotate a chart of ground-state half-lives, switch to a flat coordinate grid and inspect three published shell-closure hypotheses. This is a reproducible exploration of an older evaluation. It does not establish the location of a lifetime maximum.

**[Expedition 003 · The Cartographers](EXPEDITION-003.md)** compares physics-informed regressions with four post-2020 observations. The ranking changes when channel-specific proxies are excluded.

**[Expedition 002 · The Blind Navigator](EXPEDITION-002.md)** tested four extrapolation rules. At an eight-neutron gap, the best rule by mean absolute log error came within a factor of ten on only 2 of 17 endpoints.

![Archipelago in three dimensions](view.png)

## Reproduce the first survey

Use Python 3.11 or 3.12 in a fresh virtual environment. The data analysis and tests use only the standard library.

```sh
python landscape.py
python -m unittest -v
python -m pip install PySide6
python archipelago.py
```

First run retrieves [nubase_4.mas20.txt](https://www-nds.iaea.org/amdc/ame2020/nubase_4.mas20.txt) over HTTPS from the IAEA, verifies the SHA-256 in landscape.py and caches it beside the code. If offline, place the identical file there as nubase.txt. A different digest stops the run. The public app runs independently of ThinkOS. No project library or personal records are needed.

Drag to rotate, scroll to zoom, and click a point for its source line and uncertainty. Space flattens the projection to separate overlapping points. Press 1–3 for candidate sites, E to toggle estimates, Home to reset the camera, F11 for full screen and Esc to exit.

## What the map shows

Horizontal coordinates are neutron number N and proton number Z. Mass number A = Z + N. In 3D each stem rises by log10(T in seconds) + 6 grid units, with a baseline of one microsecond. Color codes the same quantity, clipped at 1 µs and 10⁶ seconds. Hollow violet marks show systematics estimates when enabled. Gold numbers sit on the coordinate plane only. Missing values have no stem.

[Kondev et al., NUBASE2020 (2021)](https://doi.org/10.1088/1674-1137/abddae) provides the evaluation. We restrict it to 100 ≤ Z ≤ 128 and 142 ≤ N ≤ 190. Read the fixed-width state identifier in column 8 (0 only), half-life in columns 70–78, units in 79–80 and dT in 82–88. The half-life flag is independent of the mass flag. We count 176 unflagged central values and 2 approximate (~) entries. Another 80 carry # and are hidden by default. We omit the limit-only row for 248No. Unflagged does not imply a precise measurement or a secure state assignment. This snapshot does not incorporate later revisions.

[Bender et al. (1999)](https://arxiv.org/abs/nucl-th/9906030) obtained different spherical doubly magic nuclei under different parameterizations. We transcribed their three abstract coordinates, without rerunning their models or assigning equal plausibility. They specifically caution about the forces yielding the Z=114 closure.

| Site | Z | N | A | Unflagged coverage in this snapshot |
|---|---:|---:|---:|---|
| 1 | 114 | 184 | 298 | Ends at N=176, eight neutrons short |
| 2 | 120 | 172 | 292 | No same-Z row with a central value |
| 3 | 126 | 184 | 310 | No same-Z row with a central value |

For even-N flerovium, central half-lives rise from 3.1 ms at N=170 through 130 ms and 653 ms to 80 s at N=176. The final entry has dT = 60 s. The sequence does not bracket a peak. It is a selected series subject to sparse observations, uncertainties and competing decay modes. Extending the line to N=184 would give an unsupported prediction. Shell closure and longest total half-life are distinct questions.

## Try to falsify this result

Open an [issue](https://github.com/SLVRCROW/Project-Archipelago/issues) with a row number, DOI, competing calculation, or reproducible counterexample. Include Z, N, state, units, source version and expected versus observed output. Particularly useful reviews would challenge ground-state assignments, compare newer evaluations, and identify where shell effects diverge from decay lifetimes. Keep alternative datasets versioned separately. Please omit private data and credentials.

This initial release includes no trained predictor, live data feed, or claim of discovery.
