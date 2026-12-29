# Data

Both files are public Fermi-LAT pulsar catalogue products for the Vela pulsar,
PSR J0835−4510. They are redistributed here because they are small and in the
public domain, so that the notebook runs without a download step.

## `J0835-4510_3PC_data.fits`

Fermi-LAT **Third Pulsar Catalog** (3PC) auxiliary data product. This is the
file the analysis uses.

| Extension | Rows | What it holds |
|---|---|---|
| `GAMMA_LC` | 1600 | Folded gamma-ray light curve, weighted counts with uncertainties, in six energy bands |
| `BEST_FIT_LC` | 1600 | The catalogue's own fitted model of the profile |
| `RADIO_PROFILE` | 512 | 1400 MHz radio profile on the same phase scale |

Energy bands in `GAMMA_LC`: `50_100`, `100_300`, `300_1000`, `1000_3000`,
`3000_100000`, `10000_100000` MeV, plus `GT100` for everything above 100 MeV.
Note that `3000_100000` and `10000_100000` **overlap** — the second is a subset
of the first.

Phase runs from 0 to 2, two full rotations, which is the usual convention so
that peaks near the wrap point can be seen whole. The analysis trims to a
single rotation. Phase 0 is defined by the radio peak.

800 bins per rotation, so one bin is 0.00125 in phase.

## `PSRJ0835-4510_2PC_data.fits`

Fermi-LAT **Second Pulsar Catalog** (2PC) product for the same pulsar. Not used
by the current analysis, kept because it carries two things 3PC does not:

- `PULSAR_SED` and `MODEL_SED`: the spectral energy distribution, 0.1–100 GeV
- Background levels for each energy band, as header keywords
  (`GT100_BKGMID`, `100_300_BKGMID` and so on)

Its light curve is coarser — 100 phase bins rather than 800.

## Where these come from

Both are published by the Fermi Science Support Center as auxiliary products of
the LAT pulsar catalogues:

- 3PC: <https://fermi.gsfc.nasa.gov/ssc/data/access/lat/3rd_PSR_catalog/>
- 2PC: <https://fermi.gsfc.nasa.gov/ssc/data/access/lat/2nd_PSR_catalog/>

Pick the pulsar and download its data file. The 3PC file used here reports a
creation date of 2025-07-18 in its primary header.

## Licence

Public domain. Produced by NASA and the Fermi-LAT collaboration. If you use
them in published work, cite the relevant catalogue paper.
