"""Gives the interactive version in docs/ the same data and pictures as the README."""
import json
import os

from orbital import ASSETS, ICONS, ROOT, load, write


def main():
    with open(os.path.join(ASSETS, "land.json"), encoding="utf-8") as file:
        land = json.load(file)
    data = {"profile": load("profile.json"), "github": load("github.json"), "competitions": load("competitions.json")["competitions"],
            "achievements": load("achievements.json")["achievements"], "icons": ICONS, "land": land}
    write(os.path.join(ROOT, "docs", "data.js"), "window.ORBITAL=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n")
    for name in ("badges/mission-badges", "statistics/telemetry"):
        for tail in ("", "-mobile"):
            with open(os.path.join(ASSETS, f"{name}{tail}.svg"), encoding="utf-8") as file:
                write(os.path.join(ROOT, "docs", "images", f"{os.path.basename(name)}{tail}.svg"), file.read())


if __name__ == "__main__":
    main()
