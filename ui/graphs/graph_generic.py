# src/omnipitch/ui/graphs/graph_generic.py
from __future__ import annotations

from typing import Sequence

import matplotlib.pyplot as plt


def plot_bar(
    x_values: Sequence,
    y_values: Sequence,
    x_label: str = "X",
    y_label: str = "Y",
    title: str | None = None,
) -> object:
    """Draw a bar chart of Y aggregated by X.

    Returns a Matplotlib Figure. The caller (UI layer) is responsible for
    showing/closing it with the Qt backend active.
    """
    fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)

    x_str = [str(v) for v in x_values]
    y_num = [float(v if v is not None else 0) for v in y_values]

    bars = ax.bar(x_str, y_num, color="#3498db", edgecolor="#2980b9")
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.set_title(title or f"{y_label} by {x_label}", fontsize=12, fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")

    # Annotate bar values on top.
    for bar, val in zip(bars, y_num):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{val:g}",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    if y_num:
        ax.set_ylim(0, max(y_num) * 1.25)

    return fig
