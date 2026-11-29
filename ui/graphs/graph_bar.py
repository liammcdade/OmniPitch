# src/omnipitch/ui/graphs/graph_bar.py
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

def plot_season_totals(
    df: Any,
    output_path: str | Path | None = None,
    close: bool = True,
) -> Any:
    """Generate a season total goals bar chart (home vs away).

    Returns a matplotlib Figure instance. By default the figure is closed
    after creation (for use with ``plt.show()``); pass ``close=False`` to
    keep it alive for embedding in a Qt window.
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
    n_matches = len(data)

    fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
    bars = ax.bar(
        ["Home", "Away"],
        [total_home, total_away],
        color=["#3498db", "#e74c3c"],
        edgecolor=["#2980b9", "#c0392b"],
    )
    ax.set_title("Season Total Goals", fontsize=12, fontweight="bold")
    ax.set_ylabel("Goals scored")
    ax.grid(axis="y", alpha=0.3)

    for bar, val in zip(bars, [total_home, total_away]):
        pct = 100 * val / total if total else 0
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val,
            f"{val:,}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
        )
    ax.set_ylim(0, max(total_home, total_away) * 1.25)

    fig.suptitle(
        f"{n_matches:,} matches  â€¢  {total:,} total goals  â€¢  "
        f"{total / n_matches:.2f} goals per match",
        fontsize=13,
        fontweight="bold",
    )

    if output_path:
        fig.savefig(output_path, bbox_inches="tight")

    if close:
        plt.close(fig)

    return fig

def plot_top_goals(
    df: Any,
    top_n: int = 5,
    output_path: str | Path | None = None,
    close: bool = True,
) -> Any:
    """Generate top N most likely goal value bar charts (home and away).

    Returns a matplotlib Figure instance with 1 row Ã— 3 panels:
    - Season total home vs away
    - Top N most likely home goals
    - Top N most likely away goals

    By default the figure is closed after creation; pass ``close=False`` to
    keep it alive for embedding in a Qt window.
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
    home_teams = data["home"].to_list()
    away_teams = data["away"].to_list()
    n_matches = len(data)

    home_counts = Counter(home_goals)
    away_counts = Counter(away_goals)
    top_home = sorted(home_counts.items(), key=lambda x: (-x[1], x[0]))[:top_n]
    top_away = sorted(away_counts.items(), key=lambda x: (-x[1], x[0]))[:top_n]

    fig, axes = plt.subplots(
        1,
        3,
        figsize=(12, 5),
        constrained_layout=True,
        gridspec_kw={"width_ratios": [0.8, 1.1, 1.1]},
    )

    # Panel 1: season total home vs away
    ax = axes[0]
    bars = ax.bar(
        ["Home", "Away"],
        [total_home := sum(home_goals), total_away := sum(away_goals)],
        color=["#3498db", "#e74c3c"],
        edgecolor=["#2980b9", "#c0392b"],
    )
    ax.set_title("Season Total Goals", fontsize=12, fontweight="bold")
    ax.set_ylabel("Goals scored")
    ax.grid(axis="y", alpha=0.3)
    for bar, val in zip(bars, [total_home, total_away]):
        pct = 100 * val / n_matches if n_matches else 0
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val,
            f"{val:,}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
        )
    ax.set_ylim(0, max(total_home, total_away) * 1.25)

    # Panel 2: top N most likely home goals
    ax = axes[1]
    labels_h = [f"{g} goal{'s' if g != 1 else ''}" for g, _ in top_home]
    vals_h = [c for _, c in top_home]
    bars_h = ax.bar(labels_h, vals_h, color="#3498db", edgecolor="#2980b9")
    ax.set_title("Top 5 Most Likely â€” Home Goals", fontsize=12, fontweight="bold")
    ax.set_xlabel("Goals scored by the home team")
    ax.set_ylabel("Matches")
    ax.grid(axis="y", alpha=0.3)
    for bar, (gval, cnt) in zip(bars_h, top_home):
        pct = 100 * cnt / n_matches if n_matches else 0
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{cnt} ({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )
    ax.set_ylim(0, max(vals_h) * 1.35 if vals_h else 10)

    # Panel 3: top N most likely away goals
    ax = axes[2]
    labels_a = [f"{g} goal{'s' if g != 1 else ''}" for g, _ in top_away]
    vals_a = [c for _, c in top_away]
    bars_a = ax.bar(labels_a, vals_a, color="#e74c3c", edgecolor="#c0392b")
    ax.set_title("Top 5 Most Likely â€” Away Goals", fontsize=12, fontweight="bold")
    ax.set_xlabel("Goals scored by the away team")
    ax.set_ylabel("Matches")
    ax.grid(axis="y", alpha=0.3)
    for bar, (gval, cnt) in zip(bars_a, top_away):
        pct = 100 * cnt / n_matches if n_matches else 0
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{cnt} ({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )
    ax.set_ylim(0, max(vals_a) * 1.35 if vals_a else 10)

    if output_path:
        fig.savefig(output_path, bbox_inches="tight")

    if close:
        plt.close(fig)

    return fig
