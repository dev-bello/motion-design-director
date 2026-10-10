"""onsets.py <audio.csv> [rise_db] - audio hits: points where loudness jumps >= rise_db within ~100ms."""
import sys, csv
rise = float(sys.argv[2]) if len(sys.argv) > 2 else 6
pts = []
for r in csv.reader(open(sys.argv[1])):
    try: pts.append((float(r[0]), float(r[1]) if r[1] not in ("-inf", "") else -90.0))
    except (ValueError, IndexError): pass
last = -9
for i in range(3, len(pts)):
    t, v = pts[i]
    if v - min(p[1] for p in pts[i-3:i]) >= rise and t - last > 0.15 and v > -40:
        print(f"{t:6.2f}s  {v:6.1f} dB  (+{v - min(p[1] for p in pts[i-3:i]):.1f})"); last = t
