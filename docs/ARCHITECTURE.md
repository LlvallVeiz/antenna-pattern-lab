# Architecture

```
scenario JSON / CLI flags
        |
        v
  models.normalize_config        validation + defaults
        |
        v
  models.pattern_cut / pattern_full_circle
        |                        field factors -> normalised power
        v
  metrics.compute_metrics        HPBW/FNBW/SLL/F-B from the cut,
        |                        directivity by sphere integration
        v
  plots.polar_svg / cartesian_svg
        |
        v
  report.build_report            CSV + SVG + metrics.json + report.md/html
        |
        v
  cli.main                       pattern | array | compare | report | validate
```

## Modules

- `models.py` — configuration validation, dipole/monopole field factors,
  taper weights, array factor, pattern cuts and full-circle patterns.
  Pure numerics; no file IO.
- `metrics.py` — beamwidths, nulls, sidelobe level, front-to-back ratio,
  directivity by numerical sphere integration, gain from efficiency.
- `plots.py` — standalone SVG generation (polar and cartesian dB plots)
  with no plotting-library dependency.
- `io.py` — scenario JSON loading/validation and CSV/JSON/text export.
- `report.py` — end-to-end bundle: per-configuration CSV/SVG files,
  `metrics.json`, optional `comparison.csv`, Markdown and HTML reports.
- `validation.py` — textbook checks shared by the CLI and the tests.
- `cli.py` — argparse front end with the five subcommands.

## Design choices

- **Normalised patterns everywhere.** Field factors are normalised so the
  power peak is 1; directivity uses the theoretical array-factor peak
  (exactly 1) instead of a grid maximum, which keeps the sphere integral
  unbiased.
- **numpy for integration, stdlib for everything else.** Trapezoidal
  integration on dense grids (18001 points in theta for elements,
  721x721 for arrays) reproduces textbook directivities to better than
  0.01 dB while staying fast.
- **SVG written by hand.** Plots are deterministic text, diff-friendly in
  git, and need no matplotlib.
- **`null` instead of fake numbers.** Metrics that do not exist for a
  configuration (dipole sidelobes, gain without efficiency) are reported
  as `null` in JSON and `n/a` in text, never as invented values.
