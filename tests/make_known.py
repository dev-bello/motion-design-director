#!/usr/bin/env python3
"""make_known.py <folder>: small films whose right answers are known, for testing the tools.

Everything is generated here (coloured shapes, clicks, noise). Each film gets a .json with its answers.
"""
import array
import json
import math
import os
import random
import subprocess
import sys

W, H, FPS, RATE = 320, 180, 30, 48000


def film(folder, name, frame, seconds, sound=None, fps=FPS, extra=None, **answers):
    n = int(seconds * fps)
    wav = os.path.join(folder, name + ".s16")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if sound is not None:
        a = array.array("h", (max(-32767, min(32767, int(x * 32767))) for x in sound(int(seconds * RATE))))
        with open(wav, "wb") as f:
            a.tofile(f)
        cmd += ["-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", wav, "-c:a", "aac", "-b:a", "192k"]
    tag = ("scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
           "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv")
    cmd += ["-vf", tag, "-c:v", "libx264", "-crf", "12", "-movflags", "+faststart", *(extra or []),
            os.path.join(folder, name + ".mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i, i / fps))
    p.stdin.close()
    p.wait()
    if os.path.exists(wav):
        os.remove(wav)
    with open(os.path.join(folder, name + ".json"), "w") as f:
        json.dump(answers, f)


def flat(c):
    return bytes(c) * (W * H)


def box(buf, x, y, w, h, c):
    b = bytearray(buf)
    x0, x1 = max(0, int(round(x))), min(W, int(round(x + w)))
    if x1 > x0:
        for yy in range(max(0, int(round(y))), min(H, int(round(y + h)))):
            i = (yy * W + x0) * 3
            b[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)
    return bytes(b)


def clicks(times, bed=0.02, level=0.6, seed=1):
    """A quiet noise bed with a sharp decaying click at each time."""
    def make(n):
        r = random.Random(seed)
        out = [bed * (r.random() * 2 - 1) for _ in range(n)]
        for t in times:
            i0 = int(t * RATE)
            for k in range(int(0.05 * RATE)):
                if i0 + k < n:
                    out[i0 + k] += level * math.exp(-k / (0.008 * RATE)) * math.sin(k * 0.35)
        return out
    return make


COLOURS = [(200, 60, 40), (30, 60, 200), (240, 240, 230), (20, 120, 60), (240, 190, 40), (90, 30, 140)]


def main(folder):
    os.makedirs(folder, exist_ok=True)
    r = random.Random(7)
    ease = lambda k: 1 - (1 - k) ** 3

    # 1. cuts exactly on the clicks
    cuts = [1.0, 2.0, 2.5, 4.0, 5.5, 6.0, 7.0, 8.5, 9.0, 10.0]
    film(folder, "cuts_on_hits", lambda i, t: flat(COLOURS[sum(t + 1e-6 >= c for c in cuts) % 6]), 12,
         clicks(cuts + [0.5, 3.2, 11.0]), cuts=cuts, hits=sorted(cuts + [0.5, 3.2, 11.0]), synced=True)

    # 2. the same cuts, busy random clicks: many cuts land near a click by luck
    busy, x = [], 0.2
    while x < 11.8:
        busy.append(round(x, 3))
        x += r.uniform(0.14, 0.34)
    film(folder, "cuts_by_luck", lambda i, t: flat(COLOURS[sum(t + 1e-6 >= c for c in cuts) % 6]), 12,
         clicks(busy), cuts=cuts, hits=busy, synced=False)

    # 3. no cuts: one box that eases across, twice, with holds
    def mover(i, t):
        k = ease(min(1, max(0, (t - 1) / 0.6))) if t < 3 else 1 - min(1, max(0, (t - 3.5) / 0.6)) ** 3
        return box(flat((245, 243, 238)), 20 + 220 * k, 60, 60, 60, (30, 60, 200))
    film(folder, "eased_moves", mover, 6, None, cuts=[], moves=[[1.0, 1.6, "early"], [3.5, 4.1, "late"]],
         holds=[[0, 1.0], [1.6, 3.5], [4.1, 6.0]])

    # 4. a single wrong frame
    film(folder, "one_bad_frame", lambda i, t: box(flat((20, 22, 26)) if i != 73 else flat((250, 250, 250)),
                                                   40 + 40 * t, 60, 50, 50, (240, 190, 40)), 5, None, flashes=[73 / 30], cuts=[])

    # 5. a strobe at 10 flashes a second for one second
    film(folder, "strobe", lambda i, t: flat((255, 255, 255) if 60 <= i < 90 and (i // 1) % 3 == 0 else (10, 10, 10)), 4, None, strobe=[2.0, 3.0])

    # 6. black at both ends and a long frozen stretch
    def dead(i, t):
        if t < 1.2 or t > 9:
            return flat((0, 0, 0))
        k = ease(min(1, max(0, (t - 1.5) / 0.6)))
        return box(flat((230, 230, 225)), 30 + 180 * k, 60, 60, 60, (200, 60, 40))
    film(folder, "dead_air", dead, 11, clicks([1.2, 2.0]), black_start=1.2, black_end=2.0, frozen=[2.1, 9.0])

    # 7. a move that stutters: every third frame repeats the one before it
    film(folder, "stutter", lambda i, t: box(flat((245, 243, 238)), 10 + 4 * (i - (i % 3 == 2)), 60, 60, 60, (30, 60, 200)), 2.2, None, stutter=True)

    # 8. everything right: moving picture, sound at a normal level, cuts on hits, an end hold
    good = [1.5, 3.0, 4.5]
    def fine(i, t):
        s = sum(t + 1e-6 >= c for c in good)
        k = ease(min(1, (t - ([0] + good)[s]) / 0.7))
        return box(flat([(245, 243, 238), (24, 26, 30), (245, 243, 238), (24, 26, 30)][s]), 20 + 150 * k + 2 * t, 60, 60, 60, (220, 90, 50))
    film(folder, "healthy", fine, 6, clicks([0.1] + good + [2.2, 3.7, 5.2], bed=0.25, level=0.35), cuts=good, healthy=True)

    # 10. thousands of tiny lights rushing by: busy, but no area flashes as a whole
    r2 = random.Random(3)
    dots = bytes(v for _ in range(W * 2 * H) for v in ((240, 210, 150) if r2.random() < 0.4 else (20, 40, 30)))
    film(folder, "tiny_lights", lambda i, t: b"".join(dots[(y * W * 2 + (i * 7) % W) * 3:(y * W * 2 + (i * 7) % W + W) * 3] for y in range(H)), 3, None, safe=True)

    # 11. a very small blinking light: allowed
    film(folder, "small_blink", lambda i, t: box(flat((16, 18, 22)), 150, 80, 14, 14, (255, 255, 255) if i // 2 % 2 else (16, 18, 22)), 3, None, safe=True)

    # 12. a blinking panel over a tenth of the frame: not allowed
    film(folder, "panel_blink", lambda i, t: box(flat((16, 18, 22)), 100, 50, 100, 60, (255, 255, 255) if i // 3 % 2 else (16, 18, 22)), 3, None, unsafe=True)

    # 9. a steady beat at 120 a minute
    beat = [round(0.25 + 0.5 * k, 3) for k in range(23)]
    film(folder, "beat_120", lambda i, t: flat((30, 30, 34)), 12, clicks(beat, bed=0.01), hits=beat, tempo=120)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__))
