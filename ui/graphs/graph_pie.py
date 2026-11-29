# src/omnipitch/ui/graphs/graph_pie.py
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path
from collections import Counter
from typing import Any


def detect_columns(df: Any, col_map: dict | None = None) -> dict | None:
    """Auto-detect HomeTeam, AwayTeam, Home Goals, Away Goals columns using key terms.

    If col_map is provided, it is used directly instead of auto-detection.
    Expected keys: "home_team", "away_team", "home_goals", "away_goals"
    values should be the actual column names from the DataFrame.
    """
    if col_map is not None:
        # Validate that all required keys are present
        required = {"home_team", "away_team", "home_goals", "away_goals"}
        if not required.issubset(col_map.keys()):
            return None
        # Verify columns exist in df
        col_names = {c.lower(): c for c in df.columns}
        for key in required:
            if col_map[key].lower() not in col_names:
                return None
        return col_map

    col_names = {c.lower(): c for c in df.columns}

    key_terms = {
        "home_team": ["home", "hometeam", "home_team", "home team"],
        "away_team": ["away", "awayteam", "away_team", "away team"],
        "home_goals": [
            "goals",
            "hg",
            "home_goals",
            "home_goals",
            "fulltime_home",
            "ft_home",
            "homegoal",
            "home_goal",
            "hgoal",
            "home goals",
            "fthg",
        ],
        "away_goals": [
            "goals",
            "ag",
            "away_goals",
            "away_goals",
            "fulltime_away",
            "ft_away",
            "awaygoal",
            "away_goal",
            "agoal",
            "away goals",
            "ftag",
        ],
    }

    detected: dict = {}
    for key, terms in key_terms.items():
        for term in terms:
            if term in col_names:
                detected[key] = col_names[term]
                break
        else:
            continue
        if key not in detected:
            return None

    if len(detected) < 4:
        return None

    return detected


def plot_goal_distribution_pie(
    df: Any,
    output_path: str | Path | None = None,
    close: bool = True,
) -> Any:
    """Generate a pie chart showing the distribution of home and away goals.

    Returns a matplotlib Figure instance. By default the figure is closed
    after creation; pass ``close=False`` to keep it alive for embedding
    in a Qt window.
    """
    import polars as pl

    col_map = detect_columns(df)
    if col_map is None:
        raise ValueError("Could not auto-detect required columns.")

    data = df.select(
        [
            pl.col(col_map["home_team"]).alias("home"),
            pl.col(col_map["away_team"]).alias("away"),
            pl.col(col_map["home_goals"]).cast(pl.Int64, strict=False).alias("hg"),
            pl.col(col_map["away_goals"]).cast(pl.Int64, strict=False).alias("ag"),
        ]
    ).drop_nulls()

    if len(data) == 0:
        raise ValueError("No valid rows after parsing goals.")

    home_goals = data["hg"].to_list()
    away_goals = data["ag"].to_list()

    home_counts = Counter(home_goals)
    away_counts = Counter(away_goals)

    labels_h = [f"{g} goal{'s' if g != 1 else ''}" for g in sorted(home_counts)]
    labels_a = [f"{g} goal{'s' if g != 1 else ''}" for g in sorted(away_counts)]

    values_h = [home_counts[g] for g in sorted(home_counts)]
    values_a = [away_counts[g] for g in sorted(away_counts)]

    fig, (ax1, ax2) = plt.subplots(
        1,
        2,
        figsize=(12, 6),
        subplot_kw=dict(aspect="equal"),
        constrained_layout=True,
    )

    wedges1, texts1, autotexts1 = ax1.pie(
        values_h,
        labels=labels_h,
        autopct="%1.1f%%",
        startangle=90,
        colors=plt.cm.Set2(range(len(values_h))),
    )
    ax1.set_title("Home Goals Distribution")

    wedges2, texts2, autotexts2 = ax2.pie(
        values_a,
        labels=labels_a,
        autopct="%1.1f%%",
        startangle=90,
        colors=plt.cm.Set2(range(len(values_a))),
    )
    ax2.set_title("Away Goals Distribution")

    # Improve autopct text readability
    for autotext in autotexts1:
        autotext.set_fontsize(8)
        autotext.set_fontweight("bold")
    for autotext in autotexts2:
        autotext.set_fontsize(8)
        autotext.set_fontweight("bold")

    fig.suptitle(
        f"Goal Distribution — {len(data)} matches",
        fontsize=14,
        fontweight="bold",
    )

    if output_path:
        fig.savefig(output_path, bbox_inches="tight")

    if close:
        plt.close(fig)

    return fig


def plot_season_summary_pie(
    df: Any,
    output_path: str | Path | None = None,
    close: bool = True,
) -> Any:
    """Generate pie charts showing home vs away goal share percentages.

    Returns a matplotlib Figure instance. By default the figure is closed
    after creation; pass ``close=False`` to keep it alive for embedding
    in a Qt window.
    """
    import polars as pl

    col_map = detect_columns(df)
    if col_map is None:
        raise ValueError("Could not auto-detect required columns.")

    data = df.select(
        [
            pl.col(col_map["home_team"]).alias("home"),
            pl.col(col_map["away_team"]).alias("away"),
            pl.col(col_map["home_goals"]).cast(pl.Int64, strict=False).alias("hg"),
            pl.col(col_map["away_goals"]).cast(pl.Int64, strict=False).alias("ag"),
        ]
    ).drop_nulls()

    if len(data) == 0:
        raise ValueError("No valid rows after parsing goals.")

    home_goals = data["hg"].to_list()
    away_goals = data["ag"].to_list()

    total_home = sum(home_goals)
    total_away = sum(away_goals)
    total = total_home + total_away

    labels = [f"Home\n{total_home:,} goals", f"Away\n{total_away:,} goals"]
    sizes = [total_home, total_away]
    colors = ["#3498db", "#e74c3c"]

    fig, ax = plt.subplots(figsize=(6, 6), constrained_layout=True)

    wedges, texts, autotexts = ax.pie(
        sizes,
        labels=labels,
        autopct="%1.1f%%",
        startangle=90,
        colors=colors,
        textprops={"fontsize": 12},
    )

    ax.set_title(
        f"Season Goal Share — {total:,} total goals\n"
        f"Home {total_home / total:.1f}%  vs  Away {total_away / total:.1f}%",
        fontsize=13,
        fontweight="bold",
        pad=20,
    )

    # Improve text readability
    for autotext in autotexts:
        autotext.set_fontsize(11)
        autotext.set_fontweight("bold")

    if output_path:
        fig.savefig(output_path, bbox_inches="tight")

    if close:
        plt.close(fig)

    return fig