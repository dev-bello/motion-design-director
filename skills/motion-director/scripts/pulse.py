#!/usr/bin/env python3
"""pulse.py: measure how a film moves, breathes and sounds.

  python3 -I pulse.py <video> [--out DIR] [--json]

Prints a short report and writes two files to DIR (default: ./pulse-<name>/):
  pulse.png    the film's heartbeat: motion on top, sound below, colour strip at the bottom
  pulse.json   every number, for comparing films

What it measures
  joins    hard cuts, how long shots last, share of the film inside long unbroken shots
  motion   moves (start, length, where the speed peaks), holds, share of time something moves
  space    how much of the frame is quiet (empty or smooth), how often the ground colour flips
  sound    hits a second, tempo when there is a clear one
  sync     cuts and big moves on a sound hit, ALWAYS next to what pure chance would give

Read the sync line before saying "cut on the beat". With four hits a second, a random cut
lands within 50 ms of one about 40% of the time.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from filmlib import (Canvas, binom_tail, clock, envelope, frames, median, outdir, probe,  # noqa: E402
                     quantile, samples, smooth)

W, H = 64, 36            # motion is measured on tiny frames: enough to see what moves, fast to compare
STILL = 0.12             # mean change (0 to 255) below which a frame counts as still
CUT, CUT_RATIO = 9.0, 2.4
SYNC = 0.05              # seconds: closer than this reads as "together"


# ---------- picture ----------

def differences(path, times, fps):
    """Mean change per frame, plus the change from two frames back (to tell a cut from a flash)."""
    d1, d2, luma, prev, prev2 = [], [], [], None, None
    n = W * H
    for f in frames(path, W, H):
        luma.append(sum(f) / n)
        d1.append(sum(map(abs, map(int.__sub__, f, prev))) / n if prev else 0.0)
        d2.append(sum(map(abs, map(int.__sub__, f, prev2))) / n if prev2 else 0.0)
        prev2, prev = prev, f
    t = times if len(times) == len(d1) else [i / fps for i in range(len(d1))]
    return t, d1, d2, luma


def find_joins(t, d1, d2):
    """Hard cuts (the picture changes and stays changed) and flashes (it changes back)."""
    cuts, flashes = [], []
    for i in range(1, len(d1)):
        before = max(d1[max(0, i - 3):i] or [0])
        after = max(d1[i + 1:i + 4] or [0])
        if d1[i] < CUT:
            continue
        back = i + 1 < len(d1) and d1[i + 1] >= CUT and d2[i + 1] < 0.35 * min(d1[i], d1[i + 1])
        if back:
            flashes.append(t[i])
        elif d1[i] > CUT_RATIO * max(before, after, 0.6) and not (flashes and t[i] - flashes[-1] < 0.08):
            if not cuts or t[i] - cuts[-1] > 0.12:
                cuts.append(t[i])
    return cuts, flashes


def find_moves(t, d1, cuts, fps):
    """Bursts of movement between holds. peak: 0 = fastest at the start, 1 = fastest at the end."""
    e = list(d1)
    index = {round(c, 4) for c in cuts}
    for i, x in enumerate(t):                 # a cut is not a move: bridge it with its neighbours
        if round(x, 4) in index:
            e[i] = min(e[i - 1] if i else 0, e[i + 1] if i + 1 < len(e) else 0)
    e = smooth(e, 3)
    level = max(STILL * 2, quantile(e, 0.35))
    moves, i = [], 0
    while i < len(e):
        if e[i] <= level:
            i += 1
            continue
        j, gap = i, 0
        while j + 1 < len(e) and (e[j + 1] > level or gap < 2):
            gap = 0 if e[j + 1] > level else gap + 1
            j += 1
        j -= gap
        if j - i >= max(2, int(fps * 0.06)):
            seg = e[i:j + 1]
            k = seg.index(max(seg))
            moves.append({"start": t[i], "end": t[j], "peak_at": t[i + k], "peak": k / (len(seg) - 1),
                          "strength": max(seg)})
        i = j + 1
    return moves, e


def find_holds(t, e, cuts, shortest=0.4):
    """Stretches where nothing moves more than a breath."""
    level = max(STILL, 0.04 * quantile(e, 0.95))
    holds, start = [], None
    for i, x in enumerate(t):
        quiet = e[i] <= level and not any(abs(x - c) < 0.05 for c in cuts)
        if quiet and start is None:
            start = x
        if start is not None and (not quiet or i == len(t) - 1):
            if x - start >= shortest:
                holds.append((start, x))
            start = None
    return holds


def ground(path, every=5):
    """Colour of the frame's border over time, the flips between grounds, and the quiet share of the frame."""
    w, h = 32, 18
    edge = [i for i in range(w * h) if i % w in (0, w - 1) or i < w or i >= w * (h - 1)]
    strip, border = [], []
    for f in frames(path, w, h, "rgb24", fps=every):
        n = w * h
        strip.append(tuple(sum(f[c::3]) // n for c in range(3)))
        border.append(tuple(int(median([f[i * 3 + c] for i in edge])) for c in range(3)))
    far = lambda a, b: max(abs(x - y) for x, y in zip(a, b))
    flips, here, since = 0, border[0] if border else (0, 0, 0), 0
    for i, c in enumerate(border):
        if far(c, here) > 70:                       # a new ground counts once it has held for 0.4 s
            if all(far(border[j], c) < 40 for j in range(i, min(len(border), i + 2))):
                flips, here = flips + 1, c
        elif far(c, here) > 0:
            here = tuple((3 * a + b) // 4 for a, b in zip(here, c))
    quiet = []
    for f in frames(path, 64, 36, vf="scale=640:-2:flags=area,format=gray,sobel", fps=2):
        quiet.append(sum(1 for x in f if x < 6) / len(f))
    return strip, flips, quiet


# ---------- sound ----------

def hits(envs, hz=100):
    """Sound hits you would notice: sudden rises in the low, middle or high band that stand out
    from what surrounds them. Returns [(time, strength)] and the strength of every 10 ms step."""
    n = min(map(len, envs))
    strength = [0.0] * n
    for env in envs:
        floor = quantile(env, 0.98) - 34
        x = [max(v, floor) for v in env[:n]]
        for i in range(4, n):
            strength[i] += max(0.0, min(24.0, x[i] - max(x[i - 4], x[i - 3], x[i - 2])))
    marks, half = [], int(hz * 0.75)
    loud = quantile([v for v in strength if v > 0] or [0], 0.97)
    for i in range(2, n - 1):
        v = strength[i]
        if v < max(5.0, 0.3 * loud) or v < max(strength[max(0, i - 9):i + 10]):
            continue
        near = sorted(strength[max(0, i - half):i + half])
        if v > 3 * near[len(near) // 2] + 4 and (not marks or i / hz - marks[-1][0] >= 0.09):
            marks.append((i / hz, v))
    return marks, strength


def tempo(strength, hz=100):
    """Beats a minute from how the hits repeat, and how sure we are (under 2 = don't use it)."""
    if len(strength) < hz * 6:
        return None, 0.0
    m = sum(strength) / len(strength)
    v = [x - m for x in smooth(strength, 3)]
    ac = {}
    for lag in range(int(hz * 60 / 190), int(hz * 60 / 60) + 1):
        ac[lag] = sum(map(float.__mul__, v[lag:], v[:-lag])) / (len(v) - lag)
    score = {lag: ac[lag] + 0.5 * ac.get(lag * 2, 0) for lag in ac}
    best = max(score, key=score.get)
    spread = median([abs(x) for x in ac.values()]) or 1e-9
    return round(60 * hz / best, 1), round(ac[best] / spread, 1)


def together(events, marks, length, tol=SYNC):
    """How many events sit on a hit, what chance would give, and how surprising that is."""
    if not events or not marks:
        return None
    ok = sum(any(abs(e - m) <= tol for m in marks) for e in events)
    cover, end = 0.0, 0.0
    for m in sorted(marks):
        a, b = max(end, m - tol), min(length, m + tol)
        if b > a:
            cover += b - a
        end = max(end, m + tol)
    p = cover / length
    return {"on": ok, "of": len(events), "chance": p, "p_value": binom_tail(ok, len(events), p)}


def verdict(s):
    if s is None:
        return "nothing to compare"
    seen, luck = s["on"] / s["of"], s["chance"]
    if s["of"] < 5:
        word = "too few to say"
    elif s["p_value"] < 0.01:
        word = "real sync"
    elif s["p_value"] < 0.05:
        word = "probably on purpose"
    else:
        word = "no better than chance"
    return f"{s['on']} of {s['of']} ({seen:.0%}); chance would give {luck:.0%}: {word}"


# ---------- the picture ----------

def draw(path, t, e, cuts, flashes, holds, env, marks, strip, length):
    w, top, mid, low = 1600, 210, 360, 420
    c = Canvas(w, low + 26, (16, 17, 20))
    x = lambda s: int(s / length * (w - 1))
    for a, b in holds:
        c.rect(x(a), 0, x(b), top, (30, 36, 46))
    big = max(quantile(e, 0.995), 1e-6)
    last = 0
    for i, s in enumerate(t):
        y = int(min(1, (e[i] / big) ** 0.6) * (top - 14))
        nx = max(last + 1, x(s) + 1)
        c.rect(last, top - y, nx, top, (110, 205, 255))
        last = nx
    if env:
        loud = quantile(env, 0.995)
        for i, v in enumerate(env):
            y = int(max(0, min(1, (v - loud + 36) / 36)) * (mid - top - 16))
            c.rect(x(i / 100), mid - y, x((i + 1) / 100) + 1, mid, (128, 214, 122))
        for m, _ in marks:
            c.rect(x(m), top + 3, x(m) + 2, top + 13, (255, 214, 74))
    for s in cuts:
        c.rect(x(s), 0, x(s) + 2, mid, (255, 84, 84))
    for s in flashes:
        c.rect(x(s), 0, x(s) + 2, mid, (255, 120, 255))
    for i, col in enumerate(strip):
        c.rect(i * w / len(strip), mid + 2, (i + 1) * w / len(strip) + 1, low, col)
    step = next(s for s in (1, 2, 5, 10, 20, 30, 60, 120, 300) if length / s <= 24)
    s = 0
    while s <= length:
        c.rect(x(s), low, x(s) + 1, low + 7, (150, 150, 160))
        c.text(x(s) + 4, low + 9, f"{int(s // 60)}:{int(s % 60):02d}", (190, 190, 200), 2)
        s += step
    c.save(path)


# ---------- main ----------

def measure(path):
    p = probe(path)
    t, d1, d2, luma = differences(path, p["times"], p["fps"])
    if len(t) < 3:
        sys.exit("The video has fewer than three frames.")
    length = max(p["duration"], t[-1] + 1 / p["fps"])
    cuts, flashes = find_joins(t, d1, d2)
    moves, e = find_moves(t, d1, cuts, p["fps"])
    holds = find_holds(t, e, cuts)
    strip, flips, quiet = ground(path)
    env, marks, bpm, sure = [], [], None, 0.0
    if p["audio"]:
        bands = [envelope(samples(path, 22050, f), 22050) for f in
                 ("lowpass=f=160", "highpass=f=300,lowpass=f=3000", "highpass=f=4500")]
        env = envelope(samples(path), 22050)
        if env and max(env) > -60:
            marks, strength = hits(bands)
            bpm, sure = tempo(strength)
    shots = [b - a for a, b in zip([0.0] + cuts, cuts + [length])]
    big = sorted(moves, key=lambda m: -m["strength"])[:max(6, int(length / 3))]
    mt = [m for m, _ in marks]
    still = sum(1 for x in e if x <= STILL) / len(e)
    thirds = [sum(e[int(len(e) * a / 3):int(len(e) * (a + 1) / 3)]) / max(1, len(e) // 3) for a in range(3)]
    top = max(thirds) or 1
    return {
        "file": os.path.basename(path), "seconds": round(length, 2), "size": [p["width"], p["height"]],
        "fps": round(p["fps"], 2),
        "cuts": [round(c, 3) for c in cuts], "flashes": [round(c, 3) for c in flashes],
        "cuts_per_10s": round(len(cuts) / length * 10, 2), "median_shot": round(median(shots), 2),
        "longest_shot": round(max(shots), 2),
        "share_in_long_shots": round(sum(s for s in shots if s >= 5) / length, 2),
        "moves": [{k: round(v, 3) for k, v in m.items()} for m in moves],
        "median_move": round(median([m["end"] - m["start"] for m in moves]), 2),
        "holds": [[round(a, 2), round(b, 2)] for a, b in holds],
        "median_hold": round(median([b - a for a, b in holds]), 2),
        "time_moving": round(1 - still, 2),
        "energy_by_third": [round(x / top, 2) for x in thirds],
        "quiet_frame": round(median(quiet), 2), "ground_flips": flips,
        "brightness": round(median(luma) / 255, 2),
        "hits_per_second": round(len(marks) / length, 2), "tempo": bpm, "tempo_confidence": sure,
        "cut_sync": together(cuts, mt, length), "move_sync": together([m["start"] for m in big], mt, length),
        "sound": bool(marks),
    }, (t, e, cuts, flashes, holds, env, marks, strip, length)


def report(m):
    print(f"{m['file']}: {m['seconds']} s, {m['size'][0]} x {m['size'][1]}, {m['fps']} frames a second")
    print(f"  joins   {len(m['cuts'])} hard cuts ({m['cuts_per_10s']} every 10 s), median shot {m['median_shot']} s, "
          f"longest {m['longest_shot']} s, {m['share_in_long_shots']:.0%} of the film in shots of 5 s or more")
    if m["flashes"]:
        print(f"          {len(m['flashes'])} one-frame flashes at " + ", ".join(clock(x) for x in m["flashes"][:12]))
    print(f"  motion  something moves {m['time_moving']:.0%} of the time; {len(m['moves'])} moves, median {m['median_move']} s; "
          f"{len(m['holds'])} holds" + (f", median {m['median_hold']} s" if m["holds"] else ""))
    a, b, c = m["energy_by_third"]
    print(f"          energy by third: {a} / {b} / {c} (1 = the busiest third)")
    print(f"  space   {m['quiet_frame']:.0%} of the frame is quiet; the ground colour flips {m['ground_flips']} times")
    if m["sound"]:
        beat = (f"tempo {m['tempo']} a minute (confidence {m['tempo_confidence']})" if (m["tempo_confidence"] or 0) >= 4
                else "no clear tempo")
        print(f"  sound   {m['hits_per_second']} hits a second, {beat}")
        print(f"  sync    cuts on a hit: {verdict(m['cut_sync'])}")
        print(f"          big moves starting on a hit: {verdict(m['move_sync'])}")
    else:
        print("  sound   none, or silent")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args or "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
        return
    path = args[0]
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else \
        "pulse-" + os.path.splitext(os.path.basename(path))[0]
    if "--out" in sys.argv and out in args:
        args.remove(out)
        path = args[0]
    m, parts = measure(path)
    if "--json" in sys.argv:
        print(json.dumps(m))
    else:
        report(m)
    outdir(os.path.join(out, "x"))
    draw(os.path.join(out, "pulse.png"), *parts)
    with open(os.path.join(out, "pulse.json"), "w") as f:
        json.dump(m, f, indent=1)
    if "--json" not in sys.argv:
        print(f"  wrote   {os.path.join(out, 'pulse.png')} and pulse.json")


if __name__ == "__main__":
    main()
