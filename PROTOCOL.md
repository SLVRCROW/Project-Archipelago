# Expedition 002 · Blind Navigator

Design checkpoint before computing benchmark scores. This is a retrospective test of masked inputs on public, previously inspected data. There is no claim of independent blinding or prospective registration.

**Question.** How accurately do simple statistical rules recover the most neutron-rich unflagged half-life in each element and neutron parity group? This tests extrapolation of total half-life, not a calculation of shell closures.

Use the original checksum-pinned NUBASE2020 window and only category evaluated. Split each fixed Z into even and odd neutron series. Set aside the largest N in each series. Evaluate two separate tasks:

* Primary: exact gap 2 neutrons.
* Stress: exact gap 8, matching the distance from the unflagged even flerovium endpoint to N=184. This is a distance analogy only.

For each task, retain only training N ≤ target N minus gap in that series. Require an observation exactly at the cutoff and at least two training points. Exclude the rest with reasons. No other series, estimates, approximate values, withheld intermediate rows, uncertainties or metadata enter the predictors.

Work in log10(seconds). Predict with the most recent value (baseline), training median, ordinary least-squares line, and the slope of the last two points anchored on the last. Use actual N spacing. No tuning, clipping, outlier removal or post hoc candidate selection.

Rank within each task by mean absolute log error (dex), each eligible series weighted equally. Also report median absolute error, fraction within one dex, and baseline head-to-head wins/ties/losses (1e-10 dex tolerance). Check sensitivity by dropping one element at a time and compare methods on the same endpoints eligible at both gaps. No significance claims. Publish the masks and individual errors even if all methods fail. No prediction for an unmeasured isotope from this test.
