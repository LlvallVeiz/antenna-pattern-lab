# Examples

Four ready-to-run scenarios. Regenerate all outputs with:

```bash
PYTHONPATH=src python3 examples/run_examples.py
```

| Scenario | What it shows |
| --- | --- |
| `half_wave_dipole.json` | Half-wave dipole with 95% efficiency: directivity 1.64 (2.15 dBi), HPBW about 78 deg. |
| `array_steered.json` | 8-element uniform array (`d = lambda/2`) steered to 30 deg: beam direction, widened HPBW, sidelobes. |
| `compare_taper.json` | Uniform vs Hann taper on the same 8-element broadside array: sidelobe/beamwidth tradeoff. |
| `monopole.json` | Quarter-wave monopole over an ideal ground plane: directivity 3.28, radiation only above the horizon. |

Outputs land in `output/<scenario>/` (pattern CSV, polar and cartesian
SVG plots, `metrics.json`, `report.md`, `report.html`, plus
`comparison.csv` for the taper comparison). `output/summary.txt` collects
the headline metrics of every scenario from the actual run.
