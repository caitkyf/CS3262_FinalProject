"""The four course figures. Each input row represents one distinct catalog track."""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator


ERA_ORDER = ["Pre-1960", "1960–1979", "1980–1999", "2000–2009", "2010–2019", "2020+"]
INK = "#233840"
TEAL = "#28736B"
GRID = "#DCE4E4"


def _axes(title, height, grid_axis):
    fig, ax = plt.subplots(figsize=(6.5, height), layout="constrained")
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK, pad=8)
    ax.tick_params(axis="both", which="both", length=0, labelsize=8, colors=INK, pad=4)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.55)
    ax.set_axisbelow(True)
    return fig, ax


def _frequency_order(values):
    # Alphabetize equal counts so ties have the same order in each chart.
    return values.value_counts().sort_index().sort_values(ascending=False, kind="stable")


def _horizontal_counts(counts, title, height, unit):
    fig, ax = _axes(title, height, "x")
    bars = ax.barh(counts.index, counts.values, height=0.66, color=TEAL)
    ax.bar_label(bars, padding=3, fontsize=8, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, max(counts) * 1.13)
    ax.margins(y=0.025)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    ax.set_xlabel(unit, fontsize=9, color=INK)
    return fig


def _era_labels(catalog):
    # Retain any additional labels after the known chronological bands.
    observed = set(catalog["era"])
    return [era for era in ERA_ORDER if era in observed] + sorted(observed - set(ERA_ORDER))


def genre_figure(catalog: pd.DataFrame) -> Figure:
    counts = _frequency_order(catalog["genre"])
    return _horizontal_counts(counts, "Tracks by genre", 4.3, "Distinct tracks")


def era_figure(catalog: pd.DataFrame) -> Figure:
    counts = catalog["era"].value_counts().reindex(_era_labels(catalog))
    fig, ax = _axes("Tracks by release era", 2.3, "y")
    bars = ax.bar(counts.index, counts.values, width=0.64, color=TEAL)
    ax.bar_label(bars, padding=3, fontsize=8, color=INK)
    ax.set_ylim(0, max(counts) * 1.17)
    ax.set_ylabel("Distinct tracks", fontsize=9, color=INK)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
    return fig


def language_figure(catalog: pd.DataFrame) -> Figure:
    # Each track contributes once to each of its distinct language tags.
    counts = _frequency_order(catalog["languages"].explode().dropna())
    return _horizontal_counts(
        counts, "Tracks by song-language tag", 2.9, "Distinct tracks carrying the tag"
    )


def genre_era_figure(catalog: pd.DataFrame) -> Figure:
    genres = _frequency_order(catalog["genre"]).index.tolist()
    eras = _era_labels(catalog)
    cells = catalog.groupby(["genre", "era"]).size().rename("tracks").reset_index()
    x = cells["era"].map({era: position for position, era in enumerate(eras)})
    y = cells["genre"].map({genre: position for position, genre in enumerate(genres)})
    fig, ax = _axes("Genre and release era", 5.1, "both")

    # Matplotlib's scatter sizes are areas in square points. Use the same scale
    # for the data and the legend, so a 20-track circle has twice a 10-track area.
    max_count = int(cells["tracks"].max())
    area_per_track = 270 / max_count
    ax.scatter(x, y, s=cells["tracks"] * area_per_track, color=TEAL, linewidths=0)
    ax.set_xticks(range(len(eras)), labels=eras)
    ax.set_yticks(range(len(genres)), labels=genres)
    ax.set_xlim(-0.48, len(eras) - 0.52)
    ax.set_ylim(len(genres) - 0.5, -0.55)
    ax.set_xlabel("Release era", fontsize=9, color=INK)

    legend_counts = sorted({1, min(10, max_count), max_count})
    handles = [
        ax.scatter([], [], s=n * area_per_track, color=TEAL, linewidths=0)
        for n in legend_counts
    ]
    ax.legend(
        handles, [str(n) for n in legend_counts], title="Tracks per point",
        loc="upper center", bbox_to_anchor=(0.5, -0.12),
        ncols=len(handles), frameon=False, fontsize=8, title_fontsize=8,
        labelcolor=INK, columnspacing=1.25,
    )
    return fig


def make_figures(catalog: pd.DataFrame) -> dict[str, Figure]:
    """Return the four independent figures for notebook display or PDF export."""
    return {
        "genre": genre_figure(catalog),
        "era": era_figure(catalog),
        "language": language_figure(catalog),
        "genre_era": genre_era_figure(catalog),
    }
