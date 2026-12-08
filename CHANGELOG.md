# Changelog

## 1.0.0 — 2026-11-28

Initial release.

- Pattern models: Hertzian dipole, arbitrary-length centre-fed dipole,
  monopole over an infinite PEC ground plane (image theory), uniform
  linear array with progressive-phase steering and uniform/Hann tapers.
- Metrics: HPBW, FNBW, directivity by numerical sphere integration,
  gain from efficiency, sidelobe level, front-to-back ratio, beam
  direction.
- Hand-written SVG polar/cartesian plots and CSV pattern export.
- CLI subcommands: `pattern`, `array`, `compare`, `report`, `validate`.
- Textbook validation (11 checks) and a 52-test unittest suite.
- Four example scenarios with generated report bundles.
