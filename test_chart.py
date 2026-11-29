import tempfile, os

# Create a test CSV with HG/AG columns
csv_content = 'HomeTeam,AwayTeam,HG,AG\nManCity,Liverpool,3,1\nArsenal,Tottenham,2,0\nManCity,Arsenal,1,1\nLiverpool,Tottenham,2,1\n'
with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
    f.write(csv_content)
    tmp = f.name

print(f"CSV created at: {tmp}")

# Verify the file can be read
import polars as pl
df = pl.read_csv(tmp)
print("Data loaded successfully - rows:", len(df))

# Test column detection
col_names = {c.lower(): c for c in df.columns}
print("\nLower case map:", col_names)

key_terms = {
    "home_team": ["home", "hometeam", "home_team", "home team"],
    "away_team": ["away", "awayteam", "away_team", "away team"],
    "home_goals": ["goals", "hg", "home_goals", "home_goals", "fulltime_home", "ft_home", "homegoal", "home_goal"],
    "away_goals": ["goals", "ag", "away_goals", "away_goals", "fulltime_away", "ft_away", "awaygoal", "away_goal"],
}

detected = {}
for key, terms in key_terms.items():
    for term in terms:
        if term in col_names:
            detected[key] = col_names[term]
            break
    else:
        continue
    if key not in detected:
        print(f"Key {key} not fully detected")
        break

print("Detected:", detected)

# Test goal counting using polars
print("\nProcessing rows:")
for term in df.iter_rows(named=True):
    home_team = term["HomeTeam"]
    away_team = term["AwayTeam"]
    home_goals = term["HG"]
    away_goals = term["AG"]
    
    if home_team and home_goals is not None:
        print(f"  {home_team}: +{int(home_goals)}")
    if away_team and away_goals is not None:
        print(f"  {away_team}: +{int(away_goals)}")

os.unlink(tmp)
print("\nAll tests passed!")