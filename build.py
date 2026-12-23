"""Builds index.html for dionousgames.github.io from the public pages of dionous.com (art, first words of each page, store links).

    python build.py SOURCE_DIR     SOURCE_DIR holds <slug>.html, saved copies of https://www.dionous.com/<slug>/
"""
import html
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
# order on the page: what the home page of dionous.com features first
GAMES = ["uncle-lees-cookbook", "cult-vacui", "neon-hearts-city", "theropods", "mutants-ate-my-carrots", "watch-over-christmas",
         "not-another-weekend", "murder-on-space-station-52", "enypnion-redreamed", "yet-another-hero-story", "neyyah",
         "the-other-side-of-the-wall", "the-adventures-of-tango-rio", "mike-tyler", "deep-siren", "red-moon-kingdom",
         "inner-voice", "sleepytime-village", "a-little-less-desperation", "escape-from-8-bit-high", "overtime-at-holidays",
         "midnight-saturn", "twilight-oracle", "blood-nova", "devils-hideout", "the-corruption-within", "the-hand-of-glory",
         "roots-in-the-sky-the-hand-of-glory-2"]
STORES = [("store.steampowered.com", "Steam"), ("nintendo.com", "Switch"), ("store.playstation.com", "PlayStation"),
          ("xbox.com", "Xbox"), ("apps.apple.com", "iOS"), ("play.google.com", "Android"), ("itch.io", "itch.io")]


def shorten(text, limit=150):
    text = re.sub(r"\s+", " ", text.replace("​", "")).strip()
    if len(text) <= limit:
        return text
    first = re.match(r"(.{40,%d}?[.!?])(\s|$)" % limit, text)
    return first.group(1) if first else text[:limit].rsplit(" ", 1)[0] + "…"


def read(src, slug):
    page = open(os.path.join(src, slug + ".html"), encoding="utf-8", errors="replace").read()
    title = html.unescape(re.findall(r"<title>(.*?)</title>", page, re.S)[0]).split("|")[-1].strip()
    art = re.findall(r"https://www\.dionous\.com/wp-content/uploads/[^\"'\s)]+?-1024x\d+\.(?:jpg|png|webp)", page)
    body = re.sub(r"<(script|style|noscript|header|footer|nav).*?</\1>", " ", page, flags=re.S)
    paras = [html.unescape(re.sub(r"<[^>]+>", "", p)).strip() for p in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S)]
    blurb = shorten(next((p for p in paras if len(p) > 50), ""))
    links = {}
    for url in re.findall(r'href="(https://[^"]+)"', page):
        url = html.unescape(url)
        for host, label in STORES:
            if host in url.split("/")[2] and label not in links and ("/app" in url or "/products/" in url or "/games/" in url or "concept" in url or "itch.io/" in url):
                links[label] = url
    return title, art[0] if art else None, blurb, [(label, links[label]) for _, label in STORES if label in links]


def picture(slug, url):
    name = f"img/{slug}.{url.rsplit('.', 1)[1]}"
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=40) as r, open(path, "wb") as f:
            f.write(r.read())
    return name


def card(src, slug):
    title, art, blurb, links = read(src, slug)
    e = html.escape
    img = f'<img src="{picture(slug, art)}" alt="" loading="lazy" width="1024" height="438">' if art else ""
    stores = "".join(f'<a href="{e(u)}" rel="noopener">{e(label)}</a>' for label, u in links)
    return (f'<article><a class="art" href="https://www.dionous.com/{slug}/">{img}</a><h3>{e(title)}</h3><p>{e(blurb)}</p>'
            f'<div class="stores">{stores}<a class="more" href="https://www.dionous.com/{slug}/">Details</a></div></article>')


def main(src):
    cards = "\n".join(card(src, s) for s in GAMES)
    page = open(os.path.join(HERE, "template.html"), encoding="utf-8").read().replace("{{games}}", cards).replace("{{count}}", str(len(GAMES)))
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8", newline="\n").write(page)
    print("index.html:", len(GAMES), "games")


main(sys.argv[1])
