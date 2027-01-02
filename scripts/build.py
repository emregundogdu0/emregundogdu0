"""Draws everything again from the files in data/. Usage: python scripts/build.py"""
import check
import generate_badges
import generate_hero
import generate_orbit
import generate_readme
import generate_sections
import generate_site
import generate_statistics

for step in (generate_hero, generate_statistics, generate_orbit, generate_sections, generate_badges, generate_readme, generate_site, check):
    step.main()
