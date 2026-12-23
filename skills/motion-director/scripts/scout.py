#!/usr/bin/env python3
"""scout.py: finds free pictures, film, music, sounds, icons, fonts, data, maps and references, and keeps the credits.

  scout.py pictures "busy market"            [--tall | --wide] [--plain]   --plain: even background, easy to cut out
  scout.py video    "rain on a window"
  scout.py sounds   "paper slide"            [--longest 3]
  scout.py music    "warm hopeful"           [--seconds 45] [--bpm 90-120] [--with piano]
  scout.py icons    "home,search,basket"     finds one set that has them all
  scout.py fonts    "round friendly"         [--text "Ƙaura Ọjọ́"]   only fonts that can write your words
  scout.py data     "life expectancy"        [--places NGA,GHA | --places all]
  scout.py map      Nigeria | world          [--level 1]
  scout.py refs     "card stack"             films and interfaces to study, never to copy
  scout.py brand    https://example.com | folder      its colours, fonts, logo and words

  scout.py take 2 5 [--as hero] [--cut] [--from 62 --for 6]      fetch results of the last search
  scout.py credits                                               what you must write under the film

  --to DIR   where files go (default: media)      --n 12   how many results      --json      --share   also share-alike licences

Run with python3 -I. Needs no account and no key. With a (free) PEXELS_API_KEY, PIXABAY_API_KEY or FREESOUND_API_KEY set, those are searched too.
Only licences that allow changes and commercial use are shown. Whatever is taken goes into credits.json and CREDITS.md.
Your search words go to the sources named in the results. Do not search for secrets or unreleased names.
"""
import csv
import hashlib
import html
import io
import ipaddress
import json
import math
import os
import re
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import filmlib as fl  # noqa: E402

# SCOUT_CONTACT: some sources give more searches to a program that says how to reach its owner. Your choice, never filled in for you
AGENT = "media-scout/1.0 (open-source command line tool" + ("; " + re.sub(r"[^\w@.:/+-]", "", os.environ["SCOUT_CONTACT"])[:80] if os.environ.get("SCOUT_CONTACT") else "") + ")"
CACHE = os.path.join(tempfile.gettempdir(), "media-scout-cache")
PACK = os.path.join(HERE, "..", "kit", "sounds", "sounds.json")
Q = urllib.parse.quote


# ---------- fetching, carefully ----------

def check(url, local=False):
    """Only the open internet: no files, no machines inside your own network."""
    u = urllib.parse.urlsplit(url)
    if u.scheme not in ("https", "http") or not u.hostname:
        raise ValueError(f"not a web address: {url[:80]}")
    for info in socket.getaddrinfo(u.hostname, u.port or 443, type=socket.SOCK_STREAM):
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        if not ip.is_global and not (local and ip.is_loopback):
            raise ValueError(f"{u.hostname} is inside a private network")
    return url


class Careful(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, new):
        check(new)
        return super().redirect_request(req, fp, code, msg, headers, new)


def trust():
    """The list of authorities that vouch for websites. Python from python.org comes without one on a Mac: use the system's."""
    ctx = ssl.create_default_context()
    for path in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt"):
        if not ctx.cert_store_stats()["x509_ca"] and not ctx.get_ca_certs() and os.path.isfile(path):
            ctx.load_verify_locations(path)
    return ctx


OPEN = urllib.request.build_opener(Careful, urllib.request.HTTPSHandler(context=trust()))


def clean(url):
    p = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit((p.scheme, p.netloc.encode("idna").decode(), Q(p.path, safe="/%:@!$&'()*+,;=~"), Q(p.query, safe="=&%/:?@!$'()*+,;~"), ""))


def fetch(url, most=30_000_000, wait=25, headers=None, local=False):
    url = check(clean(url), local)
    with OPEN.open(urllib.request.Request(url, headers={"User-Agent": AGENT, **(headers or {})}), timeout=wait) as r:
        data = r.read(most + 1)
    if len(data) > most:
        raise ValueError(f"larger than {most // 1_000_000} MB")
    return data


def end_of(url):
    """Where a web address leads after all its forwarding, every step checked."""
    with OPEN.open(urllib.request.Request(check(clean(url)), headers={"User-Agent": AGENT, "Range": "bytes=0-1"}), timeout=25) as r:
        return check(r.geturl())


def ask(url, headers=None, raw=False, days=1):
    """JSON from the web, remembered for a day so that nobody is asked twice."""
    os.makedirs(CACHE, mode=0o700, exist_ok=True)
    name = os.path.join(CACHE, hashlib.sha256(url.encode()).hexdigest()[:32])
    if os.path.isfile(name) and time.time() - os.path.getmtime(name) < days * 86400:
        with open(name, "rb") as f:
            data = f.read()
    else:
        for left in (2, 1, 0):
            try:
                data = fetch(url, headers=headers)
                if b"too-busy" in data[:400]:
                    raise OSError("busy")
                break
            except (OSError, ValueError) as e:
                if left == 0 or getattr(e, "code", 500) in (400, 401, 403, 404, 410) or isinstance(e, ValueError):
                    raise
                time.sleep(1.2)
        with open(name, "wb") as f:
            f.write(data)
    return data if raw else json.loads(data)


# ---------- licences ----------

def rule(licence):
    """free: nothing to do. credit: name the maker. share: your film must carry the same licence. None: not for us."""
    s = re.sub(r"[\s_/]+", "-", str(licence or "").lower())
    if re.search(r"(^|-)(nc|nd)(-|$)|noncommercial|noderiv|all-rights|fair-use|gfdl(?!.*by)", s):
        return None
    if re.search(r"cc0|zero|pdm|public-?domain|^pd|no-restrictions|no-known", s):
        return "free"
    if re.search(r"by-sa|sharealike|share-alike", s):
        return "share"
    if re.search(r"^by(-|$)|cc-by|attribution|licenses-by-", s):
        return "credit"
    if re.search(r"^(mit|isc|apache|bsd|ofl|unlicense|pexels|pixabay|nasa)", s):
        return "free"
    return None


def item(kind, source, title, by, licence, page, file, **more):
    text = lambda x: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", str(x or "")))).strip()
    return {"kind": kind, "from": source, "title": text(title)[:90] or "untitled", "by": text(by)[:80] or "unknown", "licence": text(licence)[:60],
            "rule": rule(licence), "page": page, "file": file, **{k: v for k, v in more.items() if v not in (None, "")}}


# ---------- pictures and film ----------

def openverse(q, o, what="images", **extra):
    """Hundreds of millions of works, but only ten searches a day without an account. So: once per search, and for sound only when needed."""
    p = {"q": q, "license": "cc0,pdm,by" + (",by-sa" if o.get("share") else ""), "page_size": 20, "mature": "false", **extra}
    if what == "images":
        p["size"] = "large"
        if "tall" in o or "wide" in o:
            p["aspect_ratio"] = "tall" if "tall" in o else "wide"
    d = ask(f"https://api.openverse.org/v1/{what}/?{urllib.parse.urlencode(p)}")
    for r in d["results"]:
        lic = f"CC {r['license'].upper()} {r.get('license_version') or ''}".replace("CC PDM", "Public domain").replace("CC CC0", "CC0")
        if what == "images":
            yield item("picture", r["source"], r["title"], r.get("creator"), lic, r["foreign_landing_url"], r["url"], thumb=r.get("thumbnail"), w=r.get("width"), h=r.get("height"))
        else:
            yield item("music" if extra.get("category") == "music" else "sound", r["source"], r["title"], r.get("creator"), lic, r["foreign_landing_url"], r["url"], seconds=round((r.get("duration") or 0) / 1000, 2))


def commons(q, o, what="bitmap"):
    kind, mime = {"bitmap": ("picture", "image/"), "video": ("video", "video/"), "audio": ("sound", "audio/")}[what]
    def get(**p):
        return ask("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", **p, "format": "json"})).get("query") or {}
    info = {"prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 480}
    try:
        found = get(generator="search", gsrsearch=f"{q} filetype:{what}", gsrnamespace=6, gsrlimit=16, **info)
    except OSError as e:
        if "busy" not in str(e):
            raise
        found = {}                                       # the word search is overloaded: open the drawer with that name instead
        for name in dict.fromkeys(n for w in steps(q) for n in (w + "s", w)):
            if len(found.get("pages", {})) < 4:
                found = get(generator="categorymembers", gcmtitle="Category:" + name[:1].upper() + name[1:], gcmtype="file", gcmlimit=40, **info)
        if not found:
            raise
    for r in sorted(found.get("pages", {}).values(), key=lambda r: r.get("index", 99)):
        i = r["imageinfo"][0]
        if not i.get("mime", mime).startswith(mime):
            continue
        m = {k: v.get("value") for k, v in i.get("extmetadata", {}).items()}
        note = "shows a person or a trademark: check before use" if m.get("Restrictions") else None
        yield item(kind, "Wikimedia Commons", r["title"][5:].rsplit(".", 1)[0], m.get("Artist"), m.get("LicenseShortName"), i["descriptionurl"], i["url"],
                   thumb=i.get("thumburl"), w=i.get("width"), h=i.get("height"), seconds=round(i.get("duration") or 0, 1) or None, note=note)


PART = r"^.*\b(?:slice|piece|cup|glass|bowl|plate|pile|heap|stack|bag|box|bunch|group|pair|loaf|bottle|jar|row|crowd|field|handful|sheet|block|drop|set)e?s? of (?=\w)"
# medical and historical collections hold pictures nobody wants to meet by surprise. Whoever needs them can name them
UPSET = r"\b(corpses?|cadavers?|dissect\w*|autops\w*|execut(?:ed|ions?)|behead\w*|hang(?:ed|ing) (?:man|of)|tortur\w*|prisoners?|sliced into|severed|amputat\w*|gunshot|wounds?|lesions?|tumou?rs?|ulcers?|leprosy|syphil\w*|genitals?|penis|vagina|naked|nude|suicide|slaves?|lynch\w*)\b"


def thing(q):
    """What a search is about: "a round loaf from above" is about a loaf, "a slice of bread" about bread. Everything before the first small word."""
    q = re.sub(PART, "", q, flags=re.I)
    small = r"\b(?:from|on|in|at|with|without|of|near|under|over|behind|against|by|for|and|while|during|into|through|inside|to)\b"
    words = lambda s: [w for w in re.findall(r"[\w'-]+", s.lower()) if w not in ("a", "an", "the", "some", "photo", "picture", "image")]
    return words(re.split(small, q.lower())[0]) or words(q) or [q]


def steps(q):
    """Fewer and fewer words until something is found: all of them, the thing with its adjectives, two words, the thing alone."""
    w = thing(q)
    return list({s.lower(): s for s in (w[-1], " ".join(w[-2:]), " ".join(w), q)}.values())[::-1]


def about(q, *texts):
    """Museums answer loosely. The thing itself has to be in what they say about the piece."""
    stem = re.sub(r"(ies|es|s)$", "", thing(q)[-1])
    return bool(re.search(r"\b" + re.escape(stem[:max(3, len(stem) - 1)] if len(stem) > 4 else stem), " ".join(str(t or "") for t in texts).lower()))


def loosen(source, least=4):
    """Asks again with fewer words until there are enough results. The better matches come first."""
    def search_again(q, o):
        n = 0
        for words in steps(q):
            for it in source(words, o) or []:
                n += 1
                yield it
            if n >= least:
                return
    return search_again


def twice(source):
    """Museums do not know "vintage" or "cosy". When the whole search finds nothing, ask for the thing alone."""
    def search_twice(q, o):
        got, alone = list(source(q, o)), thing(q)[-1]
        return got or (list(source(alone, o)) if alone != q else [])
    return search_twice


def wordpress(q, o):
    for r in ask("https://wordpress.org/photos/wp-json/wp/v2/photos?per_page=12&_embed=author&search=" + Q(q)):
        small, says = r["photo-thumbnail-url"], html.unescape(re.sub(r"<[^>]+>", "", r["content"]["rendered"]))
        by = ((r.get("_embedded") or {}).get("author") or [{}])[0].get("name")
        yield item("picture", "WordPress Photos", says, by, "CC0", r["link"], re.sub(r"-\d+x\d+(?=\.\w+$)", "", small), thumb=small)


def wellcome(q, o):
    for r in ask("https://api.wellcomecollection.org/catalogue/v2/images?locations.license=cc-by,pdm,cc-0&pageSize=10&include=source.contributors&query=" + Q(q))["results"]:
        pic = r["thumbnail"]["url"].replace("/info.json", "/full/%s,/0/default.jpg")
        src = r["source"]
        if about(q, src.get("title")):
            yield item("picture", "Wellcome Collection", src.get("title"), "; ".join(c["agent"]["label"] for c in src.get("contributors", [])[:2]), {"pdm": "Public domain", "cc-0": "CC0"}.get(r["thumbnail"]["license"]["id"], "CC BY 4.0"),
                       "https://wellcomecollection.org/works/" + src["id"], pic % 2400, thumb=pic % 400)


def smithsonian(q, o):
    key = os.environ.get("SMITHSONIAN_API_KEY", "DEMO_KEY")         # the public key is meant for a few searches an hour
    d = ask(f"https://api.si.edu/openaccess/api/v1.0/search?rows=12&api_key={Q(key)}&q=" + Q(q + " AND online_media_type:Images AND media_usage:CC0"))
    for r in d["response"]["rows"]:
        c = r["content"]["descriptiveNonRepeating"]
        m = next((m for m in (c.get("online_media") or {}).get("media", []) if (m.get("usage") or {}).get("access") == "CC0"), None)
        if m and about(q, r["title"]):
            pic = f"https://ids.si.edu/ids/deliveryService?id={Q(m['idsId'])}&max="
            yield item("picture", "Smithsonian", r["title"], c.get("data_source"), "CC0", c.get("record_link") or c.get("guid"), pic + "2400", thumb=pic + "400", w=m.get("width"), h=m.get("height"))


def cleveland(q, o):
    for r in ask("https://openaccess-api.clevelandart.org/api/artworks/?cc0=1&has_image=1&limit=20&q=" + Q(q))["data"]:
        if not about(q, r["title"], r.get("type")):
            continue
        big = r["images"].get("print") or r["images"].get("web")
        yield item("picture", "Cleveland Museum of Art", f"{r['title']}, {r['creation_date']}", (r.get("creators") or [{}])[0].get("description"), "CC0", r["url"], big["url"],
                   thumb=(r["images"].get("web") or big)["url"], w=int(big["width"]), h=int(big["height"]))


def met(q, o):
    ids = ask("https://collectionapi.metmuseum.org/public/collection/v1.1/search?hasImages=true&isPublicDomain=true&limit=8&q=" + Q(q)).get("objectIDs") or []
    def one(i):
        try:
            return ask(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}")
        except OSError:                                  # some numbers lead nowhere
            return {}
    with ThreadPoolExecutor(8) as ex:
        for r in ex.map(one, ids):
            if r.get("isPublicDomain") and r.get("primaryImage") and about(q, r["title"], r.get("objectName"), *[t["term"] for t in r.get("tags") or []]):
                yield item("picture", "The Met", f"{r['title']}, {r['objectDate']}", r.get("artistDisplayName") or r.get("culture"), "CC0", r["objectURL"], r["primaryImage"], thumb=r["primaryImageSmall"])


def nasa(q, o, what="image"):
    for r in ask(f"https://images-api.nasa.gov/search?media_type={what}&page_size=6&q=" + Q(q))["collection"]["items"][:6]:
        m = r["data"][0]
        if not about(q, m["title"], m.get("description"), *m.get("keywords", [])):
            continue
        yield item("picture" if what == "image" else "video", "NASA", m["title"], m.get("photographer") or f"NASA {m.get('center', '')}", "NASA media, public domain", f"https://images.nasa.gov/details/{Q(m['nasa_id'])}",
                   "nasa:" + r["href"], thumb=next((x["href"] for x in r.get("links", []) if x["href"].endswith(("jpg", "png"))), None), note="do not suggest that NASA endorses you")


def archive(q, o):
    """Old films. Only collections whose rights were checked: anybody can upload to the Archive and call it free."""
    p = [("q", f"mediatype:movies AND collection:(prelinger OR FedFlix) AND ({q})"), ("rows", 8), ("output", "json"), ("sort[]", "downloads desc")] + [("fl[]", k) for k in ("identifier", "title", "creator", "year")]
    for r in ask("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(p))["response"]["docs"]:
        by = r.get("creator")
        yield item("video", "Internet Archive", f"{r['title']} {r.get('year', '')}", by if isinstance(by, str) else ", ".join(by or []), "Public domain", f"https://archive.org/details/{r['identifier']}",
                   "archive:" + r["identifier"], thumb=f"https://archive.org/services/img/{r['identifier']}", note="old and long: take only seconds of it with --from and --for. Music in it may still belong to somebody")


def pexels(q, o, what="picture"):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return
    side = f"&orientation={'portrait' if 'tall' in o else 'landscape'}" if "tall" in o or "wide" in o else ""
    if what == "picture":
        for r in ask(f"https://api.pexels.com/v1/search?per_page=12{side}&query=" + Q(q), {"Authorization": key})["photos"]:
            yield item("picture", "Pexels", r.get("alt"), r["photographer"], "Pexels licence", r["url"], r["src"]["original"], thumb=r["src"]["medium"], w=r["width"], h=r["height"])
    else:
        for r in ask(f"https://api.pexels.com/videos/search?per_page=12{side}&query=" + Q(q), {"Authorization": key})["videos"]:
            best = max((f for f in r["video_files"] if f["file_type"] == "video/mp4" and max(f["width"] or 0, f["height"] or 0) <= 2560), key=lambda f: f["width"] or 0, default=None)
            if best:
                yield item("video", "Pexels", r["url"].strip("/").rsplit("/", 1)[-1], r["user"]["name"], "Pexels licence", r["url"], best["link"], thumb=r["image"], w=best["width"], h=best["height"], seconds=r["duration"])


def pixabay(q, o, what="picture"):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return
    if what == "picture":
        for r in ask(f"https://pixabay.com/api/?per_page=12&safesearch=true&key={Q(key)}&q=" + Q(q))["hits"]:
            yield item("picture", "Pixabay", r["tags"], r["user"], "Pixabay licence", r["pageURL"], r["largeImageURL"], thumb=r["webformatURL"], w=r["imageWidth"], h=r["imageHeight"])
    else:
        for r in ask(f"https://pixabay.com/api/videos/?per_page=12&safesearch=true&key={Q(key)}&q=" + Q(q))["hits"]:
            v = r["videos"]["large"] if r["videos"]["large"].get("url") else r["videos"]["medium"]
            yield item("video", "Pixabay", r["tags"], r["user"], "Pixabay licence", r["pageURL"], v["url"], thumb=v.get("thumbnail"), w=v["width"], h=v["height"], seconds=r["duration"])


# ---------- sound ----------

def pack(q, o):
    """The sounds that come with the kit: always there, no download."""
    if not os.path.isfile(PACK):
        return
    with open(PACK, encoding="utf-8") as f:
        sounds = json.load(f)["sounds"]
    words = set(re.findall(r"\w+", q.lower()))
    hits = [(len(words & set(re.findall(r"\w+", (s["file"] + " " + s["for"]).lower()))), s) for s in sounds]
    for n, s in sorted((h for h in hits if h[0]), key=lambda h: -h[0])[:5]:
        yield item("sound", "the kit", s["file"].rsplit(".", 1)[0], s["by"], s["licence"], s["page"], "pack:" + s["file"], seconds=s["seconds"], note=s["for"])


MOODS = {  # what people say: what the library calls it (first the most important)
    "warm": "relaxed bright calming", "hopeful": "uplifting bright", "happy": "bright bouncy uplifting", "joyful": "bright bouncy uplifting", "playful": "bouncy humorous bright", "funny": "humorous bouncy",
    "calm": "calming relaxed", "peaceful": "calming relaxed", "gentle": "calming relaxed", "soft": "calming relaxed", "premium": "relaxed calming grooving", "elegant": "relaxed calming", "luxury": "relaxed grooving",
    "confident": "driving grooving", "modern": "grooving driving", "tech": "driving grooving", "cool": "grooving relaxed", "night": "grooving mysterious", "energetic": "driving bouncy action", "fast": "driving action",
    "urgent": "driving intense suspenseful", "serious": "somber dark", "sad": "somber", "nostalgic": "relaxed somber calming", "emotional": "somber uplifting", "inspiring": "uplifting epic", "epic": "epic intense", "heroic": "epic uplifting",
    "magic": "mystical bright", "dreamy": "mystical calming relaxed", "curious": "mysterious bouncy", "mystery": "mysterious", "tense": "suspenseful unnerving", "scary": "eerie unnerving dark", "dark": "dark mysterious", "proud": "uplifting epic driving",
}


def incompetech(q, o):
    words = re.findall(r"\w+", q.lower())
    want = {}
    for w in words:
        for i, f in enumerate(MOODS.get(w, w).split()):
            want[f] = max(want.get(f, 0), 3 - i)
    lo, hi = (float(x) for x in (o["bpm"].split("-") * 2)[:2]) if "bpm" in o else (0, 0)
    tools = [w for w in re.findall(r"\w+", o.get("with", "").lower())]
    heavy = {"dark", "eerie", "unnerving", "somber", "aggressive", "suspenseful", "intense", "humorous"}
    found = []
    for t in ask("https://incompetech.com/music/royalty-free/pieces.json", days=14):
        feel = {x.strip().lower() for x in (t.get("feel") or "").split(",")}
        long = sum(int(x) * k for x, k in zip(t["length"].split(":"), (3600, 60, 1)))
        text = " ".join(str(t.get(k) or "") for k in ("title", "description", "instruments")).lower()
        score = sum(v for f, v in want.items() if f in feel) - 1.5 * len((feel & heavy) - set(want)) + sum(1 for w in words if len(w) > 3 and w in text)
        score += sum(2.5 if w in (t.get("instruments") or "").lower() else -2 for w in tools)
        bpm = float(t["bpm"]) if str(t.get("bpm") or "").replace(".", "").isdigit() else 0
        if lo:
            score -= min(abs(k * bpm - min(max(k * bpm, lo), hi)) for k in (0.5, 1, 2)) / 8 if bpm else 2
        if long < float(o.get("seconds", 20)):
            score -= 4
        found.append((score, long, bpm, t))
    for score, long, bpm, t in sorted(found, key=lambda x: (-x[0], x[3]["title"]))[:10]:
        if score > 0:
            name = Q(t["filename"])
            yield item("music", "incompetech", t["title"], "Kevin MacLeod", "CC BY 4.0", "https://incompetech.com/music/royalty-free/index.html?isrc=" + str(t.get("isrc") or ""), "https://incompetech.com/music/royalty-free/mp3-royaltyfree/" + name,
                       seconds=long, bpm=bpm or None, note=f"{t.get('feel')}. {t.get('instruments')}"[:110])


def freesound(q, o):
    key = os.environ.get("FREESOUND_API_KEY")
    if key:
        d = ask("https://freesound.org/apiv2/search/text/?" + urllib.parse.urlencode({"query": q, "page_size": 15, "fields": "name,username,license,duration,previews,url", "filter": f'duration:[0.05 TO {float(o.get("longest", 12))}] license:("Creative Commons 0" OR "Attribution")'}), {"Authorization": f"Token {key}"})
        for r in d["results"]:
            yield item("sound", "Freesound", r["name"], r["username"], "CC0" if "zero" in r["license"] else "CC BY", r["url"], r["previews"]["preview-hq-mp3"], seconds=round(r["duration"], 2))


def ccmixter(q, o):
    tags = ",".join(re.findall(r"\w+", q.lower())[:3])
    for r in ask(f"https://ccmixter.org/api/query?f=json&limit=8&lic=by&type=any&tags=instrumental&search_type=any&search={Q(tags.replace(',', ' '))}"):
        f = next((x for x in r.get("files", []) if str(x.get("file_name", "")).endswith(".mp3")), None)
        if f:
            t = (f.get("file_format_info") or {}).get("ps", "0:0").split(":")
            yield item("music", "ccMixter", r["upload_name"], r.get("user_real_name") or r["user_name"], r.get("license_name") or r.get("license_url"), r["file_page_url"], f["download_url"],
                       seconds=sum(int(x) * 60 ** i for i, x in enumerate(reversed(t)) if x.isdigit()) or None, bpm=(r.get("upload_extra") or {}).get("bpm"), note=str((r.get("upload_extra") or {}).get("usertags"))[:80])


# ---------- icons and fonts ----------

def icons(q, o):
    """One family for the whole film: the set that has the most of the icons you asked for."""
    need = [w.strip() for w in q.split(",") if w.strip()]
    with ThreadPoolExecutor(6) as ex:
        found = list(ex.map(lambda w: ask("https://api.iconify.design/search?limit=120&query=" + Q(w)), need))
    sets, about = {}, {}
    for w, d in zip(need, found):
        about.update(d["collections"])
        for name in d["icons"]:
            prefix, short = name.split(":")
            old = sets.setdefault(prefix, {}).get(w)
            if old is None or (short == w, -len(short)) > (old == w, -len(old)):
                sets[prefix][w] = short
    good = ["lucide", "ph", "tabler", "solar", "mdi", "material-symbols", "iconoir", "heroicons", "ri", "fluent"]
    order = sorted((p for p in sets if rule((about[p].get("license") or {}).get("spdx")) in ("free", "credit") and (o.get("set", p) == p)),
                   key=lambda p: (-len(sets[p]), good.index(p) if p in good else 99, p))
    for p in order[: 4 if len(need) > 1 else 10]:
        lic = about[p]["license"]
        for w in need:
            if w in sets[p]:
                yield item("icon", about[p]["name"], f"{p}:{sets[p][w]}", (about[p].get("author") or {}).get("name"), lic.get("spdx") or lic.get("title"), f"https://icon-sets.iconify.design/{p}/{sets[p][w]}/",
                           f"https://api.iconify.design/{p}/{sets[p][w]}.svg?height=none", thumb=f"https://api.iconify.design/{p}/{sets[p][w]}.svg?height=240&color=%23f4f1ea", note="a company's logo: use it only to name that company" if p in ("logos", "simple-icons", "devicon", "skill-icons", "cib") else None)


VOICES = {  # how a typeface talks. All are free (OFL)
    "neutral": "Inter,Instrument Sans,Hanken Grotesk,Geist,Schibsted Grotesk,Public Sans,Figtree", "friendly": "Figtree,DM Sans,Plus Jakarta Sans,Onest,Nunito Sans,Albert Sans", "round": "Nunito,Quicksand,Fredoka,Varela Round,M PLUS Rounded 1c,Comfortaa",
    "bold": "Bricolage Grotesque,Archivo Black,Familjen Grotesk,Darker Grotesque,Rubik,Dela Gothic One", "loud": "Anton,Bebas Neue,League Gothic,Oswald,Big Shoulders Display,Alfa Slab One", "condensed": "Barlow Condensed,Oswald,Sofia Sans Extra Condensed,League Gothic,Antonio,Roboto Condensed",
    "wide": "Unbounded,Syne,Krona One,Michroma,Dela Gothic One,Climate Crisis", "tech": "Space Grotesk,JetBrains Mono,Geist Mono,Chakra Petch,Sometype Mono,Red Hat Mono", "mono": "JetBrains Mono,Geist Mono,IBM Plex Mono,Space Mono,DM Mono,Martian Mono",
    "elegant": "Fraunces,Newsreader,Cormorant,Bodoni Moda,Playfair Display,Gloock", "editorial": "Newsreader,Source Serif 4,Fraunces,Literata,Libre Caslon Text,Lora", "warm": "Fraunces,Bitter,Recoleta,Lora,Young Serif,DM Serif Display",
    "geometric": "Outfit,Urbanist,Sora,Lexend,Jost,Poppins,Red Hat Display", "handmade": "Caveat,Kalam,Gochi Hand,Shantell Sans,Patrick Hand,Reenie Beanie", "quirky": "Bagel Fat One,Chango,Rubik Mono One,Gasoek One,Titan One,Modak", "serious": "IBM Plex Sans,Source Sans 3,Libre Franklin,Work Sans,Public Sans",
}


def font_files(short):
    """The files of a Google font, its designer, and where they are."""
    base = f"https://raw.githubusercontent.com/google/fonts/main/ofl/{short}/"
    about = ask(base + "METADATA.pb", raw=True, days=14).decode()
    files = [(int(w), f) for style, w, f in re.findall(r'style: "(\w+)"\s+weight: (\d+)\s+filename: "([^"]+)"', about) if style == "normal"]
    whole = [f for _, f in files if "[" in f][:1]
    return base, whole or [f for w, f in files if w in (400, 500, 700, 900)] or [f for _, f in files], (re.search(r'designer: "([^"]+)"', about) or [0, "unknown"])[1]


def cannot_write(raw, text):
    have = letters(raw)
    return sorted({c for c in text if not c.isspace() and ord(c) not in have})


def fonts(q, o):
    have = {f["family"].lower(): f for f in ask("https://api.fontsource.org/v1/fonts", days=14) if f["type"] == "google" and "OFL" in str(f.get("license"))}
    names = []
    for w in re.findall(r"\w+", q.lower()):
        names += VOICES.get(w, "").split(",")
    names += [f["family"] for k, f in have.items() if q.lower() in k]
    score = {}
    for i, n in enumerate(names):
        if n.lower() in have:
            score[n.lower()] = score.get(n.lower(), 0) + 10 - i % 10 / 10
    order = sorted(score, key=lambda k: -score[k])[: int(o.get("n", 12)) * (2 if "text" in o else 1)]

    def one(k):
        short = re.sub(r"[^a-z0-9]", "", have[k]["family"].lower())
        try:
            base, files, by = font_files(short)
            return by, cannot_write(fetch(base + Q(files[0])), o["text"]) if "text" in o else []
        except (OSError, ValueError, IndexError, KeyError, struct.error):
            return None
    with ThreadPoolExecutor(6) as ex:
        known = list(ex.map(one, order))
    lost = [f"{have[k]['family']} ({' '.join(x[1][:4])})" for k, x in zip(order, known) if x and x[1]]
    if lost and "json" not in o:
        print("  cannot write your words: " + ", ".join(lost[:8]))
    for k in [k for k, x in zip(order, known) if x and not x[1]][: int(o.get("n", 12))]:
        f = have[k]
        yield item("font", "Google Fonts", f["family"], known[order.index(k)][0], "OFL-1.1", "https://fonts.google.com/specimen/" + f["family"].replace(" ", "+"), "font:" + re.sub(r"[^a-z0-9]", "", f["family"].lower()),
                   note=f"{f['category']}, weights {min(f['weights'])} to {max(f['weights'])}" + (", variable" if f.get("variable") else ""))


def letters(data):
    """Every character a font file can write (from its cmap table)."""
    def u16(i): return struct.unpack_from(">H", data, i)[0]
    def u32(i): return struct.unpack_from(">I", data, i)[0]
    tables = {data[12 + 16 * i:16 + 16 * i]: u32(20 + 16 * i) for i in range(u16(4))}
    base, out = tables[b"cmap"], set()
    for i in range(u16(base + 2)):
        t = base + u32(base + 8 + 8 * i)
        if u16(t) == 12:
            for g in range(u32(t + 12)):
                a, b = u32(t + 16 + 12 * g), u32(t + 20 + 12 * g)
                out.update(range(a, min(b, a + 70000) + 1))
        elif u16(t) == 4:
            n = u16(t + 6) // 2
            for s in range(n):
                end, start, delta, off = u16(t + 14 + 2 * s), u16(t + 16 + 2 * n + 2 * s), u16(t + 16 + 4 * n + 2 * s), u16(t + 16 + 6 * n + 2 * s)
                for c in range(start, end + 1):
                    if c == 0xFFFF:
                        continue
                    g = u16(t + 16 + 6 * n + 2 * s + off + 2 * (c - start)) if off else c
                    if g and (g + delta) & 0xFFFF:
                        out.add(c)
    return out


# ---------- data and maps ----------

def data(q, o):
    for r in ask("https://ourworldindata.org/api/search?hitsPerPage=10&q=" + Q(q))["results"]:
        if r.get("type") == "chart":
            yield item("data", "Our World in Data", r["title"], r.get("source") or "Our World in Data", "CC BY 4.0", "https://ourworldindata.org/grapher/" + r["slug"], "owid:" + r["slug"], note=(r.get("subtitle") or "")[:120])


def country(name):
    rows = ask("https://api.worldbank.org/v2/country?format=json&per_page=400", days=30)[1]
    n = name.strip().lower()
    real = [r for r in rows if r["region"]["value"] != "Aggregates"]
    hit = [r for r in real if n in (r["id"].lower(), r["iso2Code"].lower(), r["name"].lower())] or [r for r in real if n in r["name"].lower()]
    return (hit[0]["id"], hit[0]["name"]) if hit else sys.exit(f"Which country is {name!r}? Use its English name or three-letter code.")


def shapes(feature):
    g = feature.get("geometry") or {}
    return [] if not g else [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"] if g["type"] == "MultiPolygon" else []


def untangle(topo, name):
    """TopoJSON to plain shapes."""
    (sx, sy), (tx, ty) = topo["transform"]["scale"], topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0
        line = []
        for dx, dy in arc:
            x, y = x + dx, y + dy
            line.append((x * sx + tx, y * sy + ty))
        arcs.append(line)

    def ring(ids):
        out = []
        for i in ids:
            part = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += part if not out else part[1:]
        return out
    for g in topo["objects"][name]["geometries"]:
        parts = [g["arcs"]] if g["type"] == "Polygon" else g.get("arcs", [])
        yield {"properties": {"shapeName": (g.get("properties") or {}).get("name", ""), "id": str(g.get("id", ""))}, "geometry": {"type": "MultiPolygon", "coordinates": [[ring(r) for r in p] for p in parts]}}


def make_map(place, o):
    level = int(o.get("level", 0 if place == "world" else 1))
    if place == "world":
        features = [f for f in untangle(ask("https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json", days=90), "countries") if f["properties"]["shapeName"] != "Antarctica"]
        try:                                             # three-letter codes, so that a map and a table can be put together
            codes = {row[2]: row[1] for row in ask("https://cdn.jsdelivr.net/npm/i18n-iso-countries@7/codes.json", days=90)}
        except Exception:
            codes = {}
        for f in features:                               # a country across the date line stays in one piece (Fiji)
            for ring in (r for s in shapes(f) for r in s):
                if any(abs(a[0] - b[0]) > 180 for a, b in zip(ring, ring[1:])):
                    ring[:] = [(p[0] + 360 if p[0] < 0 else p[0], p[1]) for p in ring]
        code, credit = "world", item("map", "Natural Earth", "World map", "Natural Earth", "Public domain", "https://www.naturalearthdata.com/", "")

        def flat(lon, lat):                              # Equal Earth: every country as large as it really is
            t = math.asin(math.sqrt(3) / 2 * math.sin(math.radians(lat)))
            a = t * t
            return 2 * math.sqrt(3) * math.radians(lon) * math.cos(t) / (3 * (9 * 0.003796 * a ** 4 + 7 * 0.000893 * a ** 3 + 3 * -0.081106 * a + 1.340264)), -t * (0.003796 * a ** 4 + 0.000893 * a ** 3 - 0.081106 * a + 1.340264)
    else:
        codes, (code, name) = {}, country(place)
        m = ask(f"https://www.geoboundaries.org/api/current/gbOpen/{code}/ADM{level}/", days=30)
        features = ask(m["simplifiedGeometryGeoJSON"], days=30)["features"]
        credit = item("map", "geoBoundaries", f"{name}, level {level} borders", m.get("boundarySource") or "geoBoundaries", m["boundaryLicense"], "https://www.geoboundaries.org", "")
        if credit["rule"] is None or (credit["rule"] == "share" and "share" not in o):
            sys.exit(f"The borders of {name} come under {m['boundaryLicense']}, which asks you to share your film under the same licence. Add --share if that is fine, or use --level 0.")
        lats = [p[1] for f in features for s in shapes(f) for r in s for p in r]
        k = math.cos(math.radians((min(lats) + max(lats)) / 2))

        def flat(lon, lat):
            return lon * k, -lat
    flatd = [(f["properties"].get("shapeName", ""), codes.get(f["properties"].get("id"), ""), [[[flat(*p[:2]) for p in r] for r in s] for s in shapes(f)]) for f in features]
    xs = [p[0] for *_, s in flatd for x in s for r in x for p in r]
    ys = [p[1] for *_, s in flatd for x in s for r in x for p in r]
    scale = 1000 / (max(xs) - min(xs))
    parts = []
    for name, iso, s in flatd:
        d, best, middle = "", 0, (0, 0)
        for x in s:
            for j, r in enumerate(x):
                pts = []
                for p in r:
                    q = ((p[0] - min(xs)) * scale, (p[1] - min(ys)) * scale)
                    if not pts or abs(q[0] - pts[-1][0]) + abs(q[1] - pts[-1][1]) > 0.7:
                        pts.append(q)
                if len(pts) < 3:
                    continue
                d += "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + "Z"
                area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2
                if j == 0 and abs(area) > best:          # the label goes in the middle of the largest piece
                    best = abs(area)
                    middle = tuple(sum((a[i] + b[i]) * (a[0] * b[1] - b[0] * a[1]) for a, b in zip(pts, pts[1:] + pts[:1])) / (6 * area) for i in (0, 1))
        parts.append({"name": name, **({"code": iso} if iso else {}), "x": round(middle[0], 1), "y": round(middle[1], 1), "path": d})
    folder = o["to"]
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, f"map-{code}" + (f"-{level}" if code != "world" else "") + ".json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"width": 1000, "height": round((max(ys) - min(ys)) * scale, 1), "places": parts}, f, ensure_ascii=False)
    log(folder, credit, [out])
    print(f"{out}: {len(parts)} places, 1000 wide. Each has name, x, y (its middle) and path. In a film: map(...) in kit/charts.js draws it.")
    print("Names: " + ", ".join(p["name"] for p in parts[:40]) + (" …" if len(parts) > 40 else ""))
    print("Borders are political. Check disputed ones with the people the film is for.")


# ---------- references to study ----------

def refs(q, o):
    base = "https://raw.githubusercontent.com/21ar/open-ui/main/"
    tags = re.findall(r"\[([^\]]+)\]\((tag-[^)]+\.md)\) · (\d+)", ask(base + "browse/tags.md", raw=True).decode())
    words = set(re.findall(r"[a-z0-9]+", q.lower()))
    near = sorted(((len(words & set(re.findall(r"[a-z0-9]+", t.lower()))) / len(t.split()), t, page) for t, page, n in tags), reverse=True)
    codes = []
    for score, t, page in near[:2]:
        if score > 0:
            rows = re.findall(r"\[([^\]]+)\]\([^)]*#entry-(\d{10})\)", ask(base + "browse/" + page, raw=True).decode())
            rows.sort(key=lambda r: -len(words & set(re.findall(r"[a-z0-9]+", r[0].lower()))))
            codes += rows[:5]
    for title, code in codes[:8]:
        yield item("reference", "Open UI", title, "the app's makers", "study only", f"https://github.com/21ar/open-ui/blob/main/guides/references/{code}/DESIGN.md", "openui:" + code)
    for c in ask("https://api.are.na/v2/search/channels?per=6&q=" + Q(q))["channels"]:
        if c.get("length", 0) > 15:
            yield item("reference", "Are.na", c["title"], c["user"]["full_name"], "study only", f"https://www.are.na/{c['user']['slug']}/{c['slug']}", "", note=f"{c['length']} things collected")


# ---------- a brand, from its site or its folder ----------

def hexed(s):
    """Any CSS colour as #rrggbb."""
    s = s.strip().lower()
    if re.fullmatch(r"#[0-9a-f]{3,8}", s):
        h = s[1:]
        h = "".join(c * 2 for c in h[:3]) if len(h) < 6 else h[:6]
        return "#" + h
    n = [float(x) for x in re.findall(r"-?\d*\.?\d+", s)[:3]]
    if len(n) < 3:
        return None
    if s.startswith("rgb"):
        v = n
    elif s.startswith("hsl"):
        h, sat, li = n[0] / 360, n[1] / 100, n[2] / 100
        f = lambda k: li - sat * min(li, 1 - li) * max(-1, min(k - 3, 9 - k, 1))
        v = [255 * f((k + h * 12) % 12) for k in (0, 8, 4)]
    elif s.startswith("oklch"):
        L = n[0] / 100 if "%" in s.split()[0] else n[0]
        a, b = n[1] * math.cos(math.radians(n[2])), n[1] * math.sin(math.radians(n[2]))
        l, m, z = ((L + p * a + r * b) ** 3 for p, r in ((0.3963, 0.2158), (-0.1056, -0.0639), (-0.0895, -1.2915)))
        lin = (4.0767 * l - 3.3077 * m + 0.2310 * z, -1.2685 * l + 2.6098 * m - 0.3413 * z, -0.0042 * l - 0.7034 * m + 1.7076 * z)
        v = [255 * (12.92 * x if x <= 0.0031308 else 1.055 * max(x, 0) ** (1 / 2.4) - 0.055) for x in lin]
    else:
        return None
    return "#" + "".join(f"{max(0, min(255, round(x))):02x}" for x in v)


COLOUR = r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|(?:rgba?|hsla?|oklch)\([^)]{5,60}\)"


def brand(where, o):
    css, page, files, base = "", "", [], None
    if re.match(r"https?://", where) or re.fullmatch(r"[\w.-]+\.[a-z]{2,}(/\S*)?", where) and not os.path.exists(where):
        base = where if "://" in where else "https://" + where
        local = urllib.parse.urlsplit(base).hostname in ("localhost", "127.0.0.1", "::1")
        page = fetch(base, 8_000_000, local=local, headers={"Accept": "text/html"}).decode(errors="replace")
        css = " ".join(re.findall(r"<style[^>]*>(.*?)</style>", page, re.S)) + " ".join(re.findall(r'style="([^"]*)"', page))
        links = [m for m in re.findall(r"<link[^>]+>", page) if "stylesheet" in m]
        for link in links[:8]:
            h = re.search(r'href=["\']?([^"\' >]+)', link)
            if h:
                try:
                    css += "\n" + fetch(urllib.parse.urljoin(base, html.unescape(h[1])), 4_000_000, 15, local=local).decode(errors="replace")
                except (OSError, ValueError):
                    pass
    elif os.path.isdir(where):
        skip = {"node_modules", "dist", "build", "vendor", "out", "coverage", "target", "Pods"}
        for folder, dirs, names in os.walk(where):
            dirs[:] = sorted(d for d in dirs if d not in skip and not d.startswith("."))
            for n in sorted(names):
                p = os.path.join(folder, n)
                if n.startswith(".") or os.path.islink(p) or len(files) > 6000:
                    continue
                files.append(p)
                if re.search(r"\.(css|scss|less|html|vue|svelte)$|tailwind|theme|tokens?\.|colou?rs?\.", n, re.I) and n.endswith((".css", ".scss", ".less", ".html", ".vue", ".svelte", ".js", ".ts", ".tsx", ".json", ".cjs", ".mjs")) and os.path.getsize(p) < 900_000 and len(css) < 6_000_000:
                    with open(p, encoding="utf-8", errors="replace") as f:
                        text = f.read()
                    css += "\n" + text
                    if n.endswith(".html"):
                        page += text
    else:
        sys.exit(f"{where} is neither a web address nor a folder.")

    count, named = {}, {}
    for c in re.findall(COLOUR, css):
        h = hexed(c)
        if h:
            count[h] = count.get(h, 0) + 1
    for name, c in re.findall(r"--([\w-]+)\s*:\s*(" + COLOUR + ")", css) + re.findall(r"['\"]?([\w-]*(?:primary|brand|accent|background|foreground)[\w-]*)['\"]?\s*:\s*['\"](" + COLOUR + ")", css):
        h = hexed(c)
        if h and re.search(r"(^|-)(primary|brand|accent|background|foreground|surface|ink|paper)(-|$)", name, re.I) and name not in named:
            named[name] = h
    for m in re.findall(r'<meta[^>]+name=["\']theme-color["\'][^>]*>', page):
        c = re.search(r'content=["\']([^"\']+)', m)
        if c and hexed(c[1]):
            named["theme-color"] = hexed(c[1])

    def vivid(h):
        r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
        return max(r, g, b) - min(r, g, b)
    top = sorted(count, key=lambda h: -count[h])
    colours = {"accents": [h for h in top if vivid(h) > 60][:6], "neutrals": [h for h in top if vivid(h) <= 24][:6], "named": dict(list(named.items())[:16])}
    faces = {}
    for f in re.findall(r"font-family\s*:\s*([^;}{]+)", css):
        first = f.split(",")[0].strip(" '\"")
        if first and not re.match(r"var\(|inherit|-|ui-|system|sans|serif|mono|initial|unset|emoji|<", first, re.I):
            faces[first] = faces.get(first, 0) + 1
    for f in re.findall(r"fonts\.googleapis\.com/css2?\?family=([^&\"':;]+)", page + css):
        faces[urllib.parse.unquote_plus(f)] = faces.get(urllib.parse.unquote_plus(f), 0) + 5
    plain = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
    meta = lambda k: next((html.unescape(c[1]) for m in re.findall(r"<meta[^>]+>", page) if re.search(rf'(?:name|property)=["\']{k}["\']', m) for c in [re.search(r'content="([^"]*)"|content=\'([^\']*)\'', m)] if c and c[1]), "")
    words = {"title": plain((re.findall(r"<title[^>]*>(.*?)</title>", page, re.S) or [""])[0]), "says": meta("description") or meta("og:description"),
             "headlines": list(dict.fromkeys(x for x in map(plain, re.findall(r"<h[12][^>]*>(.*?)</h[12]>", page, re.S)) if x))[:10],
             "buttons": list(dict.fromkeys(x for x in map(plain, re.findall(r"<button[^>]*>(.*?)</button>", page, re.S)) if 1 < len(x) < 40))[:10]}
    logos = []
    if base:
        for tag in re.findall(r"<(?:img|link|source)[^>]+>", page):
            if re.search(r"logo|brand|apple-touch-icon|rel=[\"']?(?:shortcut )?icon", tag, re.I):
                m = re.search(r'(?:src|href)=["\']([^"\']+)', tag)
                if m and not m[1].startswith("data:"):
                    logos.append(urllib.parse.urljoin(base, html.unescape(m[1])))
        for svg in re.findall(r"<svg[^>]*>.*?</svg>", page, re.S):
            if re.search(r"logo|wordmark", svg[:400], re.I) and len(svg) < 60_000:
                logos.append("inline:" + svg)
        if meta("og:image"):
            logos.append(urllib.parse.urljoin(base, meta("og:image")))
    else:
        logos = sorted((p for p in files if re.search(r"logo|wordmark|brand", os.path.basename(p), re.I) and p.lower().endswith((".svg", ".png", ".webp", ".jpg"))), key=lambda p: (not p.endswith(".svg"), len(p)))[:8]
        if os.path.isfile(os.path.join(where, "package.json")):
            with open(os.path.join(where, "package.json"), encoding="utf-8", errors="replace") as f:
                try:
                    d = json.load(f)
                    words["title"] = d.get("name") or words["title"]
                    words["says"] = d.get("description") or words["says"]
                except ValueError:
                    pass
    folder = os.path.join(o["to"], "brand")
    os.makedirs(folder, exist_ok=True)
    saved = []
    for i, x in enumerate(dict.fromkeys(logos)):
        if not base:
            saved.append(x)
            continue
        try:
            raw = x[7:].encode() if x.startswith("inline:") else fetch(x, 8_000_000, 15)
            kind = sniff(raw)
            if kind in ("svg", "png", "jpg", "webp", "gif", "ico"):
                saved.append(store(folder, f"logo-{i + 1}", kind, raw))
        except (OSError, ValueError) as e:
            print(f"  skipped one picture: {e}")
        if len(saved) >= 6:
            break
    result = {"from": where, "words": words, "colours": colours, "fonts": sorted(faces, key=lambda f: -faces[f])[:5], "logos": saved,
              "font_files": [p for p in files if p.lower().endswith((".ttf", ".otf", ".woff2"))][:12], "screens": [p for p in files if re.search(r"screen|shot|mockup", p, re.I) and p.lower().endswith((".png", ".jpg", ".webp"))][:12]}
    with open(os.path.join(folder, "brand.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    show = list(dict.fromkeys(colours["accents"] + colours["neutrals"] + list(named.values())))[:14]
    if show:
        c = fl.Canvas(110 * len(show), 120)
        for i, h in enumerate(show):
            c.rect(i * 110, 0, i * 110 + 110, 96, tuple(int(h[k:k + 2], 16) for k in (1, 3, 5)))
            c.text(i * 110 + 8, 102, h[1:], (230, 230, 230), 2)
        c.save(os.path.join(folder, "colours.png"))
    print(f"{words['title'] or where}: {words['says'][:160]}")
    print("accents   " + (", ".join(colours["accents"]) or "none found") + "\nneutrals  " + ", ".join(colours["neutrals"]) + ("\nnamed     " + ", ".join(f"{k} {v}" for k, v in list(named.items())[:8]) if named else ""))
    print("fonts     " + (", ".join(result["fonts"]) or "none named") + "\nlogos     " + (", ".join(saved) or "none found: ask for the real file, never draw one"))
    if words["headlines"]:
        print("says      " + " | ".join(words["headlines"][:5]))
    if base and len(plain(re.sub(r"<(script|style).*?</\1>", "", page, flags=re.S))) < 300:
        print("note      hardly any words in the code of this page. If it looks fuller in a browser, it draws itself with JavaScript: go and look there.")
    print(f"written   {folder}/brand.json and colours.png. Look at both before you decide: a website is not a brand book.")


# ---------- looking, taking, crediting ----------

def sniff(b):
    """What a file really is, whatever its name says."""
    head = b[:512].lstrip()
    for sig, kind in ((b"\x89PNG", "png"), (b"\xff\xd8\xff", "jpg"), (b"GIF8", "gif"), (b"\0\0\1\0", "ico"), (b"OggS", "ogg"), (b"ID3", "mp3"), (b"fLaC", "flac"), (b"wOF2", "woff2"), (b"\0\1\0\0", "ttf"), (b"OTTO", "otf"), (b"II*\0", "tif"), (b"MM\0*", "tif"), (b"\x1aE\xdf\xa3", "webm")):
        if b.startswith(sig):
            return kind
    if b[:4] == b"RIFF":
        return {b"WEBP": "webp", b"WAVE": "wav", b"AVI ": "avi"}.get(b[8:12])
    if b[4:8] == b"ftyp":
        return "m4a" if b[8:11] == b"M4A" else "avif" if b[8:12] == b"avif" else "mp4"
    if b[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2", b"\xff\xfa"):
        return "mp3"
    if head.startswith((b"<svg", b"<?xml", b"<!--")) and b"<svg" in b[:4000]:
        if re.search(rb"<script|<foreignObject|\son\w+\s*=|javascript:|<!ENTITY|href\s*=\s*[\"'](?!#|data:image/(?:png|jpe?g|webp))", b, re.I):
            raise ValueError("this SVG contains scripts or outside links, so I left it")
        return "svg"
    return None


def store(folder, name, kind, raw):
    os.makedirs(folder, exist_ok=True)
    name = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:48] or "file"
    path, i = os.path.join(folder, f"{name}.{kind}"), 2
    while os.path.exists(path):
        with open(path, "rb") as f:
            if f.read() == raw:
                return path
        path, i = os.path.join(folder, f"{name}-{i}.{kind}"), i + 1
    with open(path, "wb") as f:
        f.write(raw)
    return path


def log(folder, it, files):
    path = os.path.join(folder, "credits.json")
    old = json.load(open(path, encoding="utf-8")) if os.path.isfile(path) else []
    row = {k: it[k] for k in ("kind", "title", "by", "licence", "rule", "page", "from") if k in it}
    row["files"] = [os.path.relpath(f, folder) for f in files]
    if it.get("note"):
        row["note"] = it["note"]
    old = [x for x in old if x["files"] != row["files"]] + [row]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(old, f, ensure_ascii=False, indent=1)
    must = [x for x in old if x["rule"] in ("credit", "share")]
    with open(os.path.join(folder, "CREDITS.md"), "w", encoding="utf-8") as f:
        f.write("# Credits\n\n" + ("Put these lines under the film, or on its last frame:\n\n" + "\n".join("- " + line(x) for x in must) if must else "Nothing here has to be credited.") + "\n\n")
        free = [x for x in old if x not in must]
        if free:
            f.write("No credit needed, kept for your records:\n\n" + "\n".join("- " + line(x) for x in free) + "\n")


def line(x):
    return f"\"{x['title']}\" by {x['by']}, {x['licence']}, {x['page']}" + (" (changed)" if x["rule"] in ("credit", "share") and x["kind"] in ("picture", "video", "music", "sound") else "")


def look(items, folder):
    """All results on one picture, with their numbers. Also finds out which have an even background."""
    W, H, cols = 300, 210, 4

    def load(it):
        try:
            raw = fetch(it["thumb"], 6_000_000, 12)
            put = f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x121214,format=rgb24"
            tile = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-vf", put, "-frames:v", "1", "-f", "rawvideo", "-"], input=raw, capture_output=True).stdout
            tiny = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-vf", "scale=40:40,format=rgb24", "-frames:v", "1", "-f", "rawvideo", "-"], input=raw, capture_output=True).stdout
            edge = [tiny[3 * (y * 40 + x):3 * (y * 40 + x) + 3] for y in range(40) for x in range(40) if min(x, y, 39 - x, 39 - y) < 2] if len(tiny) == 4800 else []
            if edge:
                spread = sum(math.sqrt(sum((e[c] - m) ** 2 for e in edge) / len(edge)) for c, m in ((c, sum(e[c] for e in edge) / len(edge)) for c in range(3))) / 3
                it["plain"] = spread < 17
            return tile if len(tile) == W * H * 3 else None
        except (OSError, ValueError, KeyError):
            return None
    with ThreadPoolExecutor(6) as ex:
        tiles = list(ex.map(load, items))
    if not any(tiles):
        return None
    rows = math.ceil(len(items) / cols)
    c = fl.Canvas(cols * (W + 8) - 8, rows * (H + 8) - 8)
    for i, t in enumerate(tiles):
        x, y = i % cols * (W + 8), i // cols * (H + 8)
        for r in range(H if t else 0):
            at = ((y + r) * c.w + x) * 3
            c.px[at:at + W * 3] = t[r * W * 3:(r + 1) * W * 3]
        c.label(x + 6, y + 6, str(i + 1), 4)
    path = os.path.join(folder, "look.png")
    c.save(path)
    return path


def rows(items, o):
    for i, it in enumerate(items):
        facts = [f"{it['w']}x{it['h']}" if it.get("w") else "", f"{it['seconds']:g} s" if it.get("seconds") else "", f"{it['bpm']:g} bpm" if it.get("bpm") else "", "even background" if it.get("plain") else ""]
        print(f"{i + 1:3}  {'credit' if it['rule'] == 'credit' else 'SHARE ALIKE' if it['rule'] == 'share' else 'study' if it['kind'] == 'reference' else 'free':6}  {it['title'][:58]}  ({it['by'][:28]}, {it['from']})  " + ", ".join(f for f in facts if f))
        if it.get("note"):
            print(f"             {it['note'][:120]}")


SEARCH = {
    "pictures": [openverse, loosen(wordpress), loosen(commons), pexels, pixabay, twice(smithsonian), twice(wellcome), twice(cleveland), twice(met), twice(nasa)],
    "video": [loosen(lambda q, o: commons(q, o, "video"), 3), twice(archive), twice(lambda q, o: nasa(q, o, "video")), lambda q, o: pexels(q, o, "video"), lambda q, o: pixabay(q, o, "video")],
    "sounds": [pack, freesound, lambda q, o: commons(q, o, "audio")],
    "music": [incompetech, ccmixter],
    "icons": [icons], "fonts": [fonts], "data": [data], "refs": [refs],
}
NAMES = {"pictures": "Openverse,WordPress Photos,Wikimedia Commons,Pexels,Pixabay,Smithsonian,Wellcome Collection,Cleveland Museum of Art,The Met,NASA", "video": "Wikimedia Commons,Internet Archive,NASA,Pexels,Pixabay",
         "sounds": "the kit,Freesound,Wikimedia Commons", "music": "incompetech,ccMixter", "icons": "Iconify", "fonts": "Google Fonts", "data": "Our World in Data", "refs": "Open UI and Are.na"}


RESERVE = {"sounds": lambda q, o: openverse(q, o, "audio", length="shortest,short"), "music": lambda q, o: openverse(q, o, "audio", category="music")}


def search(kind, q, o):
    def one(pair):
        name, source = pair
        got, trouble = [], None
        try:
            for it in source(q, o) or []:
                got.append(it)
        except (OSError, ValueError, KeyError, TypeError, IndexError) as e:
            full = " (its ten free searches for today are used up. A free Pexels or Pixabay key gives you hundreds)" if name == "Openverse" else " (asked too often: wait a few minutes)"
            trouble = name + (full if getattr(e, "code", 0) == 429 else " (busy)" if "busy" in str(e) else f" ({type(e).__name__}: {str(e)[:60]})")
        return got, trouble
    pairs = list(zip(NAMES[kind].split(","), SEARCH[kind]))
    with ThreadPoolExecutor(8) as ex:
        results = list(ex.map(one, pairs))
    if kind in RESERVE and sum(len(got) for got, _ in results) < min(6, int(o.get("n", 12))):
        results.append(one(("Openverse", RESERVE[kind])))
    lists, seen = [], set()
    for got, _ in results:
        keep = []
        for it in got:
            ok = it["kind"] == "reference" or it["rule"] in ("free", "credit") or (it["rule"] == "share" and "share" in o)
            if kind in ("pictures", "video") and re.search(UPSET, it["title"], re.I) and not re.search(UPSET, q, re.I):
                ok = False
            if kind == "sounds" and it.get("seconds", 1) > float(o.get("longest", 12)):
                ok = False
            if kind == "pictures" and it.get("w") and max(it["w"], it["h"] or 0) < 900:
                ok = False
            if kind == "music" and it.get("seconds") and it["seconds"] < float(o.get("seconds", 20)):
                ok = False
            key = it["file"] or it["page"]
            if ok and key not in seen:
                seen.add(key)
                keep.append(it)
        lists.append(keep)
    n, items = int(o.get("n", 12)), []
    while len(items) < (n * 3 if "plain" in o else n) and any(lists):       # one from each source in turn
        for li in lists:
            if li:
                items.append(li.pop(0))
    items = items[: n * 3 if "plain" in o else n]
    folder = o["to"]
    os.makedirs(folder, exist_ok=True)
    sheet = look(items, folder) if kind in ("pictures", "video", "icons") and items and "json" not in o else None
    if "plain" in o:
        even = [it for it in items if it.get("plain")]
        items = (even or items)[:n]
        sheet = look(items, folder)
    with open(os.path.join(folder, ".scout.json"), "w", encoding="utf-8") as f:
        json.dump({"kind": kind, "asked": q, "items": items}, f, ensure_ascii=False, indent=1)
    if "json" in o:
        print(json.dumps(items, ensure_ascii=False))
        return
    rows(items, o)
    for _, trouble in results:
        if trouble:
            print("  did not answer: " + trouble)
    if not items:
        print("Nothing found that may be used. Try fewer or more ordinary words: things, not ideas (\"door\", not \"opportunity\").")
        return
    if sheet:
        print(f"Look at {sheet}: the results with their numbers.")
    if kind in ("sounds", "music"):
        print("You cannot judge a sound by its name: take two or three, then ears.py tells you what they are like.")
    if kind != "refs":
        print("Next: scout.py take 1 3" + (f" --to {folder}" if folder != "media" else ""))
    else:
        print("Study how they move and why (take downloads a clip to look at with eyes.py). Then put them away and make your own.")


def grab(it, o, name):
    """Fetch one result. Returns the files it made."""
    folder, url = o["to"], it["file"]
    piece = "from" in o or "for" in o
    if url.startswith("pack:"):
        with open(os.path.join(os.path.dirname(PACK), os.path.basename(url[5:])), "rb") as f:
            raw = f.read()
        return [store(folder, name, sniff(raw) or "ogg", raw)]
    if url.startswith("nasa:"):
        options = ask(url[5:])
        want = ["~orig.jpg", "~large.jpg", "~orig.png", "~medium.jpg"] if it["kind"] == "picture" else ["~large.mp4", "~medium.mp4", "~orig.mp4", "~mobile.mp4"]
        url = next((x for w in want for x in options if x.endswith(w)), options[0]).replace("http://", "https://")
    if url.startswith("archive:"):
        d = ask(f"https://archive.org/metadata/{url[8:]}")
        films = [f for f in d["files"] if f["name"].lower().endswith(".mp4")]
        if not films:
            raise ValueError("it has no mp4")
        best = min(films, key=lambda f: abs(float(f.get("size", 0)) - 90_000_000))
        url = f"https://archive.org/download/{url[8:]}/{Q(best['name'])}"
        if not piece:
            raise ValueError(f"it is {float(best.get('length') or 0):.0f} s long: say which part with --from and --for")
    if url.startswith("font:"):
        base, names, it["by"] = font_files(url[5:])
        out = []
        for n in names:
            raw = fetch(base + Q(n))
            missing = cannot_write(raw, o.get("text", ""))
            if missing:
                raise ValueError("it cannot write " + " ".join(missing) + ". Take another one")
            out.append(store(folder, re.sub(r"\[.*?\]|\.ttf", "", n), "ttf", raw))
        lic = os.path.join(folder, os.path.basename(out[0]).rsplit(".", 1)[0] + "-OFL.txt")
        with open(lic, "wb") as f:                       # the licence has to travel with the font
            f.write(fetch(base + "OFL.txt"))
        return out + [lic]
    if url.startswith("owid:"):
        every = o.get("places") == "all"
        places = "~".join(country(p)[0] for p in o["places"].split(",")) if "places" in o and not every else ""
        # tab and time: many tables open as a map, and a map only knows one year
        tail = "?v=1&csvType=filtered&useColumnShortNames=true&tab=chart&time=earliest..latest" + (f"&country={places}" if places else "")
        table = fetch(f"https://ourworldindata.org/grapher/{url[5:]}.csv{tail.replace('filtered', 'full') if every else tail}").decode()
        about = ask(f"https://ourworldindata.org/grapher/{url[5:]}.metadata.json{tail}")
        lines = list(csv.DictReader(io.StringIO(table)))
        keys = list(lines[0]) if lines else []
        value = next((k for k in keys if k in about["columns"]), keys[-1] if keys else None)
        when = next((k for k in keys if k.lower() in ("year", "day")), None)
        col = about["columns"].get(value, {})
        series, codes = {}, {}
        for r in lines:
            if r.get("code"):
                codes[r[keys[0]]] = r["code"]
            if r.get(value) not in ("", None):
                x = r[when] if when else None
                series.setdefault(r[keys[0]], []).append([int(x) if x and re.fullmatch(r"-?\d+", x) else x, float(r[value])])
        it["by"] = (col.get("citationShort") or about["chart"].get("citation") or it["by"])[:200]
        called = o.get("as") or url[5:]
        out = [store(folder, called, "csv", table.encode()), store(folder, called, "json", json.dumps({"title": about["chart"]["title"], "about": col.get("descriptionShort", ""), "unit": col.get("shortUnit") or col.get("unit", ""), "source": it["by"], "page": it["page"], "codes": codes, "series": series}, ensure_ascii=False).encode())]
        print(f"     {len(series)} series" + (": " + "; ".join(f"{k} {v[0][0]}: {v[0][1]:g}" + (f" to {v[-1][0]}: {v[-1][1]:g}" if len(v) > 1 else ", one year only") for k, v in list(series.items())[:4]) if series else ""))
        return out
    if url.startswith("openui:"):
        base = "https://raw.githubusercontent.com/21ar/open-ui/main/"
        guide = ask(base + f"guides/references/{url[7:]}/DESIGN.md", raw=True).decode()
        clip = re.search(r"\((?:\.\./)+(library/[^)]+\.mp4)\)", guide)
        if not clip:
            raise ValueError("it has no recording")
        out = [store(os.path.join(folder, "study"), name, "mp4", fetch(base + clip[1], 80_000_000, 60))]
        said = re.search(r"## Behavior\s+(.+?)\n\n", guide, re.S)
        if said:
            print("     what it does: " + said[1][:300])
        return out
    if not url:
        raise ValueError(f"open it in a browser: {it['page']}")
    if piece:                                            # only the seconds you need, without fetching the whole film
        sound = it["kind"] in ("music", "sound")
        out = os.path.join(folder, re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:48] + (".wav" if sound else ".mp4"))
        keep = ["-vn", "-c:a", "pcm_s16le"] if sound else ["-an", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p"]
        r = fl.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-user_agent", AGENT, "-protocol_whitelist", "https,http,tls,tcp,crypto,httpproxy", "-ss", str(float(o.get("from", 0))), "-t", str(float(o.get("for", 8))), "-i", end_of(url), *keep, out])
        if r.returncode or not os.path.isfile(out):
            raise ValueError("ffmpeg could not read it: " + r.stderr.decode(errors="replace")[-160:])
        return [out]
    raw = fetch(url, 400_000_000 if it["kind"] == "video" else 80_000_000, 120)
    kind = sniff(raw)
    fits = {"picture": ("jpg", "png", "webp", "gif", "tif", "avif"), "icon": ("svg",), "video": ("mp4", "webm", "ogg", "avi"), "music": ("mp3", "ogg", "wav", "flac", "m4a"), "sound": ("mp3", "ogg", "wav", "flac", "m4a")}[it["kind"]]
    if kind not in fits:
        raise ValueError(f"what came back is not a {it['kind']}")
    return [store(folder, name, "ogv" if kind == "ogg" and it["kind"] == "video" else kind, raw)]


def take(numbers, o):
    try:
        with open(os.path.join(o["to"], ".scout.json"), encoding="utf-8") as f:
            last = json.load(f)
    except OSError:
        sys.exit("Search first, then take from the results.")
    done = 0
    for n in numbers:
        if not n.isdigit() or not 1 <= int(n) <= len(last["items"]):
            print(f"{n:>3}  there is no result {n}: the last search (\"{last['asked']}\") had {len(last['items'])}")
            continue
        it = last["items"][int(n) - 1]
        name = o.get("as") or it["title"].split(":")[-1]
        if "as" in o and len(numbers) > 1:
            name += f"-{done + 1}"
        try:
            files = grab(it, o, name)
        except (OSError, ValueError, KeyError) as e:
            print(f"{n:>3}  left out: {e}")
            continue
        if "cut" in o and it["kind"] == "picture":
            r = fl.run([sys.executable, "-I", os.path.join(HERE, "cutout.py"), files[0]], text=True)
            print("     " + (r.stdout.strip() or r.stderr.strip()).replace("\n", "\n     "))
            cut = files[0].rsplit(".", 1)[0] + "-cut.png"
            files += [cut] if os.path.isfile(cut) else []
        if it["kind"] != "reference":
            log(o["to"], it, files)
        done += 1
        print(f"{n:>3}  {', '.join(files)}" + {"credit": "   needs a credit line", "share": "   SHARE ALIKE: your film must carry the same licence"}.get(it["rule"], "") + (f"   note: {it['note']}" if it.get("note") and it["kind"] in ("picture", "video", "icon") else ""))
    if done and last["kind"] != "refs":
        print(f"Credits are kept in {os.path.join(o['to'], 'CREDITS.md')}.")
    if last["kind"] == "refs" and done:
        print("For study only: do not put these in a film and do not publish them.")
    sys.exit(0 if done else 1)


def main():
    pos, o, rest = [], {}, sys.argv[1:]
    flags = {"tall", "wide", "plain", "json", "share", "cut", "help"}
    while rest:
        x = rest.pop(0)
        if x.startswith("--"):
            k = x[2:]
            o[k] = True if k in flags else (rest.pop(0) if rest else sys.exit(f"{x} needs a value"))
        else:
            pos.append(x)
    o["to"] = o.get("to", "media")
    if not pos or "help" in o:
        print(__doc__.strip())
        return
    what, words = pos[0], pos[1:]
    if what == "credits":
        path = os.path.join(o["to"], "CREDITS.md")
        print(open(path, encoding="utf-8").read().strip() if os.path.isfile(path) else "Nothing was taken yet.")
    elif not words:
        sys.exit(f"What should I look for? Example: scout.py {what} \"...\"")
    elif what == "take":
        take(words, o)
    elif what == "map":
        make_map(" ".join(words), o)
    elif what == "brand":
        brand(words[0], o)
    elif what in SEARCH:
        search(what, " ".join(words), o)
    else:
        sys.exit(f"I can't look for {what!r}. Choose: " + ", ".join(SEARCH) + ", map, brand, take, credits.")


if __name__ == "__main__":
    try:
        main()
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        sys.exit(f"That did not work: {e}. Check the internet connection, or try again in a minute.")
