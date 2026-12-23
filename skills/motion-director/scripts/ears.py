#!/usr/bin/env python3
"""ears.py: tells you what a sound is like, in words and numbers, so that you can choose without hearing it.

  ears.py song.mp3                                          tempo, key, colour, energy, where it lifts, how it ends
  ears.py a.mp3 b.mp3 c.mp3 --for "calm hopeful" --seconds 40 --voice     best fit first, and which part to use
  ears.py whoosh.wav thud.ogg                               short sounds: what each one could be used for
  ears.py song.mp3 --grid                                   the time of every beat, to put moves on
  ears.py a.wav b.wav c.wav --look sounds.png               a picture of each: time to the right, low to high, bright = loud

  --for WORDS   the feeling: calm, warm, hopeful, happy, playful, premium, confident, driving, epic, tense, dark, sad, dreamy ...
  --seconds N   length of the film      --voice   somebody speaks over it      --json

Run with python3 -I. Needs only ffmpeg. It measures. Whether a piece of music is good, only a person can hear.
"""
import array
import json
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filmlib as fl  # noqa: E402
import pulse  # noqa: E402

HZ = 100
NOTE = 0.72                                              # with this share in four semitones it is a note, below it is noise or a thump
BANDS = ((20, 150), (150, 500), (500, 2000), (2000, 6000), (6000, 11000))
NOTES = "C C# D D# E F F# G G# A A# B".split()
MAJOR = (6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88)      # how much each step of the scale
MINOR = (6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17)      # belongs to a key (Krumhansl and Kessler)


# ---------- measuring ----------

def about(path):
    fl.need("ffmpeg", "ffprobe")
    if not os.path.isfile(path):
        sys.exit(f"No such file: {path}")
    r = fl.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate,channels:format=duration", "-of", "json", path], text=True)
    try:
        d = json.loads(r.stdout)
        return float(d["format"]["duration"]), d["streams"][0]
    except (ValueError, KeyError, IndexError):
        sys.exit(f"There is no sound I can read in {path}")


def bands(path):
    """Power in five parts of the range, a hundred times a second. In dB."""
    n = len(BANDS)
    chain = f"[0:a:0]apad=pad_dur=0.1,aresample=22050,aformat=sample_fmts=fltp:channel_layouts=mono,asplit={n}" + "".join(f"[i{k}]" for k in range(n))
    for k, (lo, hi) in enumerate(BANDS):
        chain += f";[i{k}]" + (f"highpass=f={lo},highpass=f={lo}," if k else "highpass=f=20,") + (f"lowpass=f={hi},lowpass=f={hi}," if k < n - 1 else "") + f"aeval=val(0)*val(0):c=same,aresample=1000,aformat=sample_fmts=fltp:channel_layouts=mono[o{k}]"
    chain += ";" + "".join(f"[o{k}]" for k in range(n)) + f"amerge=inputs={n}[o]"
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-filter_complex", chain, "-map", "[o]", "-f", "f32le", "-"], capture_output=True, stdin=subprocess.DEVNULL)
    a = array.array("f")
    a.frombytes(raw.stdout[: len(raw.stdout) // (4 * n) * 4 * n])
    if sys.byteorder == "big":
        a.byteswap()
    step, out = 1000 // HZ, []
    for k in range(n):
        ch = a[k::n]
        out.append([10 * math.log10(max(1e-10, sum(ch[i:i + step]) / step)) for i in range(0, len(ch) - step + 1, step)])
    return out


CUBE = [(v / 255) ** 3 for v in range(256)]             # the picture keeps the cube root: 70 dB fit into 256 greys


def notes(path, peak, fps=5):
    """How strong every semitone is, a few times a second: ten octaves from E0."""
    raw = fl.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-filter_complex",
                  f"[0:a:0]volume={-1 - (peak if peak is not None else -1):.1f}dB,aformat=channel_layouts=stereo,apad=pad_dur=0.3,showcqt=s=480x20:fps={fps}:bar_h=2:axis_h=0:sono_h=18:sono_v=32:bar_v=32:sono_g=3:bar_g=3:count=2:tc=0.33:csp=bt709,crop=480:2:0:4,format=gray,scale=120:1:flags=area[v]",
                  "-map", "[v]", "-f", "rawvideo", "-"]).stdout
    return [[CUBE[v] for v in raw[i:i + 120]] for i in range(0, len(raw) - 119, 120)]


def loud(path):
    r = fl.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-vn", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], text=True, errors="replace").stderr
    tail = r[r.rfind("Summary:"):]
    get = lambda k: next((float(x) for x in re.findall(rf"\n\s*{k}:\s+(-?[\d.]+)", tail)), None)
    return get("I"), get("LRA"), get("Peak")


def key(pitch):
    """The key, major or minor, and how far that is ahead of the opposite guess."""
    c = [0.0] * 12
    for row in pitch:
        top = max(row[24:96])
        if top < 0.003:
            continue
        for i in range(24, 96):                          # E2 to D#8: below is rumble, above is hiss
            v = row[i] / top
            c[(i + 4) % 12] += v * v
    m = sum(c) / 12
    if not m:
        return None, 0.0, 0.0
    v = [x - m for x in c]

    def fit(shape, root):
        s = [shape[(i - root) % 12] for i in range(12)]
        k = sum(s) / 12
        s = [x - k for x in s]
        return sum(a * b for a, b in zip(v, s)) / (math.sqrt(sum(a * a for a in v) * sum(b * b for b in s)) or 1)
    best = sorted(((fit(shape, root), root, name) for shape, name in ((MAJOR, "major"), (MINOR, "minor")) for root in range(12)), reverse=True)
    maj, mnr = max(x for x in best if x[2] == "major")[0], max(x for x in best if x[2] == "minor")[0]
    return f"{NOTES[best[0][1]]} {best[0][2]}", round(best[0][0], 2), round(maj - mnr, 3)


def listen(path, many=False):
    """Everything, as numbers. With many files one bad one does not stop the others."""
    try:
        return hear(path)
    except SystemExit as e:
        if not many:
            raise
        return str(e.code), None


def hear(path):
    long, stream = about(path)
    b = bands(path)
    n = min(map(len, b))
    if not n:
        sys.exit(f"There is no sound I can read in {path}")
    power = [sum(10 ** (x[i] / 10) for x in b) for i in range(n)]
    level = [10 * math.log10(max(1e-10, p)) for p in power]
    top = fl.quantile(level, 0.95)
    heard = [i for i in range(n) if level[i] > top - 45]
    if top < -75 or not heard:
        sys.exit(f"{path} is silent.")
    first, last = heard[0], heard[-1]
    share = [fl.median([b[k][i] - level[i] for i in heard if level[i] > top - 20]) for k in range(5)]
    i, lra, peak = loud(path)
    pitch = notes(path, peak, 5 if long > 8 else 20)
    marks, strength = pulse.hits([[max(a, c) for a, c in zip(b[0][:n], b[1])], b[2][:n], [max(a, c) for a, c in zip(b[3][:n], b[4])]], HZ)
    bpm, sure = pulse.tempo(strength, HZ)
    # brightness: where the middle of the energy lies, in octaves
    mids = [math.log2(math.sqrt(lo * hi)) for lo, hi in BANDS]
    w = [sum(10 ** (b[k][j] / 20) for j in heard) for k in range(5)]
    centre = 2 ** (sum(a * c for a, c in zip(w, mids)) / sum(w))
    # peaked = notes, flat = noise: how much of the power sits in the four strongest semitones
    sums = sorted((sum(row[i] ** 2 for row in pitch) for i in range(12, 108)), reverse=True)
    m = {"file": path, "seconds": round(long, 2), "loudness": i, "range": lra, "peak": peak, "channels": stream.get("channels"), "bpm": bpm if sure >= 2.5 else None, "bpm_sure": sure, "hits_a_second": round(len(marks) / max(0.5, (last - first) / HZ), 2),
         "centre_hz": round(centre), "share_db": [round(x, 1) for x in share], "tone": round(sum(sums[:4]) / sum(sums), 2) if sums and sum(sums) else 0.0, "starts": round(first / HZ, 2), "stops": round((last + 1) / HZ, 2)}
    m["key"], m["key_sure"], m["major_minor"] = key(pitch)
    return m, {"level": level, "bands": b, "marks": marks, "strength": strength, "pitch": pitch, "top": top}


# ---------- short sounds ----------

def effect(m, x):
    """What a short sound does: how it begins, where it hits, how it leaves, and what that is good for."""
    lv, top = x["level"], max(x["level"])
    p = [10 ** (v / 10) for v in lv]
    s = [sum(p[max(0, i - 1):i + 2]) / len(p[max(0, i - 1):i + 2]) for i in range(len(p))]
    blows = []                                           # separate hits: 6 dB up within 30 ms, and quiet in between
    for i in range(3, len(s)):
        if s[i] > max(s) * 0.12 and s[i] > 4 * min(s[i - 3:i]) and (not blows or i - blows[-1] > 9 and min(s[blows[-1]:i]) < 0.12 * max(s[blows[-1]:blows[-1] + 6])):
            blows.append(i)
    peak = s.index(max(s))
    begin = next(i for i, v in enumerate(s) if v >= max(s) * 0.01)
    half = next(i for i, v in enumerate(s) if v >= max(s) * 0.5)
    end = max(i for i, v in enumerate(s) if v >= max(s) * 0.001)
    rise, tail = (half - begin) * 1000 // HZ, (end - peak) * 1000 // HZ
    b = x["bands"]
    mids = [math.log2(math.sqrt(lo * hi)) for lo, hi in BANDS]

    def colour(i0, i1):
        w = [sum(10 ** (b[k][i] / 20) for i in range(max(0, i0), min(len(lv), max(i1, i0 + 1)))) for k in range(5)]
        return sum(a * c for a, c in zip(w, mids)) / (sum(w) or 1)
    third = max(1, (end - begin) // 3)
    glide = colour(end - third, end) - colour(begin, begin + third)          # octaves: up is positive
    low, high = m["share_db"][0], max(m["share_db"][3:])
    long, note = (end - begin) / HZ, None
    rows = x["pitch"]
    if m["tone"] > NOTE and rows:
        c = [sum(r[i] for r in rows) for i in range(120)]
        i = max(range(12, 108), key=lambda i: c[i])
        note = f"{NOTES[(i + 4) % 12]}{(i + 4) // 12}"
    where = (peak - begin) / max(1, end - begin)
    deep, ring = m["centre_hz"] < 450 or low > -4, m["tone"] >= NOTE
    if rise > 90 and where > 0.72 and long > 0.7:
        use = ["swell or riser: ends exactly on the big moment, then silence"]
    elif rise > 60 and ring and not deep:
        use = ["soft swell: something opens or appears"]
    elif rise > 60:
        use = ["flick or slide: a card, a page, a swipe"] if long < 0.35 else ["whoosh: put its loudest point where the thing is fastest"]
    elif deep:
        use = ["heavy landing: a large thing arrives, the logo lands"] if long > 0.25 else ["soft landing or press: a small thing arrives, a finger comes down"]
    elif long < 0.09:
        use = ["tick or click: a press, a count, a cursor"]
    elif ring:
        use = ["chime: success, a message, the last note"] if long > 0.35 else ["blip: a switch, a selection"]
    else:
        use = ["knock, snap or tap: contact between hard things"] if high > -12 else ["dull tap: contact between soft things"]
    if len(blows) > 2:
        use = [f"a series of {len(blows)}: footsteps, typing, knocking, counting. Or cut one out"]
        rise = 0
    if long > 4:
        use = ["bed: a room, weather, a crowd. Loop it quietly under everything"]
    m.update({"hit": round((half if rise <= 60 else peak) / HZ, 3), "rise_ms": rise, "tail_ms": tail, "heard": round(long, 2), "glide_octaves": round(glide, 1), "note": note, "blows": [round(i / HZ, 2) for i in blows] if len(blows) > 2 else [], "use": use[0]})
    return m


# ---------- music ----------

def shape(m, x, ask):
    """Where it grows, where it drops, and which part to take."""
    lv = fl.smooth(x["level"], 2 * HZ)
    busy = fl.smooth([10 ** (v / 20) if v > 0 else 0 for v in x["strength"]] + [0] * (len(lv) - len(x["strength"])), 4 * HZ)
    high = fl.smooth([max(a, c) for a, c in zip(x["bands"][3], x["bands"][4])][: len(lv)], 2 * HZ)
    top, tb, th = fl.quantile(lv, 0.95), fl.quantile(busy, 0.95) or 1, fl.quantile(high, 0.95)
    force = [0.5 * max(0, 1 + (a - top) / 24) + 0.25 * min(1, b / tb) + 0.25 * max(0, 1 + (c - th) / 30) for a, b, c in zip(lv, busy, high)]
    n, w, lifts, drops = len(force), 4 * HZ, [], []
    change = [0.0] * n
    for i in range(w, n - w, 10):
        change[i] = sum(force[i:i + w:20]) / len(range(i, i + w, 20)) - sum(force[i - w:i:20]) / len(range(i - w, i, 20))
    for i in range(w, n - w, 10):
        near = change[max(0, i - w):i + w:1]
        if abs(change[i]) > 0.13 and abs(change[i]) == max(map(abs, near)):
            (lifts if change[i] > 0 else drops).append(round(i / HZ, 1))
    q = [sum(force[k * n // 8:(k + 1) * n // 8]) / max(1, n // 8) for k in range(8)]
    m["energy_line"] = "".join("▁▂▃▄▅▆▇█"[min(7, max(0, int(v * 8)))] for v in q)
    late, early = sum(q[4:7]) / 3, sum(q[0:2]) / 2
    m["course"] = "builds" if late - early > 0.12 else "falls away" if early - late > 0.12 else "stays level"
    m["lifts"], m["drops"] = lifts[:8], drops[:8]
    end = fl.quantile(lv[max(0, int(m["stops"] * HZ) - 3 * HZ):int(m["stops"] * HZ)], 0.5) - top
    m["ends"] = "with a fade" if end < -14 else "with a real ending" if m["seconds"] - m["stops"] < 4 and end < -3 else "in the middle of things"
    # beats
    if m["bpm"]:
        beat = 60 * HZ / m["bpm"]
        st = fl.smooth(x["strength"], 3)
        phase = max(range(int(beat)), key=lambda p: sum(st[int(p + k * beat)] for k in range(int((len(st) - p - 1) / beat))))
        m["first_beat"], m["beat"] = round(phase / HZ, 2), round(beat / HZ, 4)
    # the part to use: starts lower than it ends, a lift two thirds in, on a beat
    long = float(ask.get("seconds", 0))
    if long and long < m["stops"] - m["starts"] - 1:
        step = m.get("beat", 0.5) * (4 if m.get("beat") else 1)
        best, t = (-9, 0.0), m["starts"] if not m.get("beat") else m["first_beat"]
        while t + long <= m["stops"]:
            a, b, c = (sum(force[int(u * HZ):int(v * HZ)]) / max(1, int(v * HZ) - int(u * HZ)) for u, v in ((t, t + long * .2), (t + long * .2, t + long * .65), (t + long * .65, t + long * .95)))
            s = 0.8 * (c - a) + 0.4 * (b - a) + 0.7 * max([math.exp(-(((li - t) / long - 0.68) / 0.16) ** 2) for li in lifts if t < li < t + long] or [0]) + 0.2 * (t < m["starts"] + 1) + 0.25 * (abs(t + long - m["stops"]) < 1.5)
            if s > best[0]:
                best = (s, t)
            t += step
        m["use_from"] = round(best[1], 2)
        inside = [round(li - best[1], 1) for li in lifts if 0 < li - best[1] < long]
        m["use_lifts"] = inside
    speech = [max(x["bands"][1][i], x["bands"][2][i]) - x["level"][i] for i in range(0, len(lv), 5) if x["level"][i] > top - 20]
    move = [abs(x["bands"][2][i] - x["bands"][2][i - 20]) for i in range(20, len(x["bands"][2]), 10) if x["level"][i] > top - 20]
    m["voice_room"] = round(max(0, min(1, 1.15 - (fl.median(speech) + 6) / 9 - fl.median(move) / 16)), 2)
    return m


# What a feeling sounds like: energy and mood from 0 to 1, and tempo. The places come from 92 pieces whose composer had labelled them.
FEEL = {
    "calm": (.18, .57, 50, 90), "peaceful": (.15, .6, 50, 85), "gentle": (.22, .62, 55, 95), "warm": (.28, .7, 60, 105), "hopeful": (.36, .68, 70, 120), "uplifting": (.38, .7, 80, 130), "inspiring": (.45, .66, 75, 125),
    "happy": (.6, .76, 95, 135), "joyful": (.64, .76, 100, 140), "playful": (.62, .74, 95, 140), "funny": (.5, .78, 90, 150), "premium": (.38, .58, 65, 110), "elegant": (.25, .58, 60, 105), "confident": (.64, .6, 85, 120),
    "modern": (.62, .6, 90, 125), "tech": (.64, .57, 95, 128), "cool": (.55, .6, 80, 115), "driving": (.78, .5, 110, 160), "energetic": (.82, .58, 115, 170), "fast": (.82, .55, 125, 180), "urgent": (.8, .4, 110, 165),
    "epic": (.52, .41, 70, 150), "heroic": (.6, .5, 80, 150), "proud": (.56, .6, 75, 125), "tense": (.52, .34, 60, 140), "suspense": (.44, .38, 60, 130), "mystery": (.55, .34, 55, 110), "curious": (.48, .52, 80, 125),
    "dark": (.58, .3, 50, 120), "scary": (.5, .28, 45, 120), "serious": (.32, .4, 55, 105), "sad": (.1, .3, 45, 85), "nostalgic": (.22, .5, 60, 100), "emotional": (.25, .42, 55, 100), "dreamy": (.34, .55, 55, 100), "night": (.5, .45, 70, 115),
}


def feel(m):
    """Energy (calm to driving) and mood (dark to bright), both 0 to 1. Fitted on 92 pieces their composer had labelled: many
    hits and much treble mean energy, one clear key means calm. Major, busy and clear mean bright. Tested on pieces it had not
    seen: of a driving and a calm one, the driving one scored higher 9 times in 10. Bright against dark: 7 to 8 times in 10."""
    busy = math.log2(0.3 + m["hits_a_second"])
    m["energy"] = round(max(0, min(1, 2.283 + 0.1704 * busy + 0.02797 * max(-40, m["share_db"][4]) - 1.5629 * m["key_sure"])), 2)
    m["mood"] = round(max(0, min(1, -1.2 + 0.384 * busy + 1.7028 * m["major_minor"] + 1.4152 * m["key_sure"])), 2)
    return m


def fit(m, ask):
    """0 to 100: how close to what was asked. Says why not."""
    words = [w for w in re.findall(r"[a-z]+", ask.get("for", "").lower()) if w in FEEL]
    why, s = [], 100.0
    if words:
        e, d, lo, hi = (sum(FEEL[w][k] for w in words) / len(words) for k in range(4))
        for name, got, want in (("energy", m["energy"], e), ("mood", m["mood"], d)):
            off = got - want
            s -= 60 * max(0, abs(off) - 0.08)
            if abs(off) > 0.2:
                why.append({"energy": ("calmer", "more driving"), "mood": ("darker", "brighter")}[name][off > 0] + " than asked")
        if m["bpm"]:
            near = min(abs(k * m["bpm"] - min(max(k * m["bpm"], lo), hi)) for k in (0.5, 1, 2))
            s -= min(20, near / 2)
    if ask.get("voice"):
        s -= 35 * max(0, 0.55 - m["voice_room"])
        if m["voice_room"] < 0.35:
            why.append("busy where a voice lives")
    long = float(ask.get("seconds", 0))
    if long > m["stops"] - m["starts"] + 0.5:
        s -= 30
        why.append(f"only {m['stops'] - m['starts']:.0f} s long")
    if long and m["course"] == "falls away":
        s -= 5
    m["fit"], m["why_not"] = round(max(0, s)), why
    return m


# ---------- words ----------

def pick(v, *steps):
    return next(name for limit, name in steps if v <= limit)


def tell(m):
    name = os.path.basename(m["file"])
    if "use" in m:
        print(f"{name}: {m['use']}")
        print(f"    heard {m['heard']} s, " + (f"hits at {', '.join(f'{t:.2f}' for t in m['blows'][:12])} s. " if m["blows"] else f"hits at {m['hit']:.2f} s, rises in {m['rise_ms']} ms, rings {m['tail_ms']} ms. ") + pick(m["centre_hz"], (300, "Deep"), (700, "Full"), (1500, "Clear"), (99999, "Sharp")) + (f", note {m['note']}" if m["note"] else ", no clear note") +
              (", glides up" if m["glide_octaves"] > 0.5 else ", glides down" if m["glide_octaves"] < -0.5 else "") + f". Loudest {m['peak']} dB" + (". On a phone hardly anything is left of it: add a click on top" if 0.3 * 10 ** (m["share_db"][1] / 10) + sum(10 ** (v / 10) for v in m["share_db"][2:]) < 0.08 else ""))
        return
    head = f"{name}: " + (f"fit {m['fit']}. " if "fit" in m else "")
    print(head + pick(m["energy"], (.2, "very calm"), (.38, "calm"), (.55, "moving"), (.72, "lively"), (1, "driving")) + ", " + pick(m["mood"], (.25, "dark"), (.42, "serious"), (.6, "neutral"), (.78, "warm to bright"), (1, "bright")) +
          f", {pick(m['centre_hz'], (350, 'soft and deep'), (650, 'round'), (1100, 'open'), (99999, 'crisp'))} sound" + (f". Not ideal: {', '.join(m['why_not'])}" if m.get("why_not") else ""))
    print(f"    {fl.clock(m['seconds'])} long, " + (f"{m['bpm']:g} beats a minute" if m["bpm"] else "no steady beat") + (f", {m['key']}" + (" (a guess)" if m["key_sure"] < 0.75 else "") if m["key"] else "") + f", {m['loudness']} LUFS")
    print(f"    {m['energy_line']}  {m['course']}" + (f", lifts at {', '.join(fl.clock(t) for t in m['lifts'][:5])}" if m["lifts"] else "") + (f", drops at {', '.join(fl.clock(t) for t in m['drops'][:4])}" if m["drops"] else "") + f". Ends {m['ends']}")
    print("    under a voice: " + pick(m["voice_room"], (.3, "it gets in the way, keep it low or choose another"), (.55, "works when it ducks"), (1, "leaves room")) + (f". Use from {m['use_from']} s" + (f": lifts {', '.join(str(t) for t in m['use_lifts'][:3])} s into the film" if m["use_lifts"] else "") if "use_from" in m else ""))


def look(items, path):
    """Sounds as pictures, numbered, so that they can be compared by eye."""
    W, H, cols = 420, 190, 4
    n = len(items)
    c = fl.Canvas(cols * (W + 8) - 8 if n >= cols else n * (W + 8) - 8, math.ceil(n / cols) * (H + 34) - 8, (10, 10, 12))

    def one(m):
        raw = fl.run(["ffmpeg", "-nostdin", "-v", "error", "-i", m["file"], "-filter_complex",
                      f"[0:a:0]aformat=channel_layouts=mono,asplit[a][b];[a]showspectrumpic=s={W}x{H - 50}:legend=0:scale=log:fscale=log:color=intensity:drange=80,scale={W}:{H - 50},format=rgb24[s];"
                      f"[b]showwavespic=s={W}x50:colors=0xf4f1ea:scale=sqrt,format=rgb24[w];[s][w]vstack", "-frames:v", "1", "-f", "rawvideo", "-"]).stdout
        return raw if len(raw) == W * H * 3 else None
    with ThreadPoolExecutor(4) as ex:
        for i, raw in enumerate(ex.map(one, items)):
            x, y = i % cols * (W + 8), i // cols * (H + 34)
            for r in range(H if raw else 0):
                at = ((y + 26 + r) * c.w + x) * 3
                c.px[at:at + W * 3] = raw[r * W * 3:(r + 1) * W * 3]
            name = os.path.splitext(os.path.basename(items[i]["file"]))[0][:34]
            c.text(x + 2, y + 6, f"{i + 1} {name}  {items[i]['seconds']:.2f}", (240, 236, 226), 3 if len(name) < 24 else 2)
    c.save(fl.outdir(path))
    print(f"Look at {path}: {n} sounds, numbered in the order they are listed here.")


def main():
    files, o, rest = [], {}, sys.argv[1:]
    while rest:
        a = rest.pop(0)
        if a in ("--voice", "--json", "--grid", "--help"):
            o[a[2:]] = True
        elif a.startswith("--"):
            o[a[2:]] = rest.pop(0) if rest else sys.exit(f"{a} needs a value")
        else:
            files.append(a)
    if not files or "help" in o:
        print(__doc__.strip())
        return
    unknown = [w for w in re.findall(r"[a-z]+", o.get("for", "").lower()) if w not in FEEL and len(w) > 2]
    if unknown and "json" not in o:
        print(f"I don't know how {', '.join(unknown)} sounds. I know: {', '.join(FEEL)}.\n")
    out = []
    with ThreadPoolExecutor(4) as ex:
        heard = list(ex.map(lambda p: listen(p, len(files) > 1), files))
    for m, x in heard:
        if x is None:
            print(m)
            continue
        if m["stops"] - m["starts"] < 8 and "seconds" not in o and "for" not in o:
            out.append(effect(m, x))
            continue
        shape(m, x, o)
        feel(m)
        if "for" in o or "voice" in o or "seconds" in o:
            fit(m, o)
        out.append(m)
        if "grid" in o and m.get("beat"):
            m["beats"] = [round(m["first_beat"] + k * m["beat"], 3) for k in range(int((m["stops"] - m["first_beat"]) / m["beat"]) + 1)]
    out.sort(key=lambda m: -m.get("fit", 0))
    if "json" in o:
        print(json.dumps(out, ensure_ascii=False))
        return
    if "look" in o:
        look(out[:24], o["look"])
    for m in out:
        tell(m)
        if m.get("beats"):
            print("    beats: " + " ".join(f"{t:.2f}" for t in m["beats"]))


if __name__ == "__main__":
    main()
