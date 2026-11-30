# tests/test_roles.py
from __future__ import annotations

from omnipitch.core.roles import AGGREGATIONS, aggregate, build_long_table


def _season_df():
    return {
        "HomeTeam": ["ManCity", "Arsenal", "Liverpool"],
        "AwayTeam": ["Liverpool", "ManCity", "Arsenal"],
        "FTHG": [3, 2, 1],
        "FTAG": [1, 1, 2],
    }


def test_build_long_table_mixes_home_and_away():
    """Mix home+away teams and home+away goals into a long table.

    Each match emits two rows: (HomeTeam, FTHG, home) and (AwayTeam, FTAG,
    away), so a team is counted whether it played at home or away.
    """
    import polars as pl

    df = pl.DataFrame(_season_df())
    long = build_long_table(
        df,
        x_columns=["HomeTeam", "AwayTeam"],
        y_columns=["FTHG", "FTAG"],
        x_label="team",
        y_label="goals",
        side_labels=["home", "away"],
    )

    assert set(long.columns) == {"team", "goals", "_side"}
    assert len(long) == 6  # 3 matches x 2 sides
    sides = long["_side"].to_list()
    assert sorted(sides) == ["away", "away", "away", "home", "home", "home"]


def test_aggregate_sums_goals_by_team():
    import polars as pl

    df = pl.DataFrame(_season_df())
    long = build_long_table(
        df,
        x_columns=["HomeTeam", "AwayTeam"],
        y_columns=["FTHG", "FTAG"],
        x_label="team",
        y_label="goals",
        side_labels=["home", "away"],
    )
    grouped = aggregate(long, "team", "goals", "sum")

    teams = dict(zip(grouped["team"].to_list(), grouped["goals"].to_list()))
    # ManCity: 3 (home v Liverpool) + 1 (away v Arsenal) = 4
    # Arsenal:  2 (home v ManCity) + 2 (away v Liverpool) = 4
    # Liverpool: 1 (away v ManCity) + 1 (home v Arsenal) = 2
    assert teams["ManCity"] == 4
    assert teams["Arsenal"] == 4
    assert teams["Liverpool"] == 2


def test_single_column_axes():
    import polars as pl

    df = pl.DataFrame(_season_df())
    long = build_long_table(
        df,
        x_columns=["HomeTeam"],
        y_columns=["FTHG"],
        x_label="team",
        y_label="goals",
    )
    assert len(long) == 3  # one row per match
    grouped = aggregate(long, "team", "goals", "sum")
    teams = dict(zip(grouped["team"].to_list(), grouped["goals"].to_list()))
    assert teams["ManCity"] == 3
    assert teams["Arsenal"] == 2
    assert teams["Liverpool"] == 1


def test_all_aggregations_supported():
    import polars as pl

    df = pl.DataFrame(_season_df())
    long = build_long_table(
        df,
        x_columns=["HomeTeam"],
        y_columns=["FTHG"],
        x_label="team",
        y_label="goals",
    )
    for agg in AGGREGATIONS:
        out = aggregate(long, "team", "goals", agg)
        assert len(out) == 3
        assert "team" in out.columns and "goals" in out.columns
