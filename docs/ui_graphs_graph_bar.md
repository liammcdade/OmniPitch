# ui/graphs/graph_bar.py - Bar Chart Generators and Column Detection

**Purpose**: Provides column auto-detection shared between bar and pie charts, and three bar chart generators: season totals, top goal values, and generic X-by-Y bar charts.

**Shared Column Detection**: `detect_columns(df, col_map=None)`
- Two-mode function:
  - **If col_map provided**: Validates that all required keys ("home_team", "away_team", "home_goals", "away_goals") are present and that the referenced columns exist in the DataFrame. Returns the col_map if valid, else None.
  - **If col_map is None**: Auto-detects columns using key-term matching against lowercased DataFrame column names.
- `key_terms` dict maps role names to lists of possible column name variants:
  - `home_team`: ["home", "hometeam", "home_team", "home team"]
  - `away_team`: ["away", "awayteam", "away_team", "away team"]
  - `home_goals`: ["goals", "hg", "home_goals", "fulltime_home", "ft_home", "homegoal", "home_goal", "hgoal", "home goals", "fthg"]
  - `away_goals`: ["goals", "ag", "away_goals", "fulltime_away", "ft_away", "awaygoal", "away_goal", "agoal", "away goals", "ftag"]
- Algorithm: For each role, iterates through its term list; if a term is found in the lowercased column name map, records the mapping and breaks. If no term matches, `continue` skips to next role. If any role has no detection, final check `if len(detected) < 4: return None` ensures all 4 are found.
- Returns dict mapping role → actual column name, or None if detection fails.

**Plot Functions**:

### `plot_season_totals(df, output_path=None, close=True)`
- **Generates**: Bar chart showing home vs. away total goals for the season
- **Process**:
  1. Calls `detect_columns(df)` to find required columns
  2. Uses Polars to select home_team, away_team, home_goals (cast to Int64), away_goals (cast to Int64), drop nulls
  3. Extracts home_goals and away_goals as Python lists
  4. Computes totals: `total_home = sum(home_goals)`, `total_away = sum(away_goals)`, `total = total_home + total_away`, `n_matches = len(data)`
  5. Creates matplotlib figure with 1 axis
  6. Bar chart: `ax.bar(["Home", "Away"], [total_home, total_away], ...)`
  7. Axis labels, grid, title with match/goals stats
  8. Annotates each bar with value and percentage
  9. If `output_path`: saves figure via `fig.savefig(output_path, bbox_inches="tight")`
  10. If `close`: `plt.close(fig)`
  11. Returns the matplotlib Figure instance

### `plot_top_goals(df, top_n=5, output_path=None, close=True)`
- **Generates**: 1-row × 3-panel bar chart:
  - Panel 1: Season total home vs. away goals
  - Panel 2: Top N most likely home goal values (e.g. "3 goals" appearing 5 times)
  - Panel 3: Top N most likely away goal values
- **Process**:
  1. Same column detection + Polars data extraction as `plot_season_totals`
  2. Uses `collections.Counter` to count frequencies of each home/away goal value
  3. Sorts by count descending (then by goal value ascending for tie-breaking): `sorted(home_counts.items(), key=lambda x: (-x[1], x[0]))[:top_n]`
  4. Creates figure with 3 subplots (1, 3 layout)
  5. Panel 1: Same bar chart format as `plot_season_totals` but with match statistics in suptitle
  6. Panel 2: Bar chart of top home goal values, with value counts and percentages
  7. Panel 3: Bar chart of top away goal values, same format as Panel 2
  8. Annotates each bar with count and percentage of total matches
  9. Saves/output/close same pattern as `plot_season_totals`
  10. Returns the matplotlib Figure instance

### `plot_bar(x_values, y_values, x_label="X", y_label="Y", title=None)`
- **Generates**: Simple bar chart of Y values aggregated by X labels
- **Process**:
  1. Converts x_values to strings: `x_str = [str(v) for v in x_values]`
  2. Converts y_values to floats, treating None as 0: `y_num = [float(v if v is not None else 0) for v in y_values]`
  3. Creates bar chart with `ax.bar(x_str, y_num, color="#3498db", edgecolor="#2980b9")`
  4. Sets x-label, y-label, title (default: f"{y_label} by {x_label}")
  5. Adds grid, rotates x-tick labels 45° right with right alignment
  6. Annotates each bar with the value label on top
  7. Sets y-limit to `max(y_num) * 1.25`
  8. Returns the matplotlib Figure instance

**Design Notes**:
- **Shared detect_columns**: Both `graph_bar.py` and `graph_pie.py` contain an identical `detect_columns()` function - this is a duplication noted in the codebase, but changing it requires coordinating both files
- **Polars usage**: All three plot functions import `polars as pl` locally (inside the function) rather than at module level, keeping module imports lightweight
- **close parameter**: All functions support `close=True` (default, closes figure after creation) or `close=False` (keeps figure alive for embedding in Qt windows)
- **output_path**: Optional path to save figure as image file before returning
- **Color scheme**: Consistent use of "#3498db" (blue) and "#e74c3c" (red) for home/away theming
- **Annotations**: All functions annotate bars with values (counts, percentages, or raw values)
- **Tie-breaking**: `plot_top_goals` sorts by `(-x[1], x[0])` - descending count, ascending value for ties

**Imports**:
- `from __future__ import annotations`
- `import matplotlib.pyplot as plt`
- `from pathlib import Path`
- `from collections import Counter`
- `from typing import Any`

**Design Notes on Duplication**: Both `graph_bar.py` and `graph_pie.py` contain nearly-identical `detect_columns()` functions. This is on the project's low-priority radar as "Package naming" item #11 (packaging layout) and could be refactored into a shared module, but for now both exist independently.