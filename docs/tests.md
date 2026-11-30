# tests/ - pytest Test Suite

**Location**: `C:\Users\liam\Documents\GitHub\OmniPitch\tests/`

**Test Files**:

### `tests/test_ingestion.py`
**Purpose**: Tests for the core data ingestion layer, plus an architecture guardrail.

**Test 1**: `test_summarize_csv(tmp_path)`
- Imports `core.ingestion.summarize_csv`
- Creates a temporary CSV with 3 lines (header + 2 data rows)
- Asserts `s.row_count == 2` (correct row count)
- Asserts `s.column_names == ("a", "b", "c")` (correct column names)
- Asserts `s.path.name == "sample.csv"` (path is preserved)

**Test 2**: `test_core_does_not_import_qt()`
- **Guardrail test**: Imports `core` module and asserts `"PySide6" not in sys.modules`
- **Purpose**: Ensures the core data layer never drags in Qt/PySide6 imports - this is a hard architectural constraint enabling future Rust/PyO3 migration
- If this test fails, the core layer has accidentally imported something from the UI layer

**Running**: `pytest tests/test_ingestion.py`

### `tests/test_roles.py`
**Purpose**: Tests for the data melting and aggregation functions in `core/roles.py`.

**Helper**: `_season_df()` - Returns a dict with columns `HomeTeam`, `AwayTeam`, `FTHG`, `FTAG` representing 3 match results.

**Test 1**: `test_build_long_table_mixes_home_and_away()`
- Creates a Polars DataFrame from `_season_df()`
- Calls `build_long_table()` with `x_columns=["HomeTeam", "AwayTeam"]`, `y_columns=["FTHG", "FTAG"]`, `side_labels=["home", "away"]`
- **Assertions**:
  - Output columns are `{"team", "goals", "_side"}`
  - 6 rows total (3 matches × 2 sides)
  - Side distribution: 3 "away" + 3 "home" (sorted)

**Test 2**: `test_aggregate_sums_goals_by_team()`
- Same data setup as Test 1
- Calls `aggregate(long, "team", "goals", "sum")`
- Asserts correct team totals:
  - ManCity: 4 (3 home vs Liverpool + 1 away vs Arsenal)
  - Arsenal: 4 (2 home vs ManCity + 2 away vs Liverpool)
  - Liverpool: 2 (1 away vs ManCity + 1 home vs Arsenal)

**Test 3**: `test_single_column_axes()`
- Calls `build_long_table()` with single X column `["HomeTeam"]` and single Y `["FTHG"]`
- Asserts 3 rows (one per match)
- Verifies aggregation works correctly

**Test 4**: `test_all_aggregations_supported()`
- Loops through all 5 aggregations: `("sum", "count", "mean", "min", "max")`
- For each, calls `aggregate()` and asserts:
  - Result has 3 rows
  - Columns include "team" and "goals"

**Running**: `pytest tests/test_roles.py`

**Overall Test Command**: `pytest tests/` - runs both test files

**Design Notes**:
- Test suite is intentionally focused on the core data logic, not UI integration
- No UI automation tests (this is noted as a medium/low priority item in the project scorecard)
- Tests use `polars` directly to create DataFrames and verify the `build_long_table`/`aggregate` pipeline
- The home/away mixing test is the key behavioral test - verifies that the "mix two" mode correctly emits 2 rows per match