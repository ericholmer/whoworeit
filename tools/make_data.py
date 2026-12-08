import json, sys
d = json.load(open(sys.argv[1]))
fix = {"ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU", "SL": "STL"}
teams = {}
for k, v in d["teams"].items():
    teams[fix.get(k, k)] = [v["name"], v["c1"], v["c2"]]
names = sorted({p["name"] for v in d["numbers"].values() for p in v})
ix = {n: i for i, n in enumerate(names)}
D = {}
for num, ps in d["numbers"].items():
    D[num] = [[ix[p["name"]], fix.get(p["main_team"], p["main_team"]), "/".join(p["teams"]), p["seasons"][0], p["seasons"][-1],
               p["games"], p["points"], p["pos"] or "", 1 if p["games_estimated"] else 0] for p in ps]
m = d["meta"]
js = ("// Who Wore It? Gridiron data, built from nflverse rosters and weekly stats (" + str(m["from"]) + "-" + str(m["to"]) + ").\n"
      "// Each answer: [name index, main team, all teams, first season, last season, games, points, position, games estimated]\n"
      "const META=" + json.dumps(m, separators=(",", ":")) + ";\n"
      "const TEAMS=" + json.dumps(teams, separators=(",", ":")) + ";\n"
      "const NAMES=" + json.dumps(names, separators=(",", ":"), ensure_ascii=False) + ";\n"
      "const D=" + json.dumps(D, separators=(",", ":"), ensure_ascii=False) + ";\n")
open(sys.argv[2], "w").write(js)
print(len(js), len(names), sorted(teams))
