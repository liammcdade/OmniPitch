# core/roles.py - Data Melting and Aggregation

**Purpose**: Provides `build_long_table()` and `aggregate()` - the core data transformation functions that prepare match data for charting.

**Key Functions**:

### `build_long_table(df, x_columns, y_columns, x_label, y_label, side_labels)`
**Purpose**: Melts X and Y column specs into a long table aligned by match and side.

**Behavior**:
- Each input row (one match) can emit 1 or 2 output rows:
  - **Single X + single Y** -> one row per match (1:1 on match id)
  - **Pair X + pair Y** -> two rows per match, paired by side (home/away). This is the "mix 2" home/away behaviour: a team is counted whether it played at home or away, and each team name links to the HomeTeam column when home and the AwayTeam column when away.
  - **Mixed single/pair** -> the single value is repeated for each side of the pair (join on match id only)

**Internal Process**:
1. Adds a `_match_id` column using `pl.int_range(pl.len())`
2. Defines inner `melt()` function:
   - For single column: selects `_match_id`, the column aliased to value_label, and empty `_side`
   - For two columns: creates two parts - one with side1 label, one with side2 label, concatenates them
3. Calls `melt()` on both x_columns and y_columns
4. Joins x_long and y_long on `["_match_id"]` plus `["_side"]` if both have 2 columns (home/away mixing)
5. Drops `_match_id` from result
6. Returns long DataFrame with columns `[x_label, y_label, _side]`

**Output Columns**: `[x_label, y_label, _side]` where `_side` is "home" or "away" (or empty if not mixing)

**Parameters**:
- `df: pl.DataFrame` - Input dataframe (typically loaded with `pl.read_csv()`)
- `x_columns: Sequence[str]` - X column names (1 or 2 columns)
- `y_columns: Sequence[str]` - Y column names (1 or 2 columns)
- `x_label: str` - Label for X axis in output (default "x")
- `y_label: str` - Label for Y axis in output (default "y")
- `side_labels: Sequence[str] | None` - Labels for home/away (default ["home", "away"])

**Returns**: `pl.DataFrame` - Long table ready for aggregation

### `aggregate(long, x_label, y_label, agg)`
**Purpose**: Groups the long table by X and aggregates Y using the specified aggregation function.

**Supported Aggregations** (defined in `AGGREGATIONS = ("sum", "count", "mean", "min", "max")`):
- `sum` - Sum of Y values per X
- `count` - Count of rows per X
- `mean` - Mean of Y values per X
- `min` - Min of Y values per X
- `max` - Max of Y values per X

**Process**:
1. Validates `agg` is in `AGGREGATIONS`, raises `ValueError` if not
2. Calls `_agg_expr(agg, y_label)` to build the Polars aggregation expression
3. Calls `long.group_by(x_label).agg(expr)` to group and aggregate
4. Attempts to sort result by `x_label` (best-effort; if X values are not orderable, returns unsorted frame)
5. Returns aggregated DataFrame

**Inner Function**: `_agg_expr(agg, y_label)` builds the actual Polars expression:
- Maps string agg name to the corresponding Polars expression (col.sum(), pl.len(), col.mean(), col.min(), col.max())
- Aliases the result back to `y_label`

**Imports**:
- `from __future__ import annotations` - Postponed evaluation
- `from typing import Sequence` - Type hint for sequence inputs
- `import polars as pl` - Dataframe operations
- Defines `AGGREGATIONS = ("sum", "count", "mean", "min", "max")` - Tuple of supported aggregation names

**Design Notes**:
- Central data preparation layer used by both `main_window.py` and `charts_window.py`
- No Qt imports - architecture guardrail compliance
- The `_agg_expr` function is private (prefixed with `_`) since it's an implementation detail
- Sorting is best-effort: if X values can't be compared, the unsorted frame is returned (line 111-112: `try: ... except Exception: pass`)