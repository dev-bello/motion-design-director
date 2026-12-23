"""track.py <video> <start_s> <end_s> <x> <y> <w> <h> [--ref end|start] [--axis x|y|auto]

Measures a real easing curve from a reference. Tracks one element (a template cut from
the reference frame) across every native frame with OpenCV template matching, then:
  - prints the per-frame position and match confidence
  - normalises travel to 0..1 progress over the move
  - fits a CSS/Remotion cubic-bezier (x1,y1,x2,y2) by grid search, and compares
    named curves (linear, ease-in-out, ease-out cubic, expo-out, ease-in)
Box (x,y,w,h) is in source pixels on the REFERENCE frame (default: the last frame,
because elements usually settle there). Run with .venv/bin/python.
Limits: translation only (no scale/rotation); frames with confidence < 0.6 are dropped.
"""
import sys, math
if len(sys.argv) < 8 or "--help" in sys.argv:
    sys.exit(__doc__.strip())
try:
    import cv2, numpy as np
except ImportError:
    sys.exit("track.py needs OpenCV and numpy. In a folder of your own:\n  python3 -m venv .venv && .venv/bin/pip install opencv-python-headless numpy\nthen start it with .venv/bin/python. Without them, 'eyes.py curves' draws the easing as a picture and needs nothing.")

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opts = dict(a[2:].split("=") for a in sys.argv[1:] if a.startswith("--") and "=" in a)
video, t0, t1 = args[0], float(args[1]), float(args[2])
x, y, w, h = map(int, args[3:7])
ref = opts.get("ref", "end"); axis = opts.get("axis", "auto")

cap = cv2.VideoCapture(video)
fps = cap.get(cv2.CAP_PROP_FPS)
cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000)
frames = []
while True:
    ok, f = cap.read()
    t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
    if not ok or t > t1 + 1e-6: break
    frames.append((t, cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)))
if len(frames) < 4: sys.exit("too few frames")

tmpl_src = frames[-1][1] if ref == "end" else frames[0][1]
tmpl = tmpl_src[y:y + h, x:x + w]
pos = []
for t, g in frames:
    r = cv2.matchTemplate(g, tmpl, cv2.TM_CCOEFF_NORMED)
    _, conf, _, loc = cv2.minMaxLoc(r)
    pos.append((t, loc[0], loc[1], conf))

good = [p for p in pos if p[3] >= 0.6]
print(f"fps={fps:.2f} frames={len(pos)} usable={len(good)}")
for t, px, py, c in pos:
    print(f"  t={t:7.3f}  x={px:5d}  y={py:5d}  conf={c:.2f}{'' if c >= .6 else '  (dropped)'}")
if len(good) < 4: sys.exit("not enough confident matches; pick a more distinctive box")

xs = np.array([p[1] for p in good], float); ys = np.array([p[2] for p in good], float)
if axis == "auto": axis = "x" if np.ptp(xs) >= np.ptp(ys) else "y"
v = xs if axis == "x" else ys
ts = np.array([p[0] for p in good])
# the move = from the last frame still at the start value to the first frame at the end value
d = abs(v[-1] - v[0])
if d < 3: sys.exit(f"element barely moves on {axis} ({d:.1f}px)")
prog = (v - v[0]) / (v[-1] - v[0])
moving = np.where((prog > 0.02) & (prog < 0.98))[0]
i0, i1 = max(moving[0] - 1, 0), min(moving[-1] + 1, len(prog) - 1)
T = (ts[i0:i1 + 1] - ts[i0]) / (ts[i1] - ts[i0]); P = np.clip(prog[i0:i1 + 1], 0, 1)
dur = ts[i1] - ts[i0]
print(f"\naxis={axis} travel={d:.0f}px duration={dur*1000:.0f}ms ({round(dur*fps)} frames)")

def bez(x1, y1, x2, y2, tt):
    # solve x(s)=tt by bisection, return y(s)
    out = []
    for target in tt:
        lo, hi = 0.0, 1.0
        for _ in range(30):
            s = (lo + hi) / 2
            xv = 3 * x1 * s * (1 - s) ** 2 + 3 * x2 * s * s * (1 - s) + s ** 3
            lo, hi = (s, hi) if xv < target else (lo, s)
        s = (lo + hi) / 2
        out.append(3 * y1 * s * (1 - s) ** 2 + 3 * y2 * s * s * (1 - s) + s ** 3)
    return np.array(out)

named = {"linear": (0, 0, 1, 1), "ease-in-out (0.65,0,0.35,1)": (.65, 0, .35, 1),
         "ease-out cubic (0.33,1,0.68,1)": (.33, 1, .68, 1), "expo-out (0.16,1,0.3,1)": (.16, 1, .3, 1),
         "ease-in (0.5,0,0.75,0)": (.5, 0, .75, 0)}
print("\nnamed-curve error (RMS of progress):")
for k, c in named.items():
    print(f"  {k:32s} {math.sqrt(np.mean((bez(*c, T) - P) ** 2)):.3f}")
best, be = None, 9
grid = np.linspace(0, 1, 11)
for x1 in grid:
    for y1 in np.linspace(0, 1.4, 15):
        for x2 in grid:
            for y2 in np.linspace(-0.2, 1.2, 15):
                e = math.sqrt(np.mean((bez(x1, y1, x2, y2, T) - P) ** 2))
                if e < be: best, be = (x1, y1, x2, y2), e
print(f"\nbest-fit cubic-bezier({best[0]:.2f}, {best[1]:.2f}, {best[2]:.2f}, {best[3]:.2f})  RMS={be:.3f}")
peak = T[np.argmax(np.gradient(P, T))]
print(f"peak speed at {peak:.2f} of the move ({'front' if peak < .3 else 'back' if peak > .7 else 'centre'}-loaded)")
over = P.max() - 1
if over > 0.02: print(f"overshoot: {over*100:.0f}% past the final position")
