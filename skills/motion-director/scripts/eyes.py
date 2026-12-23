#!/usr/bin/env python3
"""eyes.py: turn a film into still pictures that show how it moves.

  python3 -I eyes.py sheet <video> <out.jpg> [--every S | --count N] [--cols N]
      The whole film at a glance, each frame with its time. Start here.

  python3 -I eyes.py strip <video> <out.jpg> --at S [--for S] [--step N] [--cols N] [--crop X,Y,W,H]
      Every frame of a short stretch, in order. Count frames to time a move; look for the swap,
      the blur, the overshoot. Default: 0.6 s.

  python3 -I eyes.py curves <video> <out.png> --at S --for S --row PCT | --col PCT [--band PCT]
      Motion drawn as a graph. Takes one row (or column) of pixels from every frame and stacks them:
      time runs down the picture for --row, to the right for --col. Anything that crosses that line
      leaves a track, and the shape of the track IS its easing. Steep then flat = ease-out.
      Straight = linear. Past the resting place and back = overshoot. A step = a stutter.

  python3 -I eyes.py trail <video> <out.png> --at S --for S [--count N]
      One picture with N moments on top of each other, blue (first) to red (last).
      Shows the path (arc or straight line) and the spacing (far apart = fast).

  python3 -I eyes.py phone <video> <out.png> [--count N]
      Frames at the size they have on a phone in the hand. If you can't read it here, nobody can.

  python3 -I eyes.py pair <videoA> <videoB> <out.jpg> [--count N]
      Two versions side by side at the same moments.

  python3 -I eyes.py compare <wanted> <made> <out.jpg> [--at S,S,S] [--made-at S,S,S]
      For rebuilding something exactly (your own screen, an earlier film, a logo): wanted, made, the two
      mixed, and what differs (black = the same), with a score for layout and one for colour.
      Pictures or films. Fix the largest bright shape in the last column first.

All times in seconds. --row, --col, --band and --crop are percentages of the frame.
"""
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from filmlib import Canvas, frames, median, outdir, probe, run  # noqa: E402


def options(argv):
    pos, opt, i = [], {}, 0
    while i < len(argv):
        if argv[i].startswith("--"):
            if i + 1 >= len(argv):
                sys.exit(f"{argv[i]} needs a value")
            opt[argv[i][2:]] = argv[i + 1]
            i += 2
        else:
            pos.append(argv[i])
            i += 1
    return pos, opt


def number(opt, key, default=None):
    if key not in opt:
        if default is None:
            sys.exit(f"--{key} is needed")
        return default
    try:
        return float(opt[key])
    except ValueError:
        sys.exit(f"--{key} must be a number, not {opt[key]!r}")


def picture(cmd, out):
    r = run(cmd)
    if r.returncode or not os.path.exists(out):
        sys.exit("ffmpeg could not make the picture:\n" + r.stderr.decode(errors="replace")[-600:])


def tile(path, out, start, step_frames, count, cols, width, p, crop="", every=None):
    """Lay frames out in rows, with the time on each."""
    fps = p["fps"]
    if every:                                              # evenly spaced over the film
        pick = [min(len(p["times"]) - 1, round(i * every * fps)) for i in range(count)]
    else:
        first = min(range(len(p["times"])), key=lambda i: abs(p["times"][i] - start))
        pick = [first + i * step_frames for i in range(count)]
        pick = [i for i in pick if i < len(p["times"])]
    pick = sorted(set(pick))
    cols = min(cols, len(pick))
    rows = math.ceil(len(pick) / cols)
    w0, h0 = p["width"], p["height"]
    if crop:
        x, y, w, h = [float(v) / 100 for v in crop.split(",")]
        w0, h0 = w0 * w, h0 * h
        crop = f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},"
    tw = int(width) // 2 * 2
    th = max(2, round(tw * h0 / w0 / 2) * 2)
    want = "+".join(f"eq(n,{i})" for i in pick)
    gap = 4
    sheet = Canvas(cols * (tw + gap) - gap, rows * (th + gap) - gap, (0, 0, 0, 0), 4)
    for k, i in enumerate(pick):
        t = p["times"][i]
        text = f"{int(t // 60)}:{t % 60:05.2f}" if every or step_frames > 1 or p["duration"] > 60 else f"{t:.3f}"
        sheet.label((k % cols) * (tw + gap), (k // cols) * (th + gap), text, 2 if tw >= 200 else 1)
    with tempfile.TemporaryDirectory() as tmp:
        labels = os.path.join(tmp, "labels.png")
        sheet.save(labels)
        picture(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", path, "-i", labels, "-filter_complex",
                 f"[0:v]select='{want}',{crop}scale={tw}:{th}:flags=area,tile={cols}x{rows}:padding={gap}:color=0x303036[a];"
                 f"[a][1:v]overlay=0:0", "-frames:v", "1", "-fps_mode", "passthrough", "-update", "1", "-q:v", "3", out], out)
    print(f"{out}: {len(pick)} frames, {p['times'][pick[0]]:.2f} to {p['times'][pick[-1]]:.2f} s, "
          f"{cols} across, read left to right")


def do_sheet(a, o):
    p = probe(a[0])
    count = int(number(o, "count", 0)) or (max(1, int(p["duration"] / number(o, "every"))) if "every" in o else 24)
    count = min(count, 80)
    tall = p["height"] > p["width"]
    tile(a[0], outdir(a[1]), 0, 1, count, int(number(o, "cols", 8 if tall else 6)), 200 if tall else 320, p,
         every=p["duration"] / count)


def do_strip(a, o):
    p = probe(a[0])
    step = max(1, int(number(o, "step", 1)))
    count = max(1, round(number(o, "for", 0.6) * p["fps"] / step))
    if count > 72:
        sys.exit(f"That is {count} frames. Shorten --for, or skip frames with --step.")
    tall = p["height"] > p["width"]
    tile(a[0], outdir(a[1]), number(o, "at"), step, count, int(number(o, "cols", 8 if tall else 6)),
         200 if tall else 320, p, o.get("crop", ""))


def do_curves(a, o):
    p = probe(a[0])
    at, length = number(o, "at"), number(o, "for")
    if ("row" in o) == ("col" in o):
        sys.exit("Say where to cut: --row PCT (sideways motion) or --col PCT (up and down motion).")
    row = "row" in o
    where, band = number(o, "row" if row else "col") / 100, number(o, "band", 1) / 100
    n = max(2, round(length * p["fps"]))
    if n > 1500:
        sys.exit("Too long for one picture: keep --for under about 25 s at 60 frames a second.")
    thick = max(1, min(8, 1000 // n))                       # pixels per frame along the time axis
    side = 1200
    if row:
        vf = f"crop=iw:max(2\\,ih*{band}):0:(ih-oh)*{where},scale={side}:1:flags=area,tile=1x{n}," \
             f"scale={side}:{n * thick}:flags=neighbor"
    else:
        vf = f"crop=max(2\\,iw*{band}):ih:(iw-ow)*{where}:0,scale=1:{side}:flags=area,tile={n}x1," \
             f"scale={n * thick}:{side}:flags=neighbor"
    out = outdir(a[1])
    picture(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{at:.4f}", "-i", a[0], "-an", "-vf", vf,
             "-frames:v", "1", "-update", "1", out], out)
    marks = Canvas(side if row else n * thick, n * thick if row else side, (0, 0, 0, 0), 4)
    every = next(s for s in (0.05, 0.1, 0.2, 0.5, 1, 2, 5) if length / s <= 14)
    k = 0
    while k * every < length - 1e-9:
        pos = int(k * every * p["fps"] * thick)
        if row:
            marks.rect(0, pos, 14, pos + 2, (255, 214, 74))
            marks.label(18, max(0, min(marks.h - 15, pos - 7)), f"{at + k * every:.2f}")
        else:
            marks.rect(pos, 0, pos + 2, 14, (255, 214, 74))
            marks.label(max(0, min(marks.w - 50, pos - 14)), 18, f"{at + k * every:.2f}")
        k += 1
    with tempfile.TemporaryDirectory() as tmp:
        lab, done = os.path.join(tmp, "l.png"), os.path.join(tmp, "d" + os.path.splitext(out)[1])
        marks.save(lab)
        picture(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", out, "-i", lab, "-filter_complex",
                 "[0:v][1:v]overlay=0:0", "-frames:v", "1", "-update", "1", done], done)
        os.replace(done, out) if os.stat(tmp).st_dev == os.stat(os.path.dirname(os.path.abspath(out))).st_dev \
            else open(out, "wb").write(open(done, "rb").read())
    print(f"{out}: {n} frames; time runs {'down' if row else 'to the right'}, "
          f"{thick} px per frame; {'left to right' if row else 'top to bottom'} is the frame itself")


def do_trail(a, o):
    p = probe(a[0])
    at, length, count = number(o, "at"), number(o, "for"), int(number(o, "count", 9))
    w = 640 if p["width"] >= p["height"] else 360
    h = round(w * p["height"] / p["width"] / 2) * 2
    fs = list(frames(a[0], w, h, "rgb24", start=at, length=length))
    if len(fs) < 3:
        sys.exit("Fewer than three frames in that stretch.")
    count = max(3, min(count, len(fs)))
    pick = [fs[round(i * (len(fs) - 1) / (count - 1))] for i in range(count)]
    gray = [bytes((r * 2 + g * 5 + b) >> 3 for r, g, b in zip(f[0::3], f[1::3], f[2::3])) for f in pick]
    still = bytes(map(lambda *v: sorted(v)[len(v) // 2], *gray))       # what stays put
    out = [(v * 3 + 255 * 2) // 5 for v in still] if median(still) > 110 else [v // 3 for v in still]
    c = Canvas(w, h, (0, 0, 0))
    px = [[v, v, v] for v in out]
    for i, g in enumerate(gray):
        k = i / (count - 1)
        tint = (int(255 * min(1, k * 1.6)), int(200 * (1 - abs(2 * k - 1)) + 30), int(255 * min(1, (1 - k) * 1.6)))
        for j, (x, s) in enumerate(zip(g, still)):
            d = abs(x - s)
            if d > 22:
                m = min(1.0, d / 90)
                q = px[j]
                q[0], q[1], q[2] = (int(q[0] * (1 - m) + tint[0] * m), int(q[1] * (1 - m) + tint[1] * m),
                                    int(q[2] * (1 - m) + tint[2] * m))
    c.px = bytearray(v for q in px for v in q)
    c.label(4, 4, f"{at:.2f} blue to {at + length:.2f} red  {count} moments")
    c.save(outdir(a[1]))
    print(f"{a[1]}: {count} moments from {at:.2f} to {at + length:.2f} s, evenly spaced in time")


def do_phone(a, o):
    p = probe(a[0])
    count = int(number(o, "count", 8))
    tall = p["height"] >= p["width"]
    # A phone is about 390 points wide. A landscape film in a portrait feed is only that wide too.
    tile(a[0], outdir(a[1]), 0, 1, count, 4, 390, p, every=p["duration"] / count)
    print("Each frame is 390 px wide: its size in a phone feed" + ("." if tall else
          ". Landscape films lose the most here; if small text fails, make it bigger or cut it."))


def do_pair(a, o):
    pa, pb = probe(a[0]), probe(a[1])
    count = int(number(o, "count", 12))
    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for k, (v, p) in enumerate(((a[0], pa), (a[1], pb))):
            f = os.path.join(tmp, f"{k}.png")
            tile(v, f, 0, 1, count, 2, 320, p, every=min(pa["duration"], pb["duration"]) / count)
            parts.append(f)
        out = outdir(a[2])
        picture(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", parts[0], "-i", parts[1], "-filter_complex",
                 "[0:v]pad=iw+24:ih:0:0:color=0xff5a1f[l];[l][1:v]hstack", "-frames:v", "1", "-update", "1", "-q:v", "3", out], out)
    print(f"{out}: left two columns {os.path.basename(a[0])}, right two columns {os.path.basename(a[1])}")


def do_compare(a, o):
    pa, pb = probe(a[0]), probe(a[1])
    at = [float(x) for x in o.get("at", f"{pa['duration'] / 2:.3f}" if pa["duration"] > 0.2 else "0").split(",")]
    other = [float(x) for x in o.get("made-at", ",".join(map(str, at))).split(",")]
    if len(other) != len(at):
        sys.exit("--at and --made-at need the same number of moments")
    w = 480
    h = round(w * pa["height"] / pa["width"] / 2) * 2
    c = Canvas(4 * w + 24, len(at) * (h + 8) - 8, (0, 0, 0))
    if abs(pa["width"] / pa["height"] - pb["width"] / pb["height"]) > 0.02:
        print(f"The shapes differ: {pa['width']}x{pa['height']} and {pb['width']}x{pb['height']}. The second one is stretched to fit.")
    for k, (ta, tb) in enumerate(zip(at, other)):
        got = []
        for name, t, p in ((a[0], ta, pa), (a[1], tb, pb)):
            f = next(frames(name, w, h, "rgb24", start=min(t, max(0, p["duration"] - 1.5 / p["fps"])) if t else None), None)
            if f is None:
                sys.exit(f"There is no picture at {t} s in {name}")
            got.append(f)
        one, two = got
        mix = bytes((x + y) >> 1 for x, y in zip(one, two))
        off = bytes(min(255, 2 * abs(x - y)) for x, y in zip(one, two))
        for i, px in enumerate((one, two, mix, off)):
            for y in range(h):
                j = ((k * (h + 8) + y) * c.w + i * (w + 8)) * 3
                c.px[j:j + 3 * w] = px[3 * y * w:3 * (y + 1) * w]
        # layout: light and dark in 48 x 27 boxes. colour: the average difference of each box
        nx, ny = 48, max(8, round(48 * h / w))
        def boxes(px):
            out = []
            for by in range(ny):
                for bx in range(nx):
                    x0, y0 = bx * w // nx, by * h // ny
                    s = [px[3 * ((y0 + dy) * w + x0 + dx) + ch] for dy in (1, 4) for dx in (1, 4, 7) for ch in range(3)]
                    out.append([sum(s[ch::3]) / 6 for ch in range(3)])
            return out
        A, B = boxes(one), boxes(two)
        la, lb = [sum(v) / 3 for v in A], [sum(v) / 3 for v in B]
        ma, mb = sum(la) / len(la), sum(lb) / len(lb)
        cov = sum((x - ma) * (y - mb) for x, y in zip(la, lb))
        va, vb = sum((x - ma) ** 2 for x in la), sum((y - mb) ** 2 for y in lb)
        layout = 100 * max(0, (cov + 50) / (math.sqrt(va * vb) + 50))
        colour = 100 - min(100, sum(abs(x - y) for p, q in zip(A, B) for x, y in zip(p, q)) / (3 * len(A)) * 100 / 128)
        c.label(6, k * (h + 8) + 6, f"{ta:.2f}  layout {layout:.0f}  colour {colour:.0f}", 3)
        print(f"{ta:7.2f} s   layout {layout:3.0f} of 100   colour {colour:3.0f} of 100")
    tmp = a[2] + ".tmp.png"
    c.save(outdir(tmp))
    picture(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", tmp, "-q:v", "3", "-update", "1", a[2]], a[2])
    os.remove(tmp)
    print(f"{a[2]}: wanted, made, mixed, difference. A high score is not a good film: look at it.")


COMMANDS = {"sheet": (do_sheet, 2), "strip": (do_strip, 2), "curves": (do_curves, 2), "trail": (do_trail, 2),
            "phone": (do_phone, 2), "pair": (do_pair, 3), "compare": (do_compare, 3)}


def main():
    pos, opt = ([], {}) if {"-h", "--help"} & set(sys.argv) else options(sys.argv[1:])
    if not pos or pos[0] not in COMMANDS:
        print(__doc__)
        sys.exit(0 if not pos else f"Unknown command {pos[0]!r}. Use one of: {', '.join(COMMANDS)}.")
    fn, n = COMMANDS[pos[0]]
    if len(pos) - 1 < n:
        sys.exit(f"'{pos[0]}' needs {n} files. See: eyes.py --help")
    fn(pos[1:], opt)


if __name__ == "__main__":
    main()
