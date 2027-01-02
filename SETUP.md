# Orbital: setup

## Install

1. Open the repository `emregundogdu0/emregundogdu0` and keep a copy of the current `README.md` if you want it back later.
2. Copy everything from this folder into the repository, including the hidden folder `.github`.
3. Delete the old workflow `.github/workflows/snake.yml`. The new README does not use it.
4. Commit and push to `main`. The README works at once, because all pictures are already in `assets/`.
5. Interactive version: **Settings > Pages > Deploy from a branch > `main` and `/docs` > Save**. After a minute it is online at https://emregundogdu0.github.io/emregundogdu0/. Until then, the "Explore Interactive Version" link shows a 404 page.
6. Optional: **Actions > Update profile > Run workflow** to refresh the numbers right away.

No access token is needed. The workflow uses the built-in `GITHUB_TOKEN` and may only write to this repository.

## What updates by itself

The workflow runs every six hours, and after a push that changes `data/` or `scripts/`.

- It commits only if a number changed, or once a day so the "last update" time stays true.
- If GitHub does not answer, it stops before writing. The last good pictures stay online.
- Its own commits never start another run.
- GitHub pauses scheduled workflows after 60 days without activity in a repository. Open the Actions tab and switch it on again if that happens.

## Change the content

Edit these files, never `README.md` itself (it is written by a script):

| File | Content |
|---|---|
| `data/profile.json` | name, role, links, projects, tech stack, address of the interactive version |
| `data/competitions.json` | competitions and awards. Wins and podiums are counted from `rank` |
| `data/achievements.json` | GitHub achievements |
| `data/github.json` | written by the workflow, do not edit |

- **Public repositories** in the Projects section come from GitHub by themselves, newest first. A repository that becomes private or is deleted disappears with the next update.
- **Links for a competition:** add `"links": ["[Code](https://github.com/...)"]` to the entry.
- **Achievements:** GitHub has no API for them, so the script reads the public achievements page. To keep the list by hand, set `"mode": "manual"`. Tier 1 means no multiplier.
- **Technology logos:** names in `stack` must exist in `assets/icons.json` (path data from Simple Icons, 24 x 24).

Draw everything again on your computer (Python 3.11 or newer, nothing to install):

```
python scripts/build.py
```

Fetch new numbers as well: set `GITHUB_TOKEN` in your terminal first, then run `python scripts/fetch_github_data.py`.

## What the details mean

| Detail | Rule |
|---|---|
| Colour of a day | dark grey 0, white 1–2, light orange 3–5, orange 6–10, bright orange 11+ |
| Size of a day | grows slowly with the count |
| Satellite trail | longer with every day of the current streak |
| Star field | denser with every star your public repositories receive |
| Saturn's outer ring | one orange segment per competition |
| Stations on Mars | one per project with `"live": true` |
| Neptune's orange satellites | public repositories created in the last 90 days, up to three |
| Orange pulse | Mars: public commit in the last 14 days. Neptune: new public repository in the last 30 days |
| Shadow on Earth | time of day in Cyprus at the last update |
| Orbital milestone | every 100 public commits |

## What the numbers count

- **Contributions:** the calendar on your public profile. It includes private contributions as plain counts only if you show them there. No private repository name is read or written.
- **Repositories, stars, pull requests, commits, languages:** public repositories only.

## Limits of GitHub

- A README cannot run scripts or react to hovering. Each planet is therefore its own linked picture, and hover details are in the interactive version.
- "Last public commit" is relative to the last update, because a picture cannot know the current time.
- Visitors who ask their system for less motion get no spacecraft, satellite or twinkling in the README, but the planets keep turning. The interactive version starts paused for them.
- The spacecraft moves through five separate pictures. If one of them loads late, it can skip a little between two tiles.

## Files

`scripts/` draws the pictures. `tools/bake_planets.py` paints the planet textures (only needed to change their look, see `requirements.txt`). `docs/` is the interactive version.

Planets, patches and panels are original work. Coastlines: Natural Earth, public domain. Logos: Simple Icons, CC0; the trademarks belong to their owners. Fonts: IBM Plex and Inter, SIL Open Font License (`docs/fonts/`).
