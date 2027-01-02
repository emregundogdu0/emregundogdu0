"""Draws the panels that come from the files in data/: competitions, tech stack, awards, projects and repositories."""
import os

from orbital import ASSETS, GREY, ORANGE, WHITE, Picture, load, measure, n

FRAME = "#a8a8a8"
BARS = {"1st": 4, "2nd": 3, "3rd": 3, "4th": 2, "Finalist": 1}


def wrap(text, size, room, font="mono"):
    rows, row = [], ""
    for word in text.split():
        longer = f"{row} {word}".strip()
        if measure(longer, size, font) > room and row:
            rows.append(row)
            longer = word
        row = longer
    return rows + [row]


def competitions(small, items):
    wins = sum(c["rank"] == "1st" for c in items)
    podiums = sum(c["rank"] in ("1st", "2nd", "3rd") for c in items)
    summary = ((len(items), "Competitions"), (wins, "Wins"), (podiums, "Podiums"))
    width, edge = (400, 8) if small else (1086, 20)
    strip, row = (58, 25) if small else (87, 36.3)
    top = strip + (40 if small else 73)
    p = Picture(width, top + row * len(items) + (12 if small else 18),
                f"{len(items)} competitions, {wins} wins, {podiums} podiums. " + "; ".join(f"{c['rank']}: {c['title']}" for c in items))
    # big numbers
    if not small:
        p.line((edge, 13), (width - edge, 13), stroke="#cfcfcf", width=1.2)
    columns = (edge, 138, 268, width) if small else (edge, 406, 731, width)
    for i, (value, words) in enumerate(summary):
        x = columns[i] + ((6, 16, 16)[i] if small else (27, 52, 54)[i])
        if i:
            p.line((columns[i], 14 if small else 24), (columns[i], 46 if small else 87), stroke="#cfcfcf", width=1.2)
        end = p.text(x, 40 if small else 79, f"{value:02d}", 30 if small else 66, "sans", ORANGE)
        p.text(end + (6 if small else 24), 38 if small else 62, words, 9.6 if small else 24, "mono", "#ececec")
    p.heading(strip if small else strip + 13, "Competition results", small)
    top = top if small else top + 0
    split = width - edge - (92 if small else 182)
    for i, item in enumerate(items):
        y = top + row * i
        p.rect(edge, y, width - edge * 2, row, "none", FRAME, 1)
        size = 10.6 if small else 21.5
        base = y + row / 2 + size * .33
        room = split - edge - (16 if small else 40)
        size = min(size, size * room / measure(item["title"], size))
        p.text(edge + (8 if small else 27), base, item["title"], size, "mono", "#f2f2f2")
        size = 10.6 if small else 20.5
        p.text(width - edge - (8 if small else 15), base, item["rank"], size, "monob", WHITE, "end")
        # rank indicator: four signal bars
        for b in range(4):
            w, gap, h = (2.2, 1.5, 9) if small else (4, 3, 17)
            x = split + (8 if small else 16) + b * (w + gap)
            tall = h * (.4 + .2 * b)
            p.rect(x, y + row / 2 + h / 2 - tall, w, tall, ORANGE if b < BARS.get(item["rank"], 1) else "#3c3c3c")
    p.line((split, top), (split, top + row * len(items)), stroke=FRAME)
    p.save("competitions", f"results{'-mobile' if small else ''}.svg")


def stack(small, groups):
    names = ". ".join(f"{g['group']}: {', '.join(g['items'])}" for g in groups)
    width, edge = (400, 8) if small else (1086, 20)
    p = Picture(width, 10, f"Tech stack. {names}")
    p.heading(4 if small else 7, "Tech stack", small)
    if small:
        y = 46
        for g in groups:
            p.rect(edge, y, 2, 11, ORANGE)
            p.text(edge + 8, y + 9.5, g["group"].upper(), 9, "mono", GREY)
            y += 18
            columns = 3
            rows = -(-len(g["items"]) // columns)
            cell = (width - edge * 2) / columns
            p.rect(edge, y, width - edge * 2, rows * 30, "none", FRAME)
            for r in range(1, rows):
                p.line((edge, y + r * 30), (width - edge, y + r * 30), stroke="#5a5a5a", width=.8)
            for i, item in enumerate(g["items"]):
                x, yy = edge + cell * (i % columns), y + 30 * (i // columns)
                if i % columns:
                    p.line((x, yy + 7), (x, yy + 23), stroke="#8a8a8a", width=.8)
                p.icon(item, x + 10, yy + 7, 16)
                p.text(x + 33, yy + 19, item, 10.6)
            y += rows * 30 + 12
        p.height = y
    else:
        y, row, first = 73, 58, 238
        p.rect(edge, y, width - edge * 2, row * len(groups), "none", FRAME)
        for g in groups:
            if g is not groups[0]:
                p.line((edge, y), (width - edge, y), stroke="#6a6a6a")
            p.rect(edge, y + 14, 3, row - 28, ORANGE)
            for i, words in enumerate(wrap(g["group"].upper(), 12.5, first - 40)):
                p.text(edge + 18, y + row / 2 + 4.5 + i * 16 - (8 if len(wrap(g["group"].upper(), 12.5, first - 40)) > 1 else 0), words, 12.5, "mono", GREY)
            widths = [30 + 11 + measure(i, 16.5) for i in g["items"]]
            space = (width - edge * 2 - first - sum(widths)) / len(widths)
            x = edge + first
            for item, w in zip(g["items"], widths):
                p.line((x, y + 12), (x, y + row - 12), stroke="#a8a8a8")
                x += space / 2
                p.icon(item, x, y + row / 2 - 15, 30)
                x = p.text(x + 41, y + row / 2 + 5.5, item, 16.5) + space / 2
            y += row
        p.height = y + 18
    p.save("stack", f"tech-stack{'-mobile' if small else ''}.svg")


MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def when(item):
    """Sorts "Nov 2026" and "2026"; a year alone counts as the middle of that year."""
    *month, year = item["date"].split()
    return int(year), MONTHS.index(month[0]) + 1 if month else 6.5


def awards(small, items):
    items = sorted(items, key=when, reverse=True)
    width, edge = (400, 8) if small else (1086, 20)
    p = Picture(width, 10, "Honors and awards. " + " ".join(f"{i['project']}, {i['event']}, {i['place']}, {i['date']}." for i in items))
    p.heading(4 if small else 7, "Honors & Awards", small)
    y = 42 if small else 73
    left = edge + (24 if small else 48)
    title, sub, body = (12, 9.2, 9.2) if small else (20, 15, 15)
    for item in items:
        rows = wrap(item["description"][0], body, width - edge - left - (8 if small else 20))
        events = wrap(item["event"], sub, width - edge - left - (8 if small else 130))
        step = body * 1.45
        high = (26 if small else 44) + len(events) * step + len(rows) * step + (17 if small else 15)
        p.rect(edge, y, width - edge * 2, high, "none", FRAME)
        p.add(f'<circle cx="{n(edge + (12 if small else 24))}" cy="{n(y + (14 if small else 25))}" r="{3.2 if small else 5.5}" fill="{ORANGE if item["rank"] == "1st" else "none"}" stroke="{ORANGE}" stroke-width="1.5"/>')
        place = measure(item["place"], title * .8, "monob")
        room = width - edge - left - place - (16 if small else 40)
        size = min(title, title * room / measure(item["project"], title, "sans"))
        p.text(left, y + (18 if small else 32), item["project"], size, "sans")
        p.text(width - edge - (8 if small else 15), y + (18 if small else 32), item["place"], title * .8, "monob", ORANGE, "end")
        base = y + (32 if small else 56)
        for i, words in enumerate(events):
            p.text(left, base + i * step, words, sub, "mono", GREY)
        if small:
            p.text(left, base + len(events) * step + 1 + len(rows) * step + 2, item["date"], 8.6, "mono", "#8f8f8f")
        else:
            p.text(width - edge - 15, base, item["date"], sub, "mono", GREY, "end")
        for i, words in enumerate(rows):
            p.text(left, base + len(events) * step + (1 if small else 5) + i * step, words, body, "mono", "#dedede")
        y += high + (2 if small else 0)
    p.height = y + (10 if small else 18)
    p.save("awards", f"awards{'-mobile' if small else ''}.svg")


def tile(small, index, count, high):
    """An empty project tile; two stand side by side, a last single one takes the whole row."""
    width, edge, inner = (400, 8, 4) if small else (1086, 20, 7)
    alone = index == count - 1 and index % 2 == 0
    p = Picture(width if alone else width / 2, high, "")
    left = edge if alone or index % 2 == 0 else inner
    right = p.width - (edge if alone or index % 2 else inner)
    p.rect(left, 1, right - left, high - (8 if small else 14), "none", FRAME)
    return p, left, right


def projects(small, items):
    tail = "-mobile" if small else ""
    head = Picture(400 if small else 1086, 42 if small else 68, "Projects")
    head.heading(4 if small else 7, "Projects", small)
    head.save("projects", f"heading{tail}.svg")
    high, pad, gap = (104, 9, 8) if small else (144, 20, 14)
    for i, item in enumerate(items):
        p, left, right = tile(small, i, len(items), high)
        p.title = f"{item['title']}: {item['text']} Open the project."
        size = 11.8 if small else 21
        size = min(size, size * (right - left - pad * 2 - (14 if small else 26)) / measure(item["title"], size, "sans"))
        p.text(left + pad, 21 if small else 36, item["title"], size, "sans")
        p.arrow(right - (18 if small else 32), 20 if small else 34, 8 if small else 13, ORANGE, 1.3 if small else 2)
        small_size = 9 if small else 14.5
        for k, words in enumerate(wrap(item["text"], small_size, right - left - pad * 2)[:4]):
            p.text(left + pad, (37 if small else 62) + k * small_size * 1.38, words, small_size, "mono", "#d0d0d0")
        p.text(left + pad, high - gap - (8 if small else 14), item["tags"], 7.8 if small else 12, "mono", ORANGE)
        p.save("projects", f"{item['id']}{tail}.svg")


def repositories(small, repos):
    """One tile per public repository, straight from GitHub."""
    tail = "-mobile" if small else ""
    width, edge = (400, 8) if small else (1086, 20)
    head = Picture(width, 32 if small else 38, "Public repositories")
    head.rect(edge, 12 if small else 10, 2 if small else 3, 11 if small else 15, ORANGE)
    head.text(edge + (8 if small else 12), 21 if small else 22.5, "PUBLIC REPOSITORIES", 9 if small else 13, "mono", GREY)
    head.save("repositories", f"heading{tail}.svg")
    high, pad = (54, 9) if small else (88, 20)
    for i, repo in enumerate(repos):
        p, left, right = tile(small, i, len(repos), high)
        p.title = f"{repo['name']} on GitHub"
        mark = 13 if small else 24
        x = left + pad + mark + (7 if small else 14)
        p.icon("GitHub", left + pad, (high - (8 if small else 14)) / 2 - mark / 2, mark)
        size = 11 if small else 19
        size = min(size, size * (right - x - (22 if small else 42)) / measure(repo["name"], size, "sans"))
        p.text(x, 21 if small else 34, repo["name"], size, "sans")
        year, month, _ = repo["created"].split("-")
        p.text(x, 36 if small else 57, " · ".join(filter(None, (repo.get("language"), f"{MONTHS[int(month) - 1]} {year}"))), 8.6 if small else 13.5, "mono", GREY)
        p.arrow(right - (17 if small else 32), 19 if small else 33, 7.5 if small else 12, ORANGE, 1.3 if small else 2)
        p.save("repositories", f"{repo['name']}{tail}.svg")


def public_repos(github, limit=12):
    """Newest first, without the profile repository itself."""
    repos = [r for r in github["repositories"] if r["name"] != github["login"]]
    return sorted(repos, key=lambda r: r["created"], reverse=True)[:limit]


def clean(repos):
    """A repository that is deleted or made private must not leave its picture behind."""
    folder = os.path.join(ASSETS, "repositories")
    keep = {f"{name}{tail}.svg" for name in ["heading"] + [r["name"] for r in repos] for tail in ("", "-mobile")}
    for name in os.listdir(folder):
        if name.endswith(".svg") and name not in keep:
            os.remove(os.path.join(folder, name))


def explore(small):
    """The strip below the orbit that leads to the interactive version."""
    width, height, size = (400, 34, 11) if small else (1086, 54, 18)
    p = Picture(width, height, "Explore Interactive Version")
    words = measure("Explore Interactive Version", size)
    x = (width - words - size * 1.5) / 2
    for a, b in ((8 if small else 36, x - 16), (x + words + size * 1.5 + 16, width - (8 if small else 36))):
        p.line((a, height / 2 - 4), (b, height / 2 - 4), stroke="#5a5a5a")
    p.text(x, height / 2 - 4 + size * .33, "Explore Interactive Version", size, "mono", "#e6e6e6")
    p.arrow(x + words + size * .6, height / 2 - 4 + size * .33, size * .62, ORANGE, 1.2 if small else 1.7)
    p.save("nav", f"explore{'-mobile' if small else ''}.svg")


def main():
    profile, items = load("profile.json"), load("competitions.json")["competitions"]
    repos = public_repos(load("github.json"))
    for small in (False, True):
        competitions(small, items)
        stack(small, profile["stack"])
        awards(small, items)
        explore(small)
        projects(small, profile["projects"])
        repositories(small, repos)
    clean(repos)


if __name__ == "__main__":
    main()
