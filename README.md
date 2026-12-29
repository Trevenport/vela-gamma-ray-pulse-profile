# Vela's gamma-ray pulse profile changes shape with energy

The Vela pulsar (PSR J0835−4510) is the brightest persistent gamma-ray source in
the sky. It spins about eleven times a second, and every rotation produces two
sharp gamma-ray peaks, P1 and P2.

This repository asks one question of the public Fermi-LAT data: **does the shape
of that pulse depend on the energy of the gamma rays?**

It does, dramatically. At 50–100 MeV the first peak is the taller one. By
10 GeV the second peak is roughly five times taller than the first. The two swap
dominance somewhere just below 1 GeV.

![Pulse profiles by energy](figures/pulse-profiles-by-energy.png)

Each panel is normalised to its own maximum, so what you are comparing is shape
rather than brightness. The radio profile at the top is there for reference —
by convention, phase 0 is the radio peak, which means the gamma-ray emission
arrives about 0.13 of a rotation *after* the radio pulse and cannot be coming
from the same place in the magnetosphere.

## The measurement

![Peak ratio against energy](figures/peak-ratio-vs-energy.png)

| Band | P1 phase | P2 phase | Separation | P2 / P1 |
|---|---|---|---|---|
| 50 – 100 MeV | 0.1319 | 0.5631 | 0.4313 | 0.63 ± 0.02 |
| 100 – 300 MeV | 0.1331 | 0.5656 | 0.4325 | 0.73 ± 0.01 |
| 0.3 – 1 GeV | 0.1344 | 0.5656 | 0.4313 | 0.95 ± 0.01 |
| 1 – 3 GeV | 0.1356 | 0.5644 | 0.4288 | 1.32 ± 0.03 |
| 3 – 100 GeV | 0.1369 | 0.5644 | 0.4275 | 2.16 ± 0.10 |
| 10 – 100 GeV | 0.1369 | 0.5656 | 0.4288 | 4.86 ± 1.01 |

The ratio climbs monotonically across nearly three decades in energy, crossing
unity just below 1 GeV. Both peaks fade as energy rises; P1 simply fades faster.

## Why the ratio and not the raw heights

The P2/P1 ratio is measured **within** a single energy band, so exposure,
effective area and band width are shared by both peaks and divide out. That
makes the trend a property of the pulsar rather than of the telescope.

Comparing absolute peak heights *between* bands is not clean in the same way.
The bands have different widths and the LAT's effective area varies strongly
with energy, so the dip at 50–100 MeV in the right-hand panel above is at
least partly instrumental. The gap between the two curves is the robust part;
the shape of either curve on its own is not.

## What is deliberately not claimed

**Peak separation.** It sits at 0.430 ± 0.002 in phase across the whole energy
range. With 800 phase bins per rotation, one bin is 0.00125, so that scatter is
under two bins. There may be a real narrowing with energy — it has been reported
elsewhere — but this measurement cannot resolve it, and presenting the wiggle as
a trend would be reading noise.

**The two highest points are correlated.** The 3–100 GeV and 10–100 GeV bands
overlap: the second is a subset of the first, not an independent measurement.
They are plotted together because that is how the catalogue publishes them.

**Peak positions are bin-limited.** Taking the tallest bin gives a position good
to about one bin. Fitting a profile to each peak would do better.

## Running it

```bash
pip install -r requirements.txt
jupyter lab notebooks/01-pulse-profile-vs-energy.ipynb
```

Or regenerate the figures directly:

```bash
cd src && python make_figures.py
```

The notebook in this repository is stored with its outputs, so it reads on
GitHub without running anything.

```
├── data/        3PC and 2PC data products for Vela, with provenance
├── notebooks/   the analysis, start to finish
├── src/         loading and measurement helpers
└── figures/     generated output
```

## Data

Fermi-LAT Third Pulsar Catalog (3PC) and Second Pulsar Catalog (2PC) auxiliary
products for PSR J0835−4510, published by the Fermi Science Support Center and
in the public domain. See [`data/README.md`](data/README.md) for exactly what
the files contain and where to get them.

These products give the pulse profile already folded on the pulsar's rotation
and already split into energy bands. Starting there rather than from raw photon
events means the whole analysis runs in seconds with nothing but NumPy, Astropy
and Matplotlib — no Fermitools, no ephemeris handling, no barycentring.

## Where this goes next

- Fit each peak rather than taking the tallest bin, for positions and widths
  with real uncertainties instead of bin-limited ones.
- Repeat across all the bright 3PC pulsars and ask whether the slope of the
  ratio against energy correlates with spin-down power or characteristic age.
- Compare against the energy dependence a curvature-radiation model in the
  outer magnetosphere would predict for each peak.

## Licence

Code is MIT. The Fermi-LAT data products are public domain, produced by NASA and
the Fermi-LAT collaboration.

---

Trevor Nyambe · MSc candidate in computational astrophysics, Centre for Space
Research, North-West University · [trevornyambe.link](https://trevornyambe.link)
