eKantipur Scraper

A small Python scraper built with Playwright that pulls the latest entertainment news and the "Cartoon of the Day" from ekantipur.com, Nepal's popular online news portal, and saves the results to a JSON file.

What it scrapes
Entertainment news — the top 5 articles from the Entertainment section, each with:
title
image_url
category
author
Cartoon of the Day — from the homepage, with:
title
image_url
author (parsed out of the Nepali caption, e.g. "<name>को कार्टुन")

The scraped data is written to output.json.

Tech stack
Python 3.11+
Playwright (sync API, headless Chromium)
uv for dependency management (see uv.lock)
