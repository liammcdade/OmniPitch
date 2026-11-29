# src/omnipitch/core/roles.py
from __future__ import annotations

from typing import Sequence

import polars as pl

AGGREGATIONS = ("sum", "count", "mean", "min", "max")


def _agg_expr(agg: str, y_label: str) -> pl.Expr:
    """Build a Polars aggregation expression over the Y column."""
    col = pl.col(y_label)
    if agg == "sum":
        return col.sum().alias(y_label)
    if agg == "count":
        return pl.len().alias(y_label)
    if agg == "mean":
        return col.mean().alias(y_label)
    if agg == "min":
        return col.min().alias(y_label)
    if agg == "max":
        return col.max().alias(y_label)
    raise ValueError(f"Unsupported aggregation: {agg!r}")


def build_long_table(
    df: pl.DataFrame,
    x_columns: Sequence[str],
    y_columns: Sequence[str],
    x_label: str = "x",
    y_label: str = "y",
    side_labels: Sequence[str] | None = None,
) -> pl.DataFrame:
    """Melt X and Y column specs into a long table aligned by match and side.

    Each input row (one match) can emit one or two output rows:

    * Single X + single Y  -> one row per match (1:1 on match id).
    * Pair X + pair Y       -> two rows per match, paired by side
      (e.g. (HomeTeam, FTHG, side=home) and (AwayTeam, FTAG, side=away)).
      This is the "mix 2" home/away behaviour: a team is counted whether it
      played at home or away, and each team name links to the HomeTeam column
      when home and the AwayTeam column when away.
    * Mixed single/pair     -> the single value is repeated for each side of
      the pair (join on match id only).

    Returns a Polars DataFrame with columns ``[x_label, y_label]`` plus an
    internal ``_side`` column that callers can ignore.
    """
    side1, side2 = (list(side_labels) if side_labels else ["home", "away"])
    side1 = side1 or "home"
    side2 = side2 or "away"

    base = df.with_columns(pl.int_range(pl.len()).alias("_match_id"))

    def melt(cols: Sequence[str], value_label: str) -> pl.DataFrame:
        cols = list(cols)
        if len(cols) == 1:
            return base.select(
                [
                    "_match_id",
                    pl.col(cols[0]).alias(value_label),
                    pl.lit("").alias("_side"),
                ]
            )
        c1, c2 = cols[0], cols[1]
        part1 = base.select(
            [
                "_match_id",
                pl.col(c1).alias(value_label),
                pl.lit(side1).alias("_side"),
            ]
        )
        part2 = base.select(
            [
                "_match_id",
                pl.col(c2).alias(value_label),
                pl.lit(side2).alias("_side"),
            ]
        )
        return pl.concat([part1, part2])

    x_long = melt(x_columns, x_label)
    y_long = melt(y_columns, y_label)

    # Pair X + pair Y must align home-with-home and away-with-away.
    use_side = len(x_columns) == 2 and len(y_columns) == 2
    on = ["_match_id"] + (["_side"] if use_side else [])

    long = x_long.join(y_long, on=on, how="inner").drop("_match_id")
    return long


def aggregate(
    long: pl.DataFrame, x_label: str, y_label: str, agg: str
) -> pl.DataFrame:
    """Group the long table by X and aggregate Y.

    The result is sorted by X for clean bar charts. Sorting is best-effort:
    if X values are not orderable the unsorted frame is returned.
    """
    if agg not in AGGREGATIONS:
        raise ValueError(f"Unsupported aggregation: {agg!r}")

    expr = _agg_expr(agg, y_label)
    out = long.group_by(x_label).agg(expr)

    try:
        out = out.sort(x_label)
    except Exception:
        pass
    return out
