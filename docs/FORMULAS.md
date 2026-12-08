# Implemented formulas

All angles in the public API are degrees; internally the code converts to
radians. `lambda` is the free-space wavelength; lengths are given in
wavelengths (`*_wl`).

## Angle conventions

- Dipoles/monopole lie along the z axis. The pattern cut angle `theta` is
  measured from +z: 0 deg zenith, 90 deg broadside (horizon for the
  monopole), 180 deg nadir.
- The linear array lies along the x axis. Its cut angle is measured from
  broadside (+z in the xz plane): 0 deg broadside, positive toward +x.
- Polar plots use the circle angle `alpha` from +z toward +x over
  0–360 deg.

## Element patterns (field factors)

Hertzian dipole:

```
F(theta) = sin(theta)
```

Centre-fed dipole of length `L` (sinusoidal current approximation),
with `a = kL/2 = pi * (L/lambda)`:

```
F(theta) = [cos(a cos theta) - cos(a)] / sin(theta)
```

The limit at `theta = 0` and `theta = pi` is 0. The half-wave dipole is
the special case `L = lambda/2`.

Monopole of height `h` over an infinite PEC ground plane (image theory):

```
F(theta) = F_dipole(theta; L = 2h)   for theta <= 90 deg
F(theta) = 0                          for theta >  90 deg
```

Power patterns are `|F|^2`, normalised to a peak of 1 on each cut.

## Array factor

With element weights `w_n`, spacing `d`, and direction cosine `u` along
the array axis:

```
psi    = 2*pi*(d/lambda)*u + beta
AF(u)  = sum_n w_n exp(j n psi) / sum_n w_n
beta   = -2*pi*(d/lambda)*sin(steer_deg)
```

On the principal cut `u = sin(theta)` with `theta` from broadside.
Weights: `uniform` gives `w_n = 1`; `hann` gives the symmetric Hann
window `w_n = 0.5 * (1 - cos(2*pi*n/(N-1)))` (requires `N >= 3`).

## Metrics

- **Directivity** `D = 4*pi*Umax/Prad`, with `Prad` from numerical
  integration of the normalised power pattern over the sphere.
  Rotationally symmetric patterns use
  `D = 2*Umax / integral(U(theta) sin(theta) d theta)`; arrays integrate
  `|AF(sin(theta) cos(phi))|^2` over a theta/phi grid.
- **Gain** `G = eta * D` (reported in dBi) when an efficiency `eta` is
  given; otherwise gain is `null`/`n/a`.
- **HPBW**: angular separation of the two half-power points around the
  peak on the principal cut, linearly interpolated between samples. For
  the monopole the cut includes the zero field below the horizon, so the
  reported value is the above-horizon half-power width (about 39 deg for
  a quarter-wave monopole).
- **FNBW**: angular separation of the first nulls either side of the
  peak (`null` when a null cannot be identified on the cut).
- **Sidelobe level**: highest power outside the first nulls, in dB below
  the peak (`null` when the cut has no sidelobe region, e.g. a dipole).
- **Front-to-back ratio**: peak power over power in the exactly opposite
  direction, in dB, with a 1e-12 power floor (maximum reportable value
  120 dB). Omnidirectional patterns (dipole, monopole, broadside linear
  array of isotropic elements) correctly give 0 dB.
- **Beam direction**: cut angle of the power peak, reported relative to
  the antenna axis (elements) or broadside (arrays).
