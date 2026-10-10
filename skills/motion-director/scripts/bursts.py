"""bursts.py <motion.csv> [fps] [threshold]

Splits a per-frame motion-energy curve (from analyze.sh) into bursts of movement
and describes each one's timing shape. No third-party packages.

Columns printed per burst:
  start, end (s) | dur (ms, frames) | peak at (s) | peak_pos = where the peak sits
  inside the burst (0 = at start, 1 = at end) | shape guess | sparkline

Shape guess from peak_pos (a proxy, NOT a measured curve):
  < 0.30  front-loaded  -> fast start, long settle (ease-out / expo-out family)
  0.30-0.70 centred     -> ease-in-out
  > 0.70  back-loaded   -> slow build, abrupt stop (ease-in, or a hit/impact)
Caveat: energy = how much of the picture changed, which mixes speed with
the size and contrast of what is moving. Treat as evidence, then confirm on frames.
"""
import sys, csv

path = sys.argv[1]
fps = float(sys.argv[2]) if len(sys.argv) > 2 else 30.0
thr = float(sys.argv[3]) if len(sys.argv) > 3 else 0.35

rows = []
with open(path) as f:
    for r in csv.reader(f):
        try:
            rows.append((float(r[0]), float(r[1])))
        except (ValueError, IndexError):
            pass
if not rows:
    sys.exit("no data")

# Light 3-frame smoothing to suppress compression flicker
vals = [v for _, v in rows]
sm = [sum(vals[max(0, i - 1):i + 2]) / len(vals[max(0, i - 1):i + 2]) for i in range(len(vals))]
times = [t for t, _ in rows]

bars = " .:-=+*#%@"
def spark(seg):
    m = max(seg) or 1
    return "".join(bars[min(9, int(v / m * 9))] for v in seg)

bursts, i, gap_allow = [], 0, 2  # bridge dips of <=2 frames
while i < len(sm):
    if sm[i] > thr:
        j, gap = i, 0
        while j + 1 < len(sm) and (sm[j + 1] > thr or gap < gap_allow):
            gap = 0 if sm[j + 1] > thr else gap + 1
            j += 1
        j -= gap
        bursts.append((i, j))
        i = j + 1
    else:
        i += 1

print(f"frames={len(sm)} fps={fps} threshold={thr} bursts={len(bursts)}")
print(f"{'start':>6} {'end':>6} {'ms':>5} {'fr':>3} {'peak':>6} {'pos':>4} {'energy':>6}  shape          curve")
for a, b in bursts:
    seg = sm[a:b + 1]
    k = max(range(len(seg)), key=lambda x: seg[x])
    n = len(seg)
    pos = k / (n - 1) if n > 1 else 0.5
    shape = "front-loaded" if pos < 0.3 else ("back-loaded" if pos > 0.7 else "centred")
    print(f"{times[a]:6.2f} {times[b]:6.2f} {n / fps * 1000:5.0f} {n:3d} {times[a + k]:6.2f} {pos:4.2f} {max(seg):6.2f}  {shape:13}  {spark(seg)[:80]}")
