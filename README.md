# Who Wore It? Football

A free daily browser game. Rip a pack of five blank NFL jerseys and name a player who wore each number. Points come from rarity: the fewer games a player played in that number, the more he is worth.

Static site, no build step: serve the folder from any web host (GitHub Pages works). Open `index.html` through a local server (for example `python3 -m http.server`), not straight from disk.

- `index.html` - the whole game
- `data.js` - every player who wore each number from 1996 on, with games played and points
- `lib/three.min.js` - three.js for the pack-ripping scene
- `art/mesh.webp` - jersey mesh texture
- `fonts/` - web fonts
- `tools/` - scripts to rebuild `data.js` from nflverse (see `tools/README.md`)

## Credits

- Roster and stats data: [nflverse](https://github.com/nflverse)
- Mesh texture: made by Eric Holmer with Adobe Firefly
- Title screen field photo: boomheadshot on Pexels
- Fonts: Bou College by Bou Fonts (freeware for non-commercial use), College Slab by Matthew Welch and Immature Dawn, Barlow Condensed and Atkinson Hyperlegible (SIL Open Font License)
- three.js (MIT)

Not affiliated with or endorsed by the NFL, the NFLPA or any team.

## License

The game's own code is under the MIT License (see `LICENSE`). Fonts, three.js, the data and the texture keep their own terms: see `THIRD_PARTY_NOTICES.md`.
