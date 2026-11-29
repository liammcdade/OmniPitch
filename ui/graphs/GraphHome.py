# src/omnipitch/ui/graphs/GraphHome.py
from __future__ import annotations

from .graph_bar import (
    detect_columns as detect_columns_bar,
    plot_season_totals,
    plot_top_goals,
)
from .graph_pie import (
    detect_columns as detect_columns_pie,
    plot_goal_distribution_pie,
    plot_season_summary_pie,
)

__all__ = [
    "detect_columns_bar",
    "plot_season_totals",
    "plot_top_goals",
    "detect_columns_pie",
    "plot_goal_distribution_pie",
    "plot_season_summary_pie",
]