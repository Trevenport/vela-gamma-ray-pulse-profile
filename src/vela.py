"""
Loading and analysis helpers for the Vela pulsar (PSR J0835-4510)
Fermi-LAT Third Pulsar Catalog (3PC) data products.

The 3PC auxiliary files give the gamma-ray pulse profile already folded on the
pulsar's rotation, binned in phase and split into energy bands, together with
the 1400 MHz radio profile on the same phase scale.

Everything here works on those published products. No Fermitools, no raw
photon data, no ephemeris handling.
"""

from dataclasses import dataclass

import numpy as np
from astropy.io import fits

# 3PC energy bands, in increasing energy. The label is what goes on a plot;
# e_lo and e_hi are in MeV and are used to place each band on a log axis.
BANDS = [
    ("50_100_WtCt", "50 – 100 MeV", 50.0, 100.0),
    ("100_300_WtCt", "100 – 300 MeV", 100.0, 300.0),
    ("300_1000_WtCt", "0.3 – 1 GeV", 300.0, 1000.0),
    ("1000_3000_WtCt", "1 – 3 GeV", 1000.0, 3000.0),
    ("3000_100000_WtCt", "3 – 100 GeV", 3000.0, 100000.0),
    ("10000_100000_WtCt", "10 – 100 GeV", 10000.0, 100000.0),
]

# Phase windows in which to look for each gamma-ray peak. Vela's two peaks sit
# near phase 0.13 and 0.56; these windows are wide enough to be uncritical.
P1_WINDOW = (0.05, 0.30)
P2_WINDOW = (0.45, 0.70)

# Phase range used to estimate the background level, chosen in the off-pulse
# region where neither peak nor bridge emission contributes.
OFF_PULSE = (0.70, 0.90)


@dataclass
class Band:
    """One energy band's folded light curve, background-subtracted."""

    label: str
    e_lo: float
    e_hi: float
    phase: np.ndarray
    counts: np.ndarray
    uncertainty: np.ndarray
    background: float

    @property
    def e_geometric(self) -> float:
        """Geometric mean energy, the sensible abscissa on a log axis."""
        return float(np.sqrt(self.e_lo * self.e_hi))

    @property
    def net(self) -> np.ndarray:
        """Counts above the off-pulse background."""
        return self.counts - self.background


def load_3pc(path, single_rotation=True):
    """Read the 3PC file and return (bands, radio_phase, radio_intensity).

    The published profiles cover two rotations (phase 0 to 2) so that the
    peaks can be seen without wrapping. `single_rotation` trims to one.
    """
    with fits.open(path) as hdul:
        lc = hdul["GAMMA_LC"].data
        radio = hdul["RADIO_PROFILE"].data

        phase = (lc["Ph_Min"] + lc["Ph_Max"]) / 2.0
        radio_phase = (radio["Ph_Min"] + radio["Ph_Max"]) / 2.0
        radio_intensity = np.asarray(radio["Norm_Intensity"], dtype=float)

        keep = phase < 1.0 if single_rotation else np.ones_like(phase, bool)
        radio_keep = (
            radio_phase < 1.0 if single_rotation else np.ones_like(radio_phase, bool)
        )

        bands = []
        for column, label, e_lo, e_hi in BANDS:
            counts = np.asarray(lc[column], dtype=float)[keep]
            unc = np.asarray(lc[f"Unc_{column}"], dtype=float)[keep]
            ph = phase[keep]
            off = (ph >= OFF_PULSE[0]) & (ph <= OFF_PULSE[1])
            bands.append(
                Band(
                    label=label,
                    e_lo=e_lo,
                    e_hi=e_hi,
                    phase=ph,
                    counts=counts,
                    uncertainty=unc,
                    background=float(np.median(counts[off])),
                )
            )

    return bands, radio_phase[radio_keep], radio_intensity[radio_keep]


def _peak_in_window(band, window):
    """Index, phase and background-subtracted height of the peak in `window`."""
    inside = (band.phase >= window[0]) & (band.phase <= window[1])
    masked = np.where(inside, band.net, -np.inf)
    i = int(np.argmax(masked))
    return i, float(band.phase[i]), float(band.net[i])


def peak_measurements(band):
    """Measure P1, P2, their separation and the P2/P1 ratio for one band.

    The ratio uncertainty is propagated from the per-bin uncertainties of the
    two peak bins, treating them as independent.
    """
    i1, phase1, height1 = _peak_in_window(band, P1_WINDOW)
    i2, phase2, height2 = _peak_in_window(band, P2_WINDOW)

    ratio = height2 / height1
    sigma1, sigma2 = band.uncertainty[i1], band.uncertainty[i2]
    ratio_unc = abs(ratio) * np.sqrt(
        (sigma2 / height2) ** 2 + (sigma1 / height1) ** 2
    )

    return {
        "label": band.label,
        "energy": band.e_geometric,
        "p1_phase": phase1,
        "p2_phase": phase2,
        "p1_height": height1,
        "p2_height": height2,
        "separation": phase2 - phase1,
        "ratio": ratio,
        "ratio_unc": float(ratio_unc),
    }


def measure_all(bands):
    """Peak measurements for every band, in order of increasing energy."""
    return [peak_measurements(b) for b in bands]
