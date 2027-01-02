"""Draws the telemetry panel from data/github.json."""
from orbital import DIM, GREY, LINE, ORANGE, WHITE, Picture, load, measure, n, parse_time, stamp

STEP = 100  # commits per orbital milestone


def ago(seconds):
    for size, word in ((86400, "day"), (3600, "hour"), (60, "minute")):
        if seconds >= size:
            value = int(seconds // size)
            return f"{value} {word}{'s' if value > 1 else ''}"
    return "less than a minute"


def gauge(picture, x, y, width, share, height=5, ticks=10):
    picture.rect(x, y, width, height, "#242424")
    if share > 0:
        picture.rect(x, y, max(width * min(share, 1), 2), height, ORANGE)
    for i in range(ticks + 1):
        picture.line((x + width * i / ticks, y + height + 3), (x + width * i / ticks, y + height + (7 if i % 5 == 0 else 5)), stroke=LINE, width=.7)


def draw(small, g):
    updated = parse_time(g["updated_at"])
    commit = g["last_commit"]
    title = (f"GitHub telemetry: {g['public_repositories']} public repositories, {g['contributions_365']} contributions in the last 365 days, "
             f"{g['stars']} stars, {g['pull_requests']} public pull requests, {g['streak']} day streak")
    width = 400 if small else 1086
    edge, columns = (8, 2) if small else (20, 4)
    cell_w, cell_h = (width - edge * 2) / columns, 74 if small else 104
    top = 46 if small else 74
    langs = [l for l in g["languages"] if l["share"] >= .1][:5]
    wide_rows = 2 if small else 1
    low = top + cell_h * (4 // columns) + (94 if small else 118) * wide_rows
    bar_h = 78 if small else 104
    p = Picture(width, low + bar_h + (30 if small else 42), title)
    p.heading(4 if small else 7, "Telemetry", small)
    tag, big, note = (8.2, 23, 8.6) if small else (12.5, 40, 12.5)
    pad = 10 if small else 22
    frame = "#8c8c8c"

    weeks = [sum(d["count"] for d in g["days"][i:i + 7]) for i in range(len(g["days"]) % 7, len(g["days"]), 7)]
    cells = (("PUBLIC REPOSITORIES", f"{g['public_repositories']}", "owned, public only"),
             ("CONTRIBUTIONS / 365 D", f"{g['contributions_365']:,}", f"{g['active_days']} active days"),
             ("PUBLIC STARS", f"{g['stars']:,}", "received in total"),
             ("PULL REQUESTS", f"{g['pull_requests']:,}", "in public repositories"))
    for i, (name, value, hint) in enumerate(cells):
        x, y = edge + cell_w * (i % columns), top + cell_h * (i // columns)
        p.rect(x, y, cell_w, cell_h, "none", frame, 1)
        p.rect(x, y, 3 if not small else 2, cell_h, ORANGE)
        p.text(x + pad, y + (17 if small else 26), name, tag, "mono", GREY)
        end = p.text(x + pad, y + (43 if small else 67), value, big, "sans")
        p.text(x + pad, y + (61 if small else 89), hint, note, "mono", "#8f8f8f")
        if i == 1:  # one bar per week, on a root scale so quiet weeks stay visible
            peak = max(weeks) ** .5 or 1
            right = x + cell_w - pad + (4 if small else 8)
            room = min(62 if small else 96, right - end - 10)
            x1, y1 = right - room, y + (43 if small else 67)
            for w, total in enumerate(weeks):
                h = max(total ** .5 / peak * (20 if small else 30), .8)
                p.rect(x1 + w * room / len(weeks), y1 - h, room / len(weeks) * .62, h, ORANGE if w >= len(weeks) - 4 else "#8a8a8a")

    y = top + cell_h * (4 // columns)
    row_h = 94 if small else 118
    boxes = ([(edge, y, width - edge * 2), (edge, y + row_h, (width - edge * 2) / 2), (edge + (width - edge * 2) / 2, y + row_h, (width - edge * 2) / 2)] if small else
             [(edge, y, cell_w * 2), (edge + cell_w * 2, y, cell_w), (edge + cell_w * 3, y, cell_w)])
    for bx, by, bw in boxes:
        p.rect(bx, by, bw, row_h, "none", frame, 1)
    # last public commit
    x, by, bw = boxes[0]
    p.add(f'<circle class="live" cx="{n(x + pad + 4)}" cy="{n(by + (14 if small else 22))}" r="{3 if small else 4.5}" fill="{ORANGE}"/>')
    p.css.append("@keyframes live{50%{opacity:.25}}.live{animation:live 2.4s ease-in-out infinite}")
    p.text(x + pad + (13 if small else 18), by + (17 if small else 26), "LAST PUBLIC COMMIT", tag, "mono", GREY)
    if commit:
        when = parse_time(commit["at"])
        p.text(x + pad, by + (43 if small else 64), ago((updated - when).total_seconds()) + " before update", 19 if small else 29, "sans")
        p.text(x + pad, by + (61 if small else 88), stamp(commit["at"]), note, "mono", "#d0d0d0")
        name = commit["repository"].split("/")[-1] if commit["repository"].startswith(g["login"] + "/") else commit["repository"]
        p.text(x + bw - pad, by + (61 if small else 88), name[:34], note, "mono", "#d0d0d0", "end")
    else:
        p.text(x + pad, by + (43 if small else 64), "No signal", 19 if small else 29, "sans")
    if small:
        gauge(p, x + pad, by + 72, bw - pad * 2, 1 if commit else 0, 2, 30)
    # streak
    x, by, bw = boxes[1]
    p.text(x + pad, by + (17 if small else 26), "CURRENT STREAK", tag, "mono", GREY)
    end = p.text(x + pad, by + (43 if small else 64), str(g["streak"]), 23 if small else 36, "sans")
    p.text(end + 6, by + (43 if small else 64), "day" if g["streak"] == 1 else "days", 10 if small else 15, "mono", "#d0d0d0")
    gauge(p, x + pad, by + (54 if small else 78), bw - pad * 2, g["streak"] / max(g["longest_streak"], 1), 4 if small else 5, 10)
    p.text(x + pad, by + (80 if small else 103), f"longest: {g['longest_streak']} days", note - 1, "mono", "#8f8f8f")
    # milestones
    x, by, bw = boxes[2]
    done, rest = divmod(g["public_commits"], STEP)
    p.text(x + pad, by + (17 if small else 26), "ORBITAL MILESTONE", tag, "mono", GREY)
    end = p.text(x + pad, by + (43 if small else 64), f"{done:02d}", 23 if small else 36, "sans")
    p.text(end + 6, by + (43 if small else 64), f"× {STEP} commits", 10 if small else 15, "mono", "#d0d0d0")
    gauge(p, x + pad, by + (54 if small else 78), bw - pad * 2, rest / STEP, 4 if small else 5, 10)
    p.text(x + pad, by + (80 if small else 103), f"{STEP - rest} public commits to next", note - 1, "mono", "#8f8f8f")

    # languages
    p.rect(edge, low, width - edge * 2, bar_h, "none", frame, 1)
    p.text(edge + pad, low + (17 if small else 26), "MOST USED LANGUAGES", tag, "mono", GREY)
    if not small:
        p.text(width - edge - pad, low + 26, "share of code in public repositories", 12, "mono", "#8f8f8f", "end")
    tones = (ORANGE, WHITE, "#ffc38a", "#8f8f8f", "#5a5a5a")
    x, span, y = edge + pad, width - 2 * (edge + pad), low + (28 if small else 42)
    total = sum(l["share"] for l in langs) or 1
    for lang, tone in zip(langs, tones):
        w = max(span * lang["share"] / total - 2, 2)
        p.rect(x, y, w, 9 if small else 14, tone)
        x += w + 2
    x, y = edge + pad, low + (54 if small else 83)
    size = 9.4 if small else 15
    for lang, tone in zip(langs, tones):
        words = f"{lang['name']} {lang['share']:g}%"
        need = measure(words, size) + (28 if small else 52)
        if x + need > width - edge:
            x, y = edge + pad, y + 14
        p.rect(x, y - size * .68, size * .68, size * .68, tone)
        p.text(x + size * 1.1, y, words, size, "mono", "#e6e6e6")
        x += need
    p.text(edge, low + bar_h + (17 if small else 25), f"Last successful update {stamp(g['updated_at'])}", 9 if small else 13, "mono", GREY)
    p.save("statistics", f"telemetry{'-mobile' if small else ''}.svg")


def main():
    github = load("github.json")
    for small in (False, True):
        draw(small, github)


if __name__ == "__main__":
    main()
