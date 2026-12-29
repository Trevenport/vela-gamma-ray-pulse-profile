"""Produce the two figures used in the README."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vela import load_3pc, measure_all

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "J0835-4510_3PC_data.fits"
FIGURES = ROOT / "figures"

INK = "#1b1b1b"
MUTED = "#6b6b6b"
GRID = "#e4e4e4"
RADIO = "#b2563c"


def style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.edgecolor": MUTED,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })


def figure_profiles(bands, radio_phase, radio_intensity, path):
    """Stacked, peak-normalised light curves from low to high energy."""
    style()
    n = len(bands)
    fig, axes = plt.subplots(n + 1, 1, figsize=(6.4, 1.05 * (n + 1)), sharex=True)
    colours = plt.cm.viridis(np.linspace(0.08, 0.86, n))

    ax = axes[0]
    ax.fill_between(radio_phase, 0, radio_intensity / radio_intensity.max(),
                    color=RADIO, alpha=0.75, linewidth=0)
    ax.set_ylim(0, 1.15)
    ax.set_yticks([])
    ax.text(0.985, 0.70, "Radio, 1400 MHz", transform=ax.transAxes,
            fontsize=8.5, color=RADIO, fontweight="bold",
            horizontalalignment="right")

    for ax, band, colour in zip(axes[1:], bands, colours):
        net = band.net
        ax.fill_between(band.phase, 0, net / net.max(), color=colour,
                        alpha=0.9, linewidth=0)
        ax.set_ylim(0, 1.15)
        ax.set_yticks([])
        ax.text(0.985, 0.70, band.label, transform=ax.transAxes,
                fontsize=8.5, color=colour, fontweight="bold",
                horizontalalignment="right")

    for ax in axes:
        ax.grid(axis="x", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.set_xlim(0, 1)

    axes[-1].set_xlabel("Rotational phase")
    fig.suptitle("Vela pulsar: the pulse profile changes shape with energy",
                 fontsize=11, fontweight="bold", y=0.985, x=0.125,
                 horizontalalignment="left")
    fig.text(0.125, 0.952,
             "PSR J0835−4510, Fermi-LAT 3PC. Each panel peak-normalised.",
             fontsize=8.5, color=MUTED, horizontalalignment="left")
    fig.tight_layout(rect=(0, 0, 1, 0.945))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def figure_ratio(measurements, path):
    """P2/P1 against energy, the quantitative version of the story."""
    style()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.6, 3.2))

    energy = [m["energy"] for m in measurements]
    ratio = [m["ratio"] for m in measurements]
    ratio_unc = [m["ratio_unc"] for m in measurements]

    ax.errorbar(energy, ratio, yerr=ratio_unc, marker="o", markersize=5,
                linewidth=1.4, capsize=3, color="#2d5f7c")
    ax.axhline(1.0, color=MUTED, linewidth=0.8, linestyle="--")
    ax.set_xscale("log")
    ax.set_xlabel("Energy (MeV, geometric band centre)")
    ax.set_ylabel("P2 / P1 peak ratio")
    ax.grid(color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.text(0.04, 0.93, "P2 overtakes P1 near 1 GeV", transform=ax.transAxes,
            fontsize=8.5, color=MUTED, verticalalignment="top")

    p1 = [m["p1_height"] for m in measurements]
    p2 = [m["p2_height"] for m in measurements]
    bx.plot(energy, p1, marker="o", markersize=5, linewidth=1.4,
            color="#7c552d", label="P1 (phase ≈ 0.13)")
    bx.plot(energy, p2, marker="s", markersize=5, linewidth=1.4,
            color="#2d5f7c", label="P2 (phase ≈ 0.56)")
    bx.set_xscale("log")
    bx.set_yscale("log")
    bx.set_xlabel("Energy (MeV, geometric band centre)")
    bx.set_ylabel("Peak height (background-subtracted counts)")
    bx.grid(color=GRID, linewidth=0.6)
    bx.set_axisbelow(True)
    bx.legend(frameon=False, fontsize=8.5, loc="lower left")

    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main():
    FIGURES.mkdir(exist_ok=True)
    bands, radio_phase, radio_intensity = load_3pc(DATA)
    measurements = measure_all(bands)

    figure_profiles(bands, radio_phase, radio_intensity,
                    FIGURES / "pulse-profiles-by-energy.png")
    figure_ratio(measurements, FIGURES / "peak-ratio-vs-energy.png")

    header = f"{'band':>14s} {'P1':>7s} {'P2':>7s} {'sep':>7s} {'P2/P1':>8s}"
    print(header)
    print("-" * len(header))
    for m in measurements:
        print(f"{m['label']:>14s} {m['p1_phase']:7.4f} {m['p2_phase']:7.4f} "
              f"{m['separation']:7.4f} {m['ratio']:6.2f} ± {m['ratio_unc']:.2f}")


if __name__ == "__main__":
    main()
