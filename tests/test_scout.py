#!/usr/bin/env python3
"""Checks scout.py without the internet: every source answers with a small recorded sample.  python3 tests/test_scout.py
   python3 tests/test_scout.py --live   also asks the real sources, one by one."""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "skills", "motion-director", "scripts")
sys.path.insert(0, SCRIPTS)
import scout  # noqa: E402

bad = []


def check(name, ok, detail=""):
    print(("  ok    " if ok else "  WRONG ") + name + ("" if ok else f"   {detail}"))
    if not ok:
        bad.append(name)


def refuses(f, *a, kinds=(ValueError,)):
    try:
        f(*a)
        return False
    except kinds:
        return True


def made(*args):
    """A small real file, made by ffmpeg."""
    return subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *args, "-"], capture_output=True, stdin=subprocess.DEVNULL).stdout


PNG = made("-f", "lavfi", "-i", "color=0xd8d0c0:s=1200x900,drawbox=400:300:400:300:0x203040:fill", "-frames:v", "1", "-c:v", "png", "-f", "image2pipe")
BUSY = made("-f", "lavfi", "-i", "testsrc=s=1200x900", "-frames:v", "1", "-c:v", "png", "-f", "image2pipe")
OGG = made("-f", "lavfi", "-i", "sine=f=500:d=0.4", "-c:a", "flac", "-f", "ogg")
SVG = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M4 12h16"/></svg>'

ANSWERS = {   # address: what comes back (cut down from real answers of 23 December 2026)
    "api.openverse.org/v1/images": {"results": [
        {"title": "Red telephone", "url": "https://img.test/a.png", "creator": "Ada", "license": "by", "license_version": "2.0", "foreign_landing_url": "https://page.test/a", "source": "flickr", "width": 1200, "height": 900, "thumbnail": "https://img.test/a.png"},
        {"title": "Not for sale", "url": "https://img.test/b.png", "creator": "Bo", "license": "by-nc", "license_version": "4.0", "foreign_landing_url": "https://page.test/b", "source": "flickr", "width": 1200, "height": 900, "thumbnail": "https://img.test/a.png"},
        {"title": "Share it", "url": "https://img.test/c.png", "creator": "Cy", "license": "by-sa", "license_version": "4.0", "foreign_landing_url": "https://page.test/c", "source": "flickr", "width": 1200, "height": 900, "thumbnail": "https://img.test/a.png"},
        {"title": "Tiny", "url": "https://img.test/d.png", "creator": "Di", "license": "cc0", "license_version": "1.0", "foreign_landing_url": "https://page.test/d", "source": "flickr", "width": 300, "height": 200, "thumbnail": "https://img.test/a.png"},
        {"title": "A telephone beside a corpse", "url": "https://img.test/h.png", "creator": "Hy", "license": "cc0", "license_version": "1.0", "foreign_landing_url": "https://page.test/h", "source": "flickr", "width": 1200, "height": 900, "thumbnail": "https://img.test/a.png"}]},
    "commons.wikimedia.org": {"query": {"pages": {"7": {"title": "File:Old telephone.jpg", "index": 1, "imageinfo": [{"url": "https://img.test/busy.png", "thumburl": "https://img.test/busy.png", "width": 2000, "height": 1500, "descriptionurl": "https://page.test/e",
        "extmetadata": {"Artist": {"value": "<a href='x'>Eve &amp; Co</a>"}, "LicenseShortName": {"value": "CC BY 4.0"}, "Restrictions": {"value": "personality"}}}]}}}},
    "wordpress.org/photos": [{"photo-thumbnail-url": "https://pd.w.org/2026/11/abc.123-300x225.jpg", "content": {"rendered": "<p>A desk&hellip; with a telephone</p>"}, "link": "https://page.test/f", "_embedded": {"author": [{"name": "Femi"}]}}],
    "api.si.edu": {"response": {"rows": [{"title": "Wall telephone", "content": {"descriptiveNonRepeating": {"data_source": "A museum", "record_link": "https://page.test/g", "online_media": {"media": [{"idsId": "X-1", "usage": {"access": "CC0"}, "width": 3000, "height": 2000}]}}}},
                                         {"title": "A chair", "content": {"descriptiveNonRepeating": {"online_media": {"media": [{"idsId": "X-2", "usage": {"access": "CC0"}}]}}}}]}},
    "wellcomecollection.org": OSError("down for repairs"),
    "clevelandart.org": {"data": []}, "metmuseum.org": {"objectIDs": None}, "images-api.nasa.gov": {"collection": {"items": []}},
    "incompetech.com": [{"title": "Sunny Walk", "filename": "Sunny Walk.mp3", "length": "00:02:10", "bpm": "100", "feel": "Bright, Uplifting", "instruments": "Piano, Bass", "description": "", "isrc": "X1"},
                        {"title": "Crypt", "filename": "Crypt.mp3", "length": "00:03:00", "bpm": "60", "feel": "Dark, Eerie", "instruments": "Organ", "description": ""},
                        {"title": "Tiny Sting", "filename": "Tiny.mp3", "length": "00:00:09", "bpm": "100", "feel": "Bright, Uplifting", "instruments": "Piano", "description": ""}],
    "ccmixter.org": OSError("busy"), "ourworldindata.org/api": {"results": []},
    "api.worldbank.org/v2/country": [{}, [{"id": i, "iso2Code": i[:2], "name": n, "region": {"value": "Africa"}} for i, n in (("NGA", "Nigeria"), ("GHA", "Ghana"))]],
    "ourworldindata.org/grapher/sun.metadata.json": {"chart": {"title": "Sun hours", "citation": "A bureau (2026)"}, "columns": {"sun_hours": {"citationShort": "A bureau (2026)", "shortUnit": "h", "descriptionShort": "Hours of sun"}}},
    "world-atlas": {"transform": {"scale": [1, 1], "translate": [0, 0]},     # one country in the middle, one across the date line
        "arcs": [[[0, 0], [20, 0], [0, 20], [-20, 0], [0, -20]], [[175, -20], [0, 5], [-353, 0], [0, -5], [353, 0]]],
        "objects": {"countries": {"geometries": [{"type": "Polygon", "id": "566", "arcs": [[0]], "properties": {"name": "Middle"}}, {"type": "Polygon", "id": "242", "arcs": [[1]], "properties": {"name": "Edge"}}, {"type": "Polygon", "id": "010", "arcs": [[0]], "properties": {"name": "Antarctica"}}]}}},
    "i18n-iso-countries": [["NG", "NGA", "566"], ["FJ", "FJI", "242"]],
    "api.openverse.org/v1/audio": {"results": [{"title": "Knock", "url": "https://img.test/knock.ogg", "creator": "Kit", "license": "cc0", "license_version": "1.0", "foreign_landing_url": "https://page.test/k", "source": "freesound", "duration": 400}]},
    "api.iconify.design": {"icons": ["good:home", "good:home-outline", "bad:home", "half:home"], "collections": {"good": {"name": "Good", "author": {"name": "G"}, "license": {"spdx": "MIT"}}, "bad": {"name": "Bad", "license": {"spdx": "CC-BY-NC-4.0"}}, "half": {"name": "Half", "license": {"spdx": "ISC"}}}},
}
asked = []


def fake_ask(url, headers=None, raw=False, days=1):
    asked.append(url)
    for k, v in ANSWERS.items():
        if k in url:
            if isinstance(v, Exception):
                raise v
            return v
    raise OSError("not in the samples: " + url)


TABLE = b"entity,code,year,sun_hours\nNigeria,NGA,2020,6.5\nNigeria,NGA,2021,6.75\nWorld,OWID_WRL,2021,5\nNowhere,,2021,\n"


def fake_fetch(url, *a, **k):
    if ".csv" in url:
        asked.append(url)
        return TABLE
    return {"a.png": PNG, "busy.png": BUSY, "knock.ogg": OGG, "home.svg": SVG}.get(urllib.parse.urlsplit(url).path.rsplit("/", 1)[-1], PNG)


def said(f, *a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            f(*a)
        except SystemExit as e:
            out.write(str(e.code))
    return out.getvalue()


def offline(d):
    os.environ.pop("PEXELS_API_KEY", None)
    os.environ.pop("PIXABAY_API_KEY", None)
    os.environ.pop("FREESOUND_API_KEY", None)

    rules = {"CC0 1.0": "free", "Public domain": "free", "CC BY 4.0": "credit", "by": "credit", "CC BY-SA 3.0": "share", "CC BY-NC 4.0": None, "CC BY-ND 2.0": None, "CC-BY-NC-SA-4.0": None, "MIT": "free", "OFL-1.1": "free", "Apache-2.0": "free",
             "All rights reserved": None, "Fair use": None, "": None, None: None, "http://creativecommons.org/licenses/by/3.0/": "credit", "http://creativecommons.org/publicdomain/zero/1.0/": "free", "Creative Commons Attribution-ShareAlike 2.0": "share", "Attribution Noncommercial (3.0)": None, "GPL-3.0": None}
    wrong = {k: scout.rule(k) for k, v in rules.items() if scout.rule(k) != v}
    check(f"{len(rules)} licences are read correctly, unknown ones refused", not wrong, wrong)

    check("addresses inside a private network are refused", all(refuses(scout.check, u) for u in ("http://127.0.0.1/x", "http://169.254.169.254/latest", "https://10.0.0.1/", "http://[::1]/", "file:///etc/passwd", "ftp://example.com/x", "http://localhost/")))
    check("files are known by their content", [scout.sniff(x) for x in (PNG, OGG, SVG, b"\xff\xd8\xff\xe0", b"RIFF1234WAVEfmt ", b"\0\0\0\x18ftypmp42", b"<html>", b"#!/bin/sh")] == ["png", "ogg", "svg", "jpg", "wav", "mp4", None, None])
    check("an SVG with a script in it is refused", all(refuses(scout.sniff, x) for x in (b"<svg><script>x</script></svg>", b"<svg onload='x()'></svg>", b"<svg><image href='https://spy.test/a.png'/></svg>", b'<?xml version="1.0"?><!DOCTYPE svg [<!ENTITY a "b">]><svg/>')))
    a, b, c = scout.store(d, "../../etc/Naïve  Name!", "png", b"one"), scout.store(d, "../../etc/Naïve  Name!", "png", b"two"), scout.store(d, "../../etc/Naïve  Name!", "png", b"one")
    check("names are safe, nothing is overwritten", os.path.dirname(a) == d and os.path.basename(a) == "etc-na-ve-name.png" and b != a and c == a, (a, b, c))
    font = os.path.join(HERE, "..", "examples", "a-dot-can", "InstrumentSans.ttf")
    have = scout.letters(open(font, "rb").read())
    check("the letters of a font are known", all(ord(x) in have for x in "Aaz09é") and ord("字") not in have and ord("Ƙ") not in have)
    check("colours in every notation", [scout.hexed(x) for x in ("#fff", "#1e5b3f80", "rgb(255 0 0)", "hsl(120, 100%, 25%)", "oklch(1 0 0)", "oklch(62.8% 0.2577 29.23)", "none")] == ["#ffffff", "#1e5b3f", "#ff0000", "#008000", "#ffffff", "#ff0000", None], [scout.hexed(x) for x in ("#fff", "oklch(62.8% 0.2577 29.23)")])
    square = {"transform": {"scale": [1, 1], "translate": [10, 20]}, "arcs": [[[0, 0], [4, 0], [0, 4]], [[0, 0], [0, 4], [4, 0]]], "objects": {"countries": {"geometries": [{"type": "Polygon", "arcs": [[0, -2]], "properties": {"name": "Squaria"}}]}}}
    ring = next(scout.untangle(square, "countries"))["geometry"]["coordinates"][0][0]
    check("map shapes are untangled", ring == [(10, 20), (14, 20), (14, 24), (10, 24), (10, 20)], ring)

    scout.ask, scout.fetch = fake_ask, fake_fetch
    m = os.path.join(d, "m")
    text, once = said(scout.search, "pictures", "old telephone", {"to": m}), sum("openverse" in u for u in asked)
    items = json.load(open(os.path.join(m, ".scout.json")))["items"]
    names = [i["title"] for i in items]
    check("pictures: only what may be used, and only large ones", sorted(names) == ["A desk… with a telephone", "Old telephone", "Red telephone", "Wall telephone"], names)
    check("nothing upsetting by surprise, only when it is asked for", not any("corpse" in n for n in names) and "corpse" in said(scout.search, "pictures", "telephone corpse", {"to": os.path.join(d, "asked")}))
    check("a source that is down is named and does no harm", "did not answer: Wellcome Collection" in text, text)
    check("museum pieces about something else are left out", "A chair" not in names)
    check("a search is about the thing, not about its last word", [scout.thing(x)[-1] for x in ("round loaf from above", "rain on a window", "Lagos", "in the rain", "two slices of bread", "field of wheat", "hands of a potter")] == ["loaf", "rain", "lagos", "rain", "bread", "wheat", "hands"])
    check("words are dropped one step at a time", scout.steps("round sourdough loaf from above") == ["round sourdough loaf from above", "round sourdough loaf", "sourdough loaf", "loaf"] and scout.steps("Lagos") == ["Lagos"], scout.steps("Lagos"))
    few = lambda q, o: [q] * (5 if q == "loaf" else 1)
    check("few results: ask again with fewer words, best matches first", list(scout.loosen(few)("old loaf", {})) == ["old loaf"] + ["loaf"] * 5 and list(scout.loosen(few, 1)("old loaf", {})) == ["old loaf"])
    drawer, ANSWERS["categorymembers"] = ANSWERS.pop("commons.wikimedia.org"), None
    ANSWERS["generator=search"], ANSWERS["categorymembers"] = OSError("busy"), drawer
    check("the word search is overloaded: the drawer with that name is opened", [i["title"] for i in scout.commons("old telephone", {})] == ["Old telephone"] and "Category%3AOld+telephones" in asked[-4] + asked[-1], asked[-4:])
    del ANSWERS["generator=search"], ANSWERS["categorymembers"]
    ANSWERS["commons.wikimedia.org"] = drawer
    check("makers' names are cleaned", next(i for i in items if i["title"] == "Old telephone")["by"] == "Eve & Co")
    check("the full picture is asked for, not its small copy", next(i for i in items if i["from"] == "WordPress Photos")["file"].endswith("/abc.123.jpg"))
    check("a numbered picture of the results is made", os.path.getsize(os.path.join(m, "look.png")) > 5000)
    check("one search asks Openverse once", once == 1, once)
    said(scout.search, "pictures", "old telephone", {"to": m, "share": True})
    check("share-alike only when asked for", "Share it" in [i["title"] for i in json.load(open(os.path.join(m, ".scout.json")))["items"]])
    said(scout.search, "pictures", "old telephone", {"to": m, "plain": True})
    plain = [i["title"] for i in json.load(open(os.path.join(m, ".scout.json")))["items"]]
    check("--plain keeps pictures with an even background", "Red telephone" in plain and "Old telephone" not in plain, plain)

    text = said(scout.search, "music", "hopeful", {"to": m, "seconds": "60"})
    songs = json.load(open(os.path.join(m, ".scout.json")))["items"]
    check("music fits the feeling and the length", songs[0]["title"] == "Sunny Walk" and not {"Crypt", "Tiny Sting"} & {s["title"] for s in songs}, songs)
    check("too few results: the reserve is asked", any("v1/audio" in u for u in asked))

    said(scout.search, "icons", "home", {"to": m})
    got = [i["title"] for i in json.load(open(os.path.join(m, ".scout.json")))["items"]]
    check("icons: exact name first, no icons that forbid business use", got[0] in ("good:home", "half:home") and "bad:home" not in got, got)

    said(scout.search, "pictures", "old telephone", {"to": m})
    n = str(1 + names.index("Red telephone"))
    text = said(scout.take, [n], {"to": m, "as": "Hero Phone"})
    book, note = json.load(open(os.path.join(m, "credits.json"))), open(os.path.join(m, "CREDITS.md")).read()
    check("a picture is fetched and credited", os.path.isfile(os.path.join(m, "hero-phone.png")) and '"Red telephone" by Ada, CC BY 2.0, https://page.test/a (changed)' in note, text + note)
    text = said(scout.take, ["99", "x"], {"to": m})
    check("numbers that don't exist are explained", "no result 99" in text and "no result x" in text, text)
    said(scout.take, [n], {"to": m, "as": "Hero Phone"})
    check("taking it again doesn't make a second copy or credit", len(json.load(open(os.path.join(m, "credits.json")))) == len(book) == 1)

    sun = {"kind": "data", "from": "Our World in Data", "title": "Sun hours", "by": "x", "licence": "CC BY 4.0", "rule": "credit", "page": "https://page.test/sun", "file": "owid:sun"}
    with open(os.path.join(m, ".scout.json"), "w") as f:
        json.dump({"kind": "data", "asked": "sun", "items": [sun]}, f)
    text = said(scout.take, ["1"], {"to": m, "as": "sunny", "places": "all"})
    got = json.load(open(os.path.join(m, "sunny.json")))
    check("data: every place, exact values, codes, unit and source", got["series"] == {"Nigeria": [[2020, 6.5], [2021, 6.75]], "World": [[2021, 5.0]]} and got["codes"]["Nigeria"] == "NGA" and got["unit"] == "h" and got["source"] == "A bureau (2026)", got)
    url = next(u for u in asked if ".csv" in u)
    check("data: --places all asks for the full table", "csvType=full" in url and "country=" not in url, url)
    said(scout.take, ["1"], {"to": m, "as": "sunny-two", "places": "NGA,Ghana"})
    url = [u for u in asked if ".csv" in u][-1]
    check("data: chosen places come with all their years, not as the one year of a map", "country=NGA~GHA" in url and "tab=chart" in url and "time=earliest..latest" in url, url)
    check("data: the name you gave, the table beside it, the credit written", os.path.isfile(os.path.join(m, "sunny.csv")) and "A bureau (2026)" in open(os.path.join(m, "CREDITS.md")).read())
    said(scout.make_map, "world", {"to": m})
    world = json.load(open(os.path.join(m, "map-world.json")))
    spots = {p["name"]: p for p in world["places"]}
    width = lambda p: (lambda xs: max(xs) - min(xs))([float(x.split(" ")[0]) for x in p["path"][1:-1].split("L")])
    check("map: codes to put it together with a table, no Antarctica", {n: p.get("code") for n, p in spots.items()} == {"Middle": "NGA", "Edge": "FJI"}, spots.keys())
    check("map: a country across the date line stays in one piece", width(spots["Edge"]) < width(spots["Middle"]), (width(spots["Edge"]), width(spots["Middle"])))
    check("map: larger is larger, in its true shape", 0 < spots["Middle"]["x"] < spots["Edge"]["x"] <= 1000)

    home = os.path.join(d, "project")
    os.makedirs(os.path.join(home, "src"))
    os.makedirs(os.path.join(home, "node_modules", "x"))
    for path, text in (("src/theme.css", ":root{--primary:#1e5b3f;--background:hsl(40 20% 96%)} h1{font-family:'Fraunces',serif;color:#1e5b3f} a{color:#1e5b3f}"), ("node_modules/x/x.css", "a{color:#ff00ff}"), (".env", "SECRET=#abcdef"), (".env.css", "a{color:#abcdef}"),
                       ("logo.svg", SVG.decode()), ("package.json", '{"name":"kiosk","description":"Pay the bus with your phone"}')):
        with open(os.path.join(home, path), "w") as f:
            f.write(text)
    text = said(scout.brand, home, {"to": m})
    got = json.load(open(os.path.join(m, "brand", "brand.json")))
    check("a brand is read from a folder", got["colours"]["accents"] == ["#1e5b3f"] and got["fonts"] == ["Fraunces"] and got["logos"][0].endswith("logo.svg") and got["words"]["title"] == "kiosk", got)
    check("hidden files and other people's code are not read", "abcdef" not in json.dumps(got) and "ff00ff" not in json.dumps(got))
    check("nothing found is said plainly", "Nothing found" in said(scout.search, "data", "zzz", {"to": m}))


def live(d):
    for kind, words, o in (("pictures", "market", {}), ("video", "city", {}), ("sounds", "door", {}), ("music", "calm", {}), ("icons", "home,search", {}), ("fonts", "elegant", {"text": "Ẹ kú àárọ̀"}), ("data", "population", {}), ("refs", "card", {})):
        text = said(scout.search, kind, words, {"to": d, "n": "8", **o})
        n = len(json.load(open(os.path.join(d, ".scout.json")))["items"])
        check(f"live {kind}: {n} results", n >= 2, text[-300:])
        for line in text.splitlines():
            if "did not answer" in line:
                print("         " + line.strip())


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        folder = os.path.realpath(folder)
        live(folder) if "--live" in sys.argv else offline(folder)
    print(f"\n{len(bad)} wrong" if bad else "\nall right")
    sys.exit(1 if bad else 0)
