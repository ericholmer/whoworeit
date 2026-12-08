"""Build the Who Wore It? Gridiron answer file from nflverse rosters + weekly stats.
Usage: python3 -I build.py <scratch_dir>
"""
import sys, glob, json, re, unicodedata
import pandas as pd

S = sys.argv[1]
FIRST = 1996

ros = pd.concat([pd.read_csv(f, low_memory=False) for f in sorted(glob.glob(f"{S}/ros/roster_*.csv"))
                 if int(re.search(r"(\d{4})", f).group(1)) >= FIRST])
ros["jn"] = pd.to_numeric(ros.jersey_number, errors="coerce")
ros = ros[ros.jn.between(0, 99) & ros.full_name.notna()].copy()
ros = ros[~((ros.jn == 0) & (ros.season < 2021))]  # 0 only legal from 2021; earlier 0 = missing
ros["jn"] = ros.jn.astype(int)
CANON = {"ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU", "OAK": "LV", "SD": "LAC", "SL": "LA", "STL": "LA"}
ERA = {"OAK": "Oakland Raiders", "SD": "San Diego Chargers", "SL": "St. Louis Rams", "STL": "St. Louis Rams"}
ros["era_team"] = ros.team
ros["team"] = ros.team.replace(CANON)

# games with a recorded stat line, per player/season/team
st = pd.concat([pd.read_csv(f, low_memory=False, usecols=["player_id", "season", "team", "game_id"])
                for f in sorted(glob.glob(f"{S}/stats/w_*.csv"))])
g = st.groupby(["player_id", "season", "team"]).game_id.nunique().rename("games").reset_index()
ros = ros.merge(g, left_on=["gsis_id", "season", "team"], right_on=["player_id", "season", "team"], how="left")
ros["games"] = ros.games.fillna(0).astype(int)
has_stats = (ros.season >= 1999).values
OL = {"T", "G", "C", "OL", "OT", "OG", "LS"}
is_ol = ros.position.isin(OL).values

# keep player-seasons where they actually played (stat line) or finished on an active/reserve list
keep_status = {"ACT", "RES", "INA", "PUP", "SUS", "NON", "RSN", "RSR", "TRD", "RET"}
played = ros.games.values > 0
ok_ol = is_ol & ros.status.isin(keep_status).values  # linemen rarely get stat lines
ros = ros[played | ok_ol | ~has_stats].copy()
ros["est"] = (ros.games == 0)  # games unknown -> estimate from seasons

ros["pid"] = ros.gsis_id.fillna(ros.pfr_id).fillna(ros.full_name + "|" + ros.birth_date.astype(str))

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s)
    return re.sub(r"[^a-z]", "", s)

colors = pd.read_csv(f"{S}/misc/teams.csv").set_index("team_abbr")[["team_name", "team_color", "team_color2"]]
teams_out = {}
for t in sorted(set(ros.team) | set(ros.era_team)):
    key = CANON.get(t, t)
    if key in colors.index:
        r = colors.loc[key]
        teams_out[t] = {"name": ERA.get(t, r.team_name), "c1": r.team_color, "c2": r.team_color2}

numbers = {}
for jn, grp in ros.groupby("jn"):
    players = []
    for pid, p in grp.groupby("pid"):
        p = p.sort_values("season")
        last = p.iloc[-1]
        players.append({
            "name": last.full_name, "last": last.last_name, "key": norm(last.full_name),
            "pos": last.position, "teams": list(dict.fromkeys(p.era_team.replace({"ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU", "SL": "STL"}))),
            "seasons": sorted(set(int(x) for x in p.season)),
            "games": int(p.games.sum() + p.est.sum() * 12), "games_estimated": bool(p.est.any()),
            "main_team": (p.assign(g=p.games + p.est * 12).groupby("era_team").agg(g=("g", "sum"), last=("season", "max"))
                          .sort_values(["g", "last"]).index[-1]),
        })
    # rarity: rank within this number by games (seasons as tie-break / pre-1999 fallback)
    df = pd.DataFrame(players)
    df["load"] = df.games + df.seasons.map(len) * 0.01
    pct = df.load.rank(pct=True, method="average")
    df["points"] = (101 - pct * 100).round().clip(1, 100).astype(int)
    numbers[str(jn)] = df.drop(columns=["load"]).sort_values("points", ascending=False).to_dict("records")

out = {"meta": {"league": "NFL", "from": FIRST, "to": int(ros.season.max()),
                "source": "nflverse rosters + weekly player stats"},
       "teams": teams_out, "numbers": numbers}
json.dump(out, open(f"{S}/gridiron_answers.json", "w"), separators=(",", ":"))

# summary
tot = sum(len(v) for v in numbers.values())
print("numbers", len(numbers), "answers", tot, "unique players", ros.pid.nunique())
print("missing team colors", sorted(set(ros.era_team) - set(teams_out)))
print("estimated-games answers", sum(x["games_estimated"] for v in numbers.values() for x in v))
for n in ["12", "87", "1", "0"]:
    v = numbers.get(n, [])
    lo = sorted(v, key=lambda x: x["points"])[:3]
    hi = v[:3]
    print(f"#{n}: {len(v)} players | common: {[(x['name'], x['games'], x['points']) for x in lo]}"
          f" | deep cuts: {[(x['name'], x['games'], x['points']) for x in hi]}")
