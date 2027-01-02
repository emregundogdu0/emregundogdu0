"""Draws the panels that come from the files in data/: competitions, tech stack, about me and projects."""
from orbital import GREY, ORANGE, WHITE, Picture, load, measure, n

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


def about(small, profile):
    a = profile["about"]
    width, edge = (400, 8) if small else (1086, 20)
    p = Picture(width, 10, f"About me. {a['summary']} " + " ".join(f"{e['title']}, {e['detail']}, {e['period']}." for e in a["education"] + a["experience"]))
    p.heading(4 if small else 7, "About me", small)
    y = 56 if small else 92
    size = 11.5 if small else 20
    for words in wrap(a["summary"], size, width - edge * 2 - (4 if small else 20)):
        p.text(edge + (2 if small else 7), y, words, size, "mono", "#ececec")
        y += size * 1.5
    y += 2 if small else 6
    row = 37 if small else 44
    for label, entries in (("EDUCATION", a["education"]), ("EXPERIENCE", a["experience"])):
        p.rect(edge, y, 2 if small else 3, 11 if small else 15, ORANGE)
        p.text(edge + (8 if small else 12), y + (9.5 if small else 12.5), label, 9 if small else 13, "mono", GREY)
        y += 18 if small else 26
        for e in entries:
            p.rect(edge, y, width - edge * 2, row, "none", FRAME)
            now = e["period"].endswith("Present")
            x = edge + (12 if small else 20)
            p.add(f'<circle cx="{n(x)}" cy="{n(y + row / 2)}" r="{3 if small else 5}" fill="{ORANGE if now else "none"}" stroke="{ORANGE if now else "#9a9a9a"}" stroke-width="1.5"/>')
            if small:
                p.text(x + 12, y + 15.5, e["title"], 11.5, "sans")
                p.text(x + 12, y + 29, e["detail"], 9.6, "mono", "#c9c9c9")
                p.text(width - edge - 8, y + 15.5, e["period"], 8.8, "mono", GREY, "end")
            else:
                p.text(x + 22, y + 28.5, e["title"], 18, "sans")
                p.text(edge + 440, y + 28, e["detail"], 15.5, "mono", "#d8d8d8")
                p.text(width - edge - 15, y + 28, e["period"], 15, "mono", GREY, "end")
            y += row
        y += 14 if small else 20
    p.height = y
    p.save("about", f"about{'-mobile' if small else ''}.svg")


def projects(small, items):
    tail = "-mobile" if small else ""
    width, edge = (400, 8) if small else (1086, 20)
    head = Picture(width, 42 if small else 68, "Projects")
    head.heading(4 if small else 7, "Projects", small)
    head.save("projects", f"heading{tail}.svg")
    half, high = width / 2, 104 if small else 144
    for i, item in enumerate(items):
        p = Picture(half, high, f"{item['title']}: {item['text']} Open the project.")
        left = edge if i % 2 == 0 else (4 if small else 7)
        right = half - (4 if small else 7) if i % 2 == 0 else half - edge
        gap = 8 if small else 14
        p.rect(left, 1, right - left, high - gap, "none", FRAME)
        size = 11.8 if small else 21
        pad = 9 if small else 20
        room = right - left - pad * 2 - (14 if small else 26)
        size = min(size, size * room / measure(item["title"], size, "sans"))
        p.text(left + pad, 21 if small else 36, item["title"], size, "sans")
        p.arrow(right - (18 if small else 32), 20 if small else 34, 8 if small else 13, ORANGE, 1.3 if small else 2)
        small_size = 9 if small else 14.5
        for k, words in enumerate(wrap(item["text"], small_size, right - left - pad * 2)[:4]):
            p.text(left + pad, (37 if small else 62) + k * small_size * 1.38, words, small_size, "mono", "#d0d0d0")
        p.text(left + pad, high - gap - (8 if small else 14), item["tags"], 7.8 if small else 12, "mono", ORANGE)
        p.save("projects", f"{item['id']}{tail}.svg")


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
    for small in (False, True):
        competitions(small, items)
        stack(small, profile["stack"])
        about(small, profile)
        explore(small)
        projects(small, profile["projects"])


if __name__ == "__main__":
    main()
