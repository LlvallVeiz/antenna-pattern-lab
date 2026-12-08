# Usage

Run everything from the project root with `PYTHONPATH=src`, or install the
package first (`pip install .`) and use the `antenna-pattern-lab` command.

## Validate the models

```bash
PYTHONPATH=src python3 -m antenna_pattern_lab validate
```

Checks directivity, HPBW, sidelobe level and beam direction against
textbook values (see `docs/RESEARCH.md`) and exits non-zero on failure.

## Single element antenna

```bash
PYTHONPATH=src python3 -m antenna_pattern_lab pattern \
    --kind half-wave --efficiency 0.95 --outdir output/half-wave
```

`--kind` accepts `hertzian`, `dipole`, `half-wave` and `monopole`.
Dipoles take `--length-wl`, monopoles `--height-wl`.

## Linear array

```bash
PYTHONPATH=src python3 -m antenna_pattern_lab array \
    --elements 8 --spacing-wl 0.5 --steer-deg 30 --taper uniform \
    --efficiency 0.9 --outdir output/array-8
```

`--taper` accepts `uniform` and `hann`.

## Scenario files, reports and comparisons

A scenario is a JSON file with either one `antenna` object or a
`compare` list (see `examples/`). Both subcommands write the same report
bundle; `compare` additionally prints the comparison-table path.

```bash
PYTHONPATH=src python3 -m antenna_pattern_lab report \
    --scenario examples/array_steered.json --outdir output/array-8-steered-30

PYTHONPATH=src python3 -m antenna_pattern_lab compare \
    --scenario examples/compare_taper.json --outdir output/uniform-vs-hann-8
```

## Output bundle

Each run writes into the output directory:

- `<slug>_pattern.csv` — angle, normalised field, normalised power, dB;
- `<slug>_polar.svg` — polar dB plot (0–360 deg, floor -40 dB);
- `<slug>_cartesian.svg` — cartesian dB plot of the principal cut;
- `metrics.json` — all metrics per configuration;
- `comparison.csv` — comparison table (multi-configuration runs);
- `report.md`, `report.html` — readable reports linking plots and data.

## Tests and examples

```bash
python3 -m unittest discover -s tests -v     # or: python3 scripts/run_tests.py
PYTHONPATH=src python3 examples/run_examples.py
```

The example runner regenerates everything under `examples/output/`,
including `summary.txt` with the headline metrics of each scenario.
