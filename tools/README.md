# Rebuilding the Gridiron data

1. Download nflverse files into one working folder:
   - `ros/roster_YYYY.csv` for 1996 to the current season, from the `rosters` release of nflverse/nflverse-data
   - `stats/w_YYYY.csv` for 1999 to the current season, from `stats_player/stats_player_week_YYYY.csv`
   - `misc/teams.csv` from `nflverse-pbp/master/teams_colors_logos.csv`
2. `python3 build.py <working folder>` writes `gridiron_answers.json` there.
3. `python3 make_data.py <working folder>/gridiron_answers.json ../data.js` writes the game's data file.

The daily pack is picked from the data, so rebuilding mid-season can change which numbers come up on future days (never past ones a player has already opened, since those are saved in their browser).
