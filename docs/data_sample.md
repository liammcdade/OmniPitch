# data/sample_matches.csv - Sample Football Match Data

**Format**: Standard football/soccer match CSV with 8 Premier League-style matches.

**Columns**:
- `HomeTeam` - Name of the home team
- `AwayTeam` - Name of the away team
- `FTHG` - Full-Time Home Goals (goals scored by the home team)
- `FTAG` - Full-Time Away Goals (goals scored by the away team)

**Data Content**:
```
HomeTeam,AwayTeam,FTHG,FTAG
ManCity,Liverpool,3,1
Arsenal,Tottenham,2,0
ManCity,Arsenal,1,1
Liverpool,Tottenham,2,1
Chelsea,ManCity,0,2
Arsenal,Liverpool,1,1
Tottenham,Chelsea,2,1
Liverpool,ManCity,1,3
```

**8 matches** covering a mix of results (wins, draws, losses between top teams).

**Usage**:
- The auto-column detector in the app looks for these column names (or common variants like `HG`/`AG`, `home_goals`/`away_goals`, `ft_home`/`ft_away`, etc.)
- If your CSV uses different column names, the detector has fallback lists of alternative terms (see `key_terms` in `graph_bar.py` and `graph_pie.py`)
- Manual column selection is available if auto-detection fails

**Placement**: `data/` directory at the project root. Included so new users can test immediately without creating their own CSV.

**Design Notes**:
- The file uses UTF-8 compatible ASCII text (team names are English Premier League clubs)
- No header row beyond the column names line
- Consistent formatting: one match per line, values comma-separated
- The app's default expectations are `HomeTeam`, `AwayTeam`, and goals columns - but it's flexible via the detector

**Not a Python source file** - it's pure data consumed by the application at runtime.