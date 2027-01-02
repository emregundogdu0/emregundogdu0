"""Collects public GitHub numbers into data/github.json.

Usage: GITHUB_TOKEN=... python scripts/fetch_github_data.py
Standard library only.

Rules:
- Only public data and the total that GitHub itself shows on the public profile.
- If any request fails, nothing is written and the script ends with an error,
  so the last good pictures stay online.
- If nothing changed and the last update is less than a day old, nothing is
  written either, so there is no needless commit.
"""
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone

from orbital import load, parse_time, save_json

REFRESH_HOURS = 24
KNOWN_BADGES = ("Pull Shark", "Quickdraw", "Pair Extraordinaire", "YOLO", "Galaxy Brain", "Starstruck",
                "Arctic Code Vault Contributor", "Public Sponsor")
QUERY = """query($login:String!){user(login:$login){
  contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
  repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER){totalCount nodes{
    name isFork createdAt stargazerCount primaryLanguage{name} languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
  %s}}"""


def request(url, token=None, body=None):
    headers = {"User-Agent": "orbital-profile", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body else None
    with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=30) as response:
        return response.read().decode("utf-8")


def graphql(login, token, first_year):
    # one alias per year, because GitHub answers at most one year at a time
    years = " ".join(f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z"){{totalCommitContributions}}'
                     for y in range(first_year, datetime.now(timezone.utc).year + 1))
    answer = json.loads(request("https://api.github.com/graphql", token, {"query": QUERY % years, "variables": {"login": login}}))
    if answer.get("errors") or not answer.get("data", {}).get("user"):
        raise ValueError(f"GraphQL error: {answer.get('errors')}")
    return answer["data"]["user"]


def search(kind, query, token, extra=""):
    return json.loads(request(f"https://api.github.com/search/{kind}?q={urllib.parse.quote(query)}&per_page=5{extra}", token))


def streaks(days):
    """Current and longest run of active days. A quiet today does not end the current run yet."""
    counts = [d["count"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    if counts and not counts[-1]:
        counts.pop()
    current = 0
    while counts and counts.pop():
        current += 1
    return current, longest


def languages(repos):
    total = {}
    for repo in repos:
        if not repo["isFork"]:
            for edge in repo["languages"]["edges"]:
                total[edge["node"]["name"]] = total.get(edge["node"]["name"], 0) + edge["size"]
    size = sum(total.values())
    return [{"name": k, "share": round(v / size * 100, 1)} for k, v in sorted(total.items(), key=lambda i: -i[1])] if size else []


def read_badges(login):
    """GitHub has no API for achievements, so this reads the public page."""
    page = request(f"https://github.com/{login}?tab=achievements")
    found = []
    for name, rest in re.findall(r'class="achievement-badge-card"[^>]*>.*?<h3[^>]*>(.*?)</h3>(.*?)</summary>', page, re.S):
        tier = re.search(r">\s*x(\d+)\s*</span>", rest)
        found.append({"name": html.unescape(name).strip(), "tier": int(tier.group(1)) if tier else 1})
    if not found:
        raise ValueError("no achievements on the page")
    return found


def update_badges(login):
    config = load("achievements.json")
    if config.get("mode") != "auto":
        return
    try:
        found = read_badges(login)
    except (OSError, ValueError) as error:
        print(f"Achievements not readable ({error}), keeping data/achievements.json")
        return
    for badge in found:
        if badge["name"] not in KNOWN_BADGES:
            print(f"No own patch for '{badge['name']}' yet, it gets the neutral one")
    if found != config["achievements"]:
        config["achievements"] = found
        save_json("achievements.json", config)


def collect(login, token):
    created = json.loads(request(f"https://api.github.com/users/{login}", token))["created_at"]
    user = graphql(login, token, int(created[:4]))
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [{"date": d["date"], "count": d["contributionCount"]} for w in weeks for d in w["contributionDays"]][-365:]
    if len(days) != 365 or any(date.fromisoformat(b["date"]) - date.fromisoformat(a["date"]) != timedelta(1) for a, b in zip(days, days[1:])):
        raise ValueError("the contribution calendar is not a complete year")
    repos = user["repositories"]["nodes"]
    commits = search("commits", f"author:{login} is:public", token, "&sort=author-date&order=desc")["items"]
    last = next((c for c in commits if not c["repository"]["private"]), None)
    pulls = search("issues", f"author:{login} type:pr is:public", token)["total_count"]
    current, longest = streaks(days)
    return {
        "login": login,
        "member_since": created[:10],
        "public_repositories": user["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos if not r["isFork"]),
        "pull_requests": pulls,
        "contributions_365": sum(d["count"] for d in days),
        "active_days": sum(d["count"] > 0 for d in days),
        "streak": current,
        "longest_streak": longest,
        "public_commits": sum(v["totalCommitContributions"] for k, v in user.items() if re.fullmatch(r"y\d{4}", k)),
        "last_commit": {"at": parse_time(last["commit"]["author"]["date"]).strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "repository": last["repository"]["full_name"]} if last else None,
        "languages": languages(repos),
        "repositories": [{"name": r["name"], "created": r["createdAt"][:10], "language": (r["primaryLanguage"] or {}).get("name", "")} for r in repos if not r["isFork"]],
        "days": days,
    }


def main():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is missing")
    login = load("profile.json")["login"]
    old = load("github.json", {})
    update_badges(login)
    try:
        new = collect(login, token)
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"GitHub data could not be read, nothing was changed: {error}")
    now = datetime.now(timezone.utc).replace(microsecond=0)
    before = old.pop("updated_at", None)
    if old == new and before and now - parse_time(before) < timedelta(hours=REFRESH_HOURS):
        print("Nothing new since", before)
        return
    save_json("github.json", {"updated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), **new})
    print(f"{new['contributions_365']} contributions in 365 days, {new['streak']} day streak, {new['public_repositories']} public repositories")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
