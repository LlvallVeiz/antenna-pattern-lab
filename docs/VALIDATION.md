# Validation

The models are validated against standard textbook values (sources in
`docs/RESEARCH.md`). Run the checks with:

```bash
PYTHONPATH=src python3 -m antenna_pattern_lab validate
```

Actual output of that command in this repository (Python 3.12,
numpy 1.26.4):

```
PASS  Hertzian dipole directivity: computed 1.5000, expected 1.5000 +/- 0.0100
PASS  Hertzian dipole HPBW (deg): computed 90.0000, expected 90.0000 +/- 1.0000
PASS  Half-wave dipole directivity: computed 1.6409, expected 1.6400 +/- 0.0200
PASS  Half-wave dipole directivity (dBi): computed 2.1509, expected 2.1500 +/- 0.0500
PASS  Half-wave dipole HPBW (deg): computed 78.0777, expected 78.0000 +/- 1.5000
PASS  Quarter-wave monopole directivity: computed 3.2814, expected 3.2800 +/- 0.0500
PASS  8-element broadside HPBW (deg): computed 12.8025, expected 12.6910 +/- 1.0000
PASS  8-element broadside directivity: computed 8.0001, expected 8.0000 +/- 0.4000
PASS  Uniform array sidelobe level (dB): computed -12.7974, expected -13.2000 +/- 1.0000
PASS  Steered array beam direction (deg): computed 30.0000, expected 30.0000 +/- 0.5000
PASS  Hann taper sidelobe improvement (dB): computed 19.6186, expected 17.0000 +/- 6.0000
11/11 textbook checks passed
```

Notes on tolerances:

- The uniform-array sidelobe check compares the finite `N = 8` array
  (-12.80 dB) against the large-array textbook figure (-13.2 dB); the
  1 dB tolerance covers the finite-size difference. The test suite also
  checks `N = 16`, which sits closer to -13.2 dB.
- The broadside HPBW check compares against the approximation
  `0.886 * lambda/(N d)` radians (12.69 deg for `N = 8`, `d = lambda/2`);
  the exact array-factor value is 12.80 deg.
- The Hann check verifies the sidelobe improvement over the uniform
  array (19.6 dB computed), consistent with the roughly -30 dBc Hann
  sidelobe level versus -13 dBc uniform in the continuous-aperture limit.

The unittest suite (`tests/`) additionally covers the closed-form array
factor, first-null positions, grating lobes at wide spacing, monopole
image-theory equivalence, SVG well-formedness, CSV/JSON export, report
bundles and every CLI subcommand.
