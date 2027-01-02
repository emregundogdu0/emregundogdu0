"""Writes README.md from the files in data/.

Every picture has a desktop and a phone version. GitHub allows no own CSS, so
pictures that belong together stand in one paragraph without spaces between them.
"""
import os
from html import escape

from generate_sections import public_repos
from orbital import ROOT, load, write

HERO = {"name": 356, "earth": 164, "mars": 162, "saturn": 232, "neptune": 172}   # shares of 1086


def picture(path, alt, width="100%"):
    return (f'<picture><source media="(max-width: 600px)" srcset="assets/{path}-mobile.svg">'
            f'<img src="assets/{path}.svg" width="{width}" align="top" alt="{escape(alt)}"></picture>')


def link(url, inside):
    return f'<a href="{escape(url)}">{inside}</a>'


def anchor(name):
    return f'<a name="{name}"></a>'


def row(*parts):
    return '<p align="center">' + "".join(parts) + "</p>"


def details(title, points, inner=""):
    body = "\n".join(f"- {p}" for p in points)
    return f"<details>\n<summary>{title}</summary>\n\n{body}{inner}\n\n</details>"


def main():
    profile, github = load("profile.json"), load("github.json")
    contests, badges = load("competitions.json")["competitions"], load("achievements.json")["achievements"]
    share = lambda key: f"{int(HERO[key] / 1086 * 10000) / 100}%"
    name = " ".join(profile["name"])
    sections = {"earth": ("awards", "Honors and awards"), "mars": ("projects", "Projects"), "saturn": ("competition-results", "Competition results"), "neptune": ("tech-stack", "Tech stack")}

    hero = picture("hero/name", f"{name}, {profile['role']}, {profile['place']}", share("name"))
    # GitHub renames anchors to "user-content-...". Chrome and Safari only jump if the link uses that full name.
    hero += "".join(link(f"#user-content-{target}", picture(f"hero/{key}", f"{key.capitalize()}: {text}", share(key))) for key, (target, text) in sections.items())
    nav = "".join(link(l["url"], picture(f"nav/{l['id']}", l["label"], "25%")) for l in profile["links"])
    results = "; ".join(f"{c['rank']}, {c['title']}" for c in contests)
    wins, podiums = sum(c["rank"] == "1st" for c in contests), sum(c["rank"] in ("1st", "2nd", "3rd") for c in contests)
    stack = "; ".join(f"{g['group']}: {', '.join(g['items'])}" for g in profile["stack"])
    earned = ", ".join(b["name"] + (f" (tier {b['tier']})" if b["tier"] > 1 else "") for b in badges)

    logs = "\n\n".join(details(f"<b>{escape(c['rank'])}</b> · {escape(c['title'])}", c["description"] + c.get("links", []),
                               f"\n\n<sub>{escape(c['project'])} · {c['date']}</sub>") for c in contests)
    # two tiles per row, a last single one takes the whole row
    share_of = lambda i, count: "100%" if i == count - 1 and i % 2 == 0 else "50%"
    items, repos = profile["projects"], public_repos(github)
    cards = "".join(link(p["url"], picture(f"projects/{p['id']}", f"{p['title']}: {p['text']}", share_of(i, len(items)))) for i, p in enumerate(items))
    code = "".join(link(f"https://github.com/{profile['login']}/{r['name']}", picture(f"repositories/{r['name']}", r["name"], share_of(i, len(repos)))) for i, r in enumerate(repos))
    honors = "; ".join(f"{c['project']}, {c['event']}, {c['place']}, {c['date']}" for c in contests)

    blocks = [
        "<!-- Written by scripts/generate_readme.py. Edit the files in data/ instead of this page. See SETUP.md. -->",
        row(hero, "<br>", nav, "<br>", anchor("competition-results"),
            picture("competitions/results", f"{len(contests)} competitions, {wins} wins, {podiums} podiums. {results}")),
        f"<details>\n<summary><b>Mission logs</b>: open the competition entries</summary>\n<br>\n\n{logs}\n\n</details>",
        row(anchor("tech-stack"), picture("stack/tech-stack", f"Tech stack. {stack}"), "<br>",
            link(profile["site"], picture("contribution-orbit", f"Contribution orbit: {github['contributions_365']:,} contributions in the last 365 days, one square per day")), "<br>",
            link(profile["site"], picture("nav/explore", "Explore Interactive Version")), "<br>",
            link(f"https://github.com/{profile['login']}?tab=repositories", picture(
                "statistics/telemetry", f"{github['public_repositories']} public repositories, {github['contributions_365']:,} contributions in 365 days, "
                                        f"{github['stars']} stars, {github['pull_requests']} public pull requests, {github['streak']} day streak")), "<br>",
            link(f"https://github.com/{profile['login']}?tab=achievements", picture("badges/mission-badges", f"GitHub achievements: {earned}")), "<br>",
            anchor("awards"), picture("awards/awards", f"Honors and awards. {honors}"), "<br>",
            anchor("projects"), picture("projects/heading", "Projects"), "<br>", cards, "<br>",
            picture("repositories/heading", "Public repositories"), "<br>", code),
    ]
    write(os.path.join(ROOT, "README.md"), "\n\n".join(blocks) + "\n")


if __name__ == "__main__":
    main()
