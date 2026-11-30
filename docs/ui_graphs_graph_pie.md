# ui/graphs/graph_pie.py - Pie Chart Generators

**Purpose**: Provides pie chart generators for goal distribution and season goal share. Contains a shared `detect_columns()` function (identical to the one in `graph_bar.py`).

**Shared Column Detection**: `detect_columns(df, col_map=None)`
- Identical implementation to `graph_bar.py.detect_columns()` - auto-detects HomeTeam/AwayTeam/HomeGoals/AwayGoals columns using key-term matching
- Two-mode: if col_map provided, validates it; otherwise auto-detects from column name variants

**Plot Functions**:

### `plot_goal_distribution_pie(df, output_path=None, close=True)`
- **Generates**: 1-row, 2-column pie charts showing home and away goal distributions
- **Process**:
  1. Calls `detect_columns(df)` to find required columns
  2. Uses Polars to select and extract home_team, away_team, home_goals (Int64 cast), away_goals (Int64 cast), drop nulls
  3. Extracts home_goals and away_goals as lists
  4. Uses `collections.Counter` to count frequencies of each goal value
  5. Sorts goal values and creates labels: `f"{g} goal{'s' if g != 1 else ''}"`
  6. Creates figure with 2 subplots (1, 2 layout) with equal aspect (circular pies)
  7. Left pie (`ax1`): Home goals distribution
     - `ax1.pie(values_h, labels=labels_h, autopct="%1.1f%%", startangle=90, colors=plt.cm.Set2(range(len(values_h))))`
     - Title: "Home Goals Distribution"
  8. Right pie (`ax2`): Away goals distribution
     - `ax2.pie(values_a, labels=labels_a, autopct="%1.1f%%", startangle=90, colors=plt.cm.Set2(range(len(values_a))))`
     - Title: "Away Goals Distribution"
  9. Improves autopct text readability: font size 8, weight "bold"
  10. Adds suptitle: f"Goal Distribution — {len(data)} matches", fontsize=14, fontweight="bold"
  11. If `output_path`: `fig.savefig(output_path, bbox_inches="tight")`
  12. If `close`: `plt.close(fig)`
  13. Returns the matplotlib Figure instance

### `plot_season_summary_pie(df, output_path=None, close=True)`
- **Generates**: Two pie charts showing home vs. away goal share percentages for the season
- **Process**:
  1. Same column detection + data extraction as `plot_goal_distribution_pie`
  2. Computes totals: `total_home = sum(home_goals)`, `total_away = sum(away_goals)`, `total = total_home + total_away`
  3. Creates labels: `f"Home\n{total_home:,} goals"` and `f"Away\n{total_away:,} goals"`
  4. Creates figure with 1 subplot
  5. Pie chart with:
     - `sizes = [total_home, total_away]`
     - `colors = ["#3498db", "#e74c3c"]`
     - `autopct="%1.1f%%"`, `startangle=90`
     - `textprops={"fontsize": 12}`
   - Title includes season stats: f"Season Goal Share — {total:,} total goals\nHome {total_home / total:.1f}% vs Away {total_away / total:.1f}%"
  6. Improves autopct text: font size 11, weight "bold"
  7. If `output_path`: `fig.savefig(output_path, bbox_inches="tight")`
  8. If `close`: `plt.close(fig)`
  9. Returns the matplotlib Figure instance

**Design Notes**:
- **Color consistency**: Both pie functions use the same home/away color scheme (#3498db for home, #e74c3c for away)
- **close parameter**: Same pattern as graph_bar.py - `close=True` by default, `close=False` to keep figures for Qt embedding
- **Counter usage**: Both functions use `collections.Counter` to count goal value frequencies
- **Sorted values**: Goal values are sorted before creating labels/charts for deterministic output
- **Annotation styles**: 
  - `plot_goal_distribution_pie`: Individual pie slices have `autopct="%1.1f%%"` with bold 8pt text
  - `plot_season_summary_pie`: Single combined pie with 12pt text, and a descriptive suptitle with percentages
- **Duplication note**: As with `graph_bar.py`, the `detect_columns()` function is duplicated in `graph_pie.py` (same project concern - could be refactored into a shared utility)

**Imports**:
- `from __future__ import annotations`
- `import matplotlib.pyplot as plt`
- `from pathlib import Path`
- `from collections import Counter`
- `from typing import Any`

**Usage Context**: Exported via `GraphHome.py` and imported by `charts_window.py` for the 4-chart grid (goal distribution pie + season summary pie are 2 of the 4 charts).