"""Checks the finished profile before it is committed. Ends with an error if something is wrong."""
import os
import re
import sys
import xml.etree.ElementTree as ET

from orbital import ASSETS, ROOT, load

LIMIT = 2_600_000  # bytes per picture


def main():
    problems, count = [], 0
    for folder, _, files in os.walk(ASSETS):
        for name in files:
            path = os.path.join(folder, name)
            if name.endswith(".svg"):
                count += 1
                with open(path, encoding="utf-8") as file:
                    text = file.read()
                try:
                    ET.fromstring(text)
                except ET.ParseError as error:
                    problems.append(f"{name}: broken SVG, {error}")
                if re.search(r"<script|\bon\w+=|<foreignObject|(?:href|src)=\"https?:", text):
                    problems.append(f"{name}: contains something GitHub blocks")
                if re.search(r"[\s\"(:,;](?:nan|inf)[\s\",;)]", text):
                    problems.append(f"{name}: contains a broken number")
                if len(text) > LIMIT:
                    problems.append(f"{name}: {len(text)} bytes is too large")
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as file:
        readme = file.read()
    for path in re.findall(r'(?:src|srcset)="([^"]+)"', readme):
        if not os.path.exists(os.path.join(ROOT, path)):
            problems.append(f"README: {path} is missing")
    names = set(re.findall(r'<a name="([^"]+)"', readme))
    problems += [f"README: #{a} leads nowhere" for a in re.findall(r'href="#(?:user-content-)?([^"]+)"', readme) if a not in names]
    github = load("github.json")
    if sum(d["count"] for d in github["days"]) != github["contributions_365"] or len(github["days"]) != 365:
        problems.append("github.json: days and total do not match")
    for folder, _, files in os.walk(ROOT):
        if ".git" in folder.split(os.sep):
            continue
        for name in files:
            if name.endswith((".py", ".json", ".md", ".yml", ".js", ".html", ".css", ".svg")):
                with open(os.path.join(folder, name), encoding="utf-8") as file:
                    if re.search(r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}", file.read()):
                        problems.append(f"{name}: contains an access token")
    if problems:
        raise SystemExit("\n".join(problems))
    print(f"{count} pictures, README links, data and secrets: all good")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
