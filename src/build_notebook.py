"""Generate the analysis notebook from a list of cells."""

from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "notebooks" / "01-pulse-profile-vs-energy.ipynb"

CELLS = [
    ("md", """# Vela's gamma-ray pulse profile, as a function of energy

PSR J0835−4510 — the Vela pulsar — is the brightest persistent source of
gamma rays in the sky. It rotates about 11 times a second, and each rotation
produces two sharp gamma-ray peaks, conventionally called P1 and P2.

This notebook asks one question:

> **Does the shape of the pulse change with the energy of the gamma rays?**

The answer is yes, and strikingly so. At low energy P1 is the taller peak;
by 10 GeV P2 is roughly five times taller than P1. The two peaks swap
dominance somewhere around 1 GeV.

That matters because the pulse profile is one of the few direct probes of
*where* in the pulsar's magnetosphere the emission is produced. A profile
that changes shape with energy says that different energies come from
different places, or from different particle populations.

## The data

Fermi-LAT Third Pulsar Catalog (3PC) auxiliary products. These give the
pulse profile already folded on the pulsar's rotation and already split into
energy bands, together with a 1400 MHz radio profile on the same phase
scale. Working from the published profiles rather than raw photon events
means no Fermitools, no ephemeris handling and no barycentring — the whole
analysis runs on a laptop in seconds.

By convention phase 0 is the peak of the radio pulse."""),

    ("code", """import sys
sys.path.append("../src")

import matplotlib.pyplot as plt
import numpy as np

from vela import load_3pc, measure_all, BANDS, OFF_PULSE

bands, radio_phase, radio_intensity = load_3pc("../data/J0835-4510_3PC_data.fits")

print(f"{len(bands)} energy bands, {len(bands[0].phase)} phase bins each")
print(f"radio profile: {len(radio_phase)} bins at 1400 MHz")"""),

    ("md", """## Background

Each band has an off-pulse region where the pulsar contributes nothing and
what remains is diffuse Galactic emission plus instrumental background. We
take the median over phase 0.70–0.90 and subtract it, so that peak heights
are above background rather than above zero.

Using the median rather than the mean makes the estimate insensitive to any
residual faint emission leaking into the window."""),

    ("code", """for band in bands:
    off = (band.phase >= OFF_PULSE[0]) & (band.phase <= OFF_PULSE[1])
    scatter = band.counts[off].std()
    print(f"{band.label:>14s}  background = {band.background:9.2f}"
          f"   off-pulse scatter = {scatter:7.2f}")"""),

    ("md", """## The profiles

Each panel is normalised to its own peak, so what you are comparing is
*shape*, not brightness. The radio profile sits on top for reference.

Read it top to bottom and watch P1 — the left peak — shrink away."""),

    ("code", """fig, axes = plt.subplots(len(bands) + 1, 1, figsize=(9, 1.3 * (len(bands) + 1)),
                         sharex=True)
colours = plt.cm.viridis(np.linspace(0.08, 0.86, len(bands)))

axes[0].fill_between(radio_phase, 0, radio_intensity / radio_intensity.max(),
                     color="#b2563c", alpha=0.75, lw=0)
axes[0].set_ylabel("radio", rotation=0, ha="right", va="center")

for ax, band, colour in zip(axes[1:], bands, colours):
    ax.fill_between(band.phase, 0, band.net / band.net.max(),
                    color=colour, alpha=0.9, lw=0)
    ax.set_ylabel(band.label, rotation=0, ha="right", va="center")

for ax in axes:
    ax.set_ylim(0, 1.15)
    ax.set_yticks([])

axes[-1].set_xlabel("Rotational phase")
axes[-1].set_xlim(0, 1)
fig.tight_layout()"""),

    ("md", """## Measuring the peaks

For each band, find the tallest bin inside a window around each peak,
measured above the background. P1 sits near phase 0.13 and P2 near 0.56, and
the windows are wide enough that their exact edges do not matter.

The uncertainty on the ratio is propagated from the per-bin uncertainties
of the two peak bins, treated as independent."""),

    ("code", """measurements = measure_all(bands)

print(f"{'band':>14s} {'P1':>7s} {'P2':>7s} {'sep':>7s} {'P2/P1':>14s}")
print("-" * 54)
for m in measurements:
    print(f"{m['label']:>14s} {m['p1_phase']:7.4f} {m['p2_phase']:7.4f} "
          f"{m['separation']:7.4f}   {m['ratio']:6.2f} ± {m['ratio_unc']:.2f}")"""),

    ("md", """## The result

The ratio climbs monotonically from 0.63 at 50–100 MeV to about 4.9 at
10–100 GeV, crossing 1 — the point where the two peaks are equal — just
below 1 GeV.

The right-hand panel shows why: both peaks get fainter as energy rises, but
P1 falls away faster."""),

    ("code", """energy = [m["energy"] for m in measurements]

fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4))

ax.errorbar(energy, [m["ratio"] for m in measurements],
            yerr=[m["ratio_unc"] for m in measurements],
            marker="o", capsize=3, color="#2d5f7c")
ax.axhline(1.0, color="grey", ls="--", lw=0.8)
ax.set_xscale("log")
ax.set_xlabel("Energy (MeV)")
ax.set_ylabel("P2 / P1")
ax.set_title("P2 overtakes P1 near 1 GeV")

bx.plot(energy, [m["p1_height"] for m in measurements], "o-",
        color="#7c552d", label="P1")
bx.plot(energy, [m["p2_height"] for m in measurements], "s-",
        color="#2d5f7c", label="P2")
bx.set_xscale("log"); bx.set_yscale("log")
bx.set_xlabel("Energy (MeV)")
bx.set_ylabel("Peak height (counts above background)")
bx.legend(frameon=False)
bx.set_title("Both peaks fade, P1 faster")

fig.tight_layout()"""),

    ("md", """## What this does and does not show

**Solid.** The P2/P1 ratio is measured within a single band, so exposure,
effective area and band width are common to both peaks and cancel in the
ratio. The monotonic rise is a real property of the source, and it
reproduces the result published in the Fermi-LAT pulsar catalogues.

**Weaker.** Comparing absolute peak heights *between* bands is not clean:
the bands have different widths and the LAT's effective area varies strongly
with energy, so the dip at 50–100 MeV in the right-hand panel is at least
partly instrumental rather than astrophysical. The shape of each curve is
indicative; the gap between them is the robust part.

**Not shown.** The peak separation is constant at 0.430 ± 0.002 in phase
across the whole range. With 800 bins per rotation one bin is 0.00125 in
phase, so the variation is only two or three bins and is not resolved here.
Reporting it as a trend would be reading noise.

**Note on the bands.** 3–100 GeV and 10–100 GeV overlap: the second is a
subset of the first, not an independent measurement. They are plotted
together because that is how the catalogue publishes them, but the two
highest points are correlated.

## Where this goes next

- Fit the peaks rather than taking the tallest bin, which would give proper
  positions and widths with uncertainties instead of bin-limited values.
- Repeat for the other bright gamma-ray pulsars in 3PC and ask whether the
  ratio-versus-energy slope correlates with spin-down power or age.
- Compare against what a curvature-radiation model in the outer
  magnetosphere predicts for the energy dependence of each peak."""),
]


def main():
    nb = nbf.v4.new_notebook()
    nb.cells = [
        nbf.v4.new_markdown_cell(body) if kind == "md"
        else nbf.v4.new_code_cell(body)
        for kind, body in CELLS
    ]
    nb.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python",
                       "name": "python3"},
        "language_info": {"name": "python", "version": "3.11"},
    }
    OUT.parent.mkdir(exist_ok=True)
    nbf.write(nb, str(OUT))
    print(f"wrote {OUT} ({len(nb.cells)} cells)")


if __name__ == "__main__":
    main()
