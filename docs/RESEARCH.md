# Research notes — antenna-pattern-lab

This document records the sources behind every formula and textbook value
used in this project. Claims in the code and README trace back to the
references at the bottom; nothing is asserted without a source.

## 1. Scope of the models

The laboratory covers far-field radiation patterns of:

- a Hertzian (electrically short) dipole,
- a centre-fed dipole of arbitrary length (sinusoidal current approximation),
- a monopole above an infinite perfectly conducting (PEC) ground plane
  (image theory),
- a uniform linear array of isotropic elements with progressive-phase beam
  steering and optional Hann amplitude taper.

Metrics follow the standard antenna vocabulary — directivity, gain,
half-power beamwidth (HPBW), first-null beamwidth (FNBW), sidelobe level
(SLL), front-to-back ratio — as defined by IEEE Std 145, the IEEE standard
for definitions of terms for antennas [3][4].

## 2. Dipole patterns

The Hertzian dipole has the normalised power pattern `sin^2(theta)`, where
`theta` is measured from the dipole axis. Integrating that pattern over the
sphere gives a pattern solid angle of `8*pi/3` and therefore a directivity
of exactly 1.5, with a 3 dB beamwidth of 90 degrees [2].

For a centre-fed dipole of length `L` with a sinusoidal current
distribution, the far-field factor is

```
F(theta) = [cos((kL/2) cos theta) - cos(kL/2)] / sin(theta),   k = 2*pi/lambda
```

This is the finite-length dipole result derived in the IIT Delhi antenna
module, which references Balanis, *Antenna Theory: Analysis and Design*
(Wiley) [1][2]. For `L = lambda/2` it reduces to
`cos((pi/2) cos theta) / sin(theta)`. Numerical integration of the
half-wave dipole power pattern gives the well-known directivity
`D = 1.64` (2.15 dBi) and an HPBW of about 78 degrees [2][5][6]. The
half-wave dipole is the usual reference behind the dBd unit, with
`dBi = dBd + 2.15` [6].

## 3. Directivity and gain definitions

Directivity is the ratio of maximum radiation intensity to the average
radiation intensity over the sphere, equivalently `D = 4*pi*Umax/Prad`
where `Prad` is the total radiated power obtained by integrating the
pattern over the full sphere [2][4]. Gain additionally accounts for
radiation efficiency: `G = eta * D` [4][6]. This project therefore
integrates the normalised power pattern numerically over the sphere
(rotationally symmetric patterns over `theta` only; the array over a
`theta`/`phi` grid) and reports gain only when an efficiency is supplied.

## 4. Monopole over an ideal ground plane

Image theory replaces an infinite PEC ground plane by an image source, so
a monopole of height `h` radiates above the plane exactly like a dipole of
length `2h`, with zero field below the plane. Because the same peak
intensity is produced with half the radiated power, the directivity
doubles: `D_monopole = 2 * D_dipole`. For a quarter-wave monopole this
gives `D = 3.28` (about 5.16 dBi) [7]. The vertical-plane half-power width
above the horizon is about 39 degrees (half of the equivalent dipole's
78 degrees, the other half lying below the ground plane) [8]. This
project's HPBW for the monopole is measured on the cut that includes the
zero field below the horizon, so it reports that above-horizon width.

## 5. Linear arrays

For `N` isotropic elements spaced `d` apart with progressive feed phase
`beta`, the array factor is

```
AF(theta) = sum_{n=0}^{N-1} w_n exp(j n psi),   psi = k d sin(theta) + beta
```

with `theta` measured from broadside. The main beam points where
`psi = 0`, i.e. steering to `theta0` requires `beta = -k d sin(theta0)`.
For uniform weights the sum closes to
`|AF| = |sin(N psi/2) / (N sin(psi/2))|` (normalised). Standard results
used for validation [9][10]:

- broadside HPBW approximately `0.886 * lambda / (N d)` radians
  (12.7 degrees for `N = 8`, `d = lambda/2`);
- first sidelobe about -13.2 dB for large uniform arrays (slightly higher,
  about -12.8 dB, for `N = 8`);
- broadside directivity of isotropic elements at `d = lambda/2` is
  approximately `N`;
- scanning widens the beam by roughly `1/cos(theta0)`;
- grating lobes appear when `d/lambda >= 1/(1 + |sin(theta0)|)`.

## 6. Amplitude tapering

Tapering (windowing) the element amplitudes lowers sidelobes at the price
of a wider main lobe and lower directivity — the spatial analogue of
windowing in signal processing. A Hann (Hanning) window brings the first
sidelobe down to roughly -30 dBc in the continuous-aperture limit, versus
-13 dBc for uniform illumination [11]. This project implements uniform and
symmetric Hann weights; the discrete `N = 8` Hann array computed here has
a first sidelobe of about -32.4 dB with a much wider beam (see the
example outputs), consistent with that tradeoff.

## 7. Validation targets

The `validate` subcommand and the test suite check the implementation
against these sourced values:

| Quantity | Textbook value | Source |
| --- | --- | --- |
| Hertzian dipole directivity | 1.5 | [2] |
| Hertzian dipole HPBW | 90 deg | [2] |
| Half-wave dipole directivity | 1.64 (2.15 dBi) | [2][5][6] |
| Half-wave dipole HPBW | 78 deg | [5][6] |
| Quarter-wave monopole directivity | 3.28 | [7] |
| 8-element broadside HPBW | approx. 12.7 deg | [9] |
| Broadside array directivity (d = lambda/2) | approx. N | [9] |
| Uniform array first sidelobe | approx. -13.2 dB | [9][10] |
| Steering phase for 30 deg, d = lambda/2 | -90 deg/element | [9] |

## 8. Modelling assumptions and limits

- Far-field patterns only; no near-field, impedance, or matching model.
- Dipole currents follow the sinusoidal approximation on a thin wire.
- The ground plane is infinite and perfectly conducting; finite or lossy
  ground (which reduces efficiency and changes the pattern) is not modelled.
- Array elements are isotropic point sources: no element pattern, mutual
  coupling, phase quantisation, or feed losses beyond the single
  efficiency factor applied to gain.
- A linear array of isotropic elements produces a conical beam; the
  front-to-back ratio is measured against the exactly opposite direction
  and uses a 1e-12 power floor, so the largest reportable value is 120 dB.

## References

1. C. A. Balanis, *Antenna Theory: Analysis and Design*, 4th ed., Wiley,
   2016. Publisher excerpt: https://catalogimages.wiley.com/images/db/pdf/9781118642061.excerpt.pdf
   Book record: https://mitpressbookstore.mit.edu/book/9781118642061
2. D. Bhowmik, "Module 2 — Antenna: radiation characteristics, radiation
   resistance, short dipole, half-wave dipole, loop antenna," IIT Delhi
   (ELL 212), referencing Balanis and Ulaby.
   http://web.iitd.ac.in/~debanjan/Module2-Antennas.pdf
3. IEEE Antennas and Propagation Standards Committee — lists
   "IEEE Std 145-2013: IEEE Standard for Definitions of Terms for
   Antennas." https://sagroups.ieee.org/aps-sc/
4. IEEE Technology Navigator, "Directive antennas" — IEEE definitions of
   directivity, gain, efficiency, HPBW and sidelobe level, referencing
   IEEE Std 145. https://technav.ieee.org/topic/directive-antennas/
5. K. L. Smith (Ansys Innovation Space), "Frequency Characteristics of the
   Half-Wave Dipole: Radiation Pattern," material from Balanis, *Antenna
   Theory*, 3rd ed. — half-wave dipole directivity 1.64.
   https://innovationspace.ansys.com/courses/wp-content/uploads/sites/5/2022/09/3FrequencyCharacteristicsOfTheHalfWaveDipole_RadiationPattern.pdf
6. "Gain (antenna)" — gain as efficiency times directivity, half-wave
   dipole 1.64 / 2.15 dBi, citing Balanis (2016).
   https://en.wikipedia.org/wiki/Gain_(antenna)
7. S. V. Hum, "Image Theory / Monopoles," University of Toronto ECE422
   notes — monopole fields equal the equivalent dipole above the plane,
   directivity doubles, quarter-wave monopole D = 3.28.
   https://www.waves.utoronto.ca/prof/svhum/ece422/notes/14-monopole.pdf
8. M. M. Abdul Zahra, "Lecture 10: Monopole, Dipole Variants and Loop
   Antennas," Al-Mustaqbal University — quarter-wave monopole D = 3.28
   (5.16 dBi), vertical-plane HPBW 39 deg.
   https://uomus.edu.iq/uploads/lectures/43/f0cd6248a6004b48a8bdca2f31ba0b90.pdf
9. "Antenna Arrays: Array Factor, Steering and Beamforming," Tutorials
   Center — array factor, steering phase, HPBW approximation, sidelobe
   and directivity facts, grating-lobe condition.
   https://www.tutorialscenter.com/rf-and-antennas/arrays-beamforming
10. "Antenna Arrays and Classical Synthesis," ISBM Library antenna-theory
    text — uniform linear array factor, beam steering, nulls, tapering.
    https://www.isbmlibrary.com/books/antenna-theory/chapter/antenna-arrays-and-classical-synthesis
11. Analog Devices Phaser lab, "Sidelobes and Tapering" — uniform
    illumination first sidelobe -13 dBc, Hanning about -30 dBc, taper
    tradeoff between sidelobes, beamwidth and gain.
    https://analogdevicesinc.github.io/system-level/solutions/platforms/phaser/labs/tapering/
