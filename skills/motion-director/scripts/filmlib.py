"""filmlib.py: shared helpers for the Motion Director tools (eyes, pulse, doctor).

Only Python's standard library plus ffmpeg and ffprobe. Nothing is uploaded anywhere.
Not a command: run eyes.py, pulse.py or doctor.py.
"""
import array
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import zlib


# ---------- running ffmpeg ----------

def need(*tools):
    """Stop with a useful message when a program is missing."""
    gone = [t for t in tools if not shutil.which(t)]
    if gone:
        sys.exit("Missing: " + ", ".join(gone) + ".\n"
                 "Both come with ffmpeg. Mac: brew install ffmpeg. "
                 "Windows: winget install ffmpeg. Linux: use your package manager.")


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL, **kw)


def probe(path):
    """Size, length, frame rate, frame times and sound of a video."""
    need("ffmpeg", "ffprobe")
    if not os.path.isfile(path):
        sys.exit(f"No such file: {path}")
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,avg_frame_rate,"
             "r_frame_rate,pix_fmt,color_space,color_primaries,color_transfer,color_range,"
             "sample_rate,channels,duration:stream_side_data=rotation", "-of", "json", path], text=True)
    try:
        d = json.loads(r.stdout)
        v = next(s for s in d["streams"] if s["codec_type"] == "video")
    except (ValueError, KeyError, StopIteration):
        sys.exit(f"ffprobe can't read a picture in {path}\n{r.stderr.strip()[-400:]}")
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)

    def rate(x):
        n, _, k = (x or "0/1").partition("/")
        return float(n) / float(k or 1) if float(k or 1) else 0.0

    fps = rate(v.get("avg_frame_rate")) or rate(v.get("r_frame_rate")) or 30.0
    turned = any(abs(int(float(s.get("rotation", 0)))) % 180 == 90 for s in v.get("side_data_list", []))
    w, h = (v["height"], v["width"]) if turned else (v["width"], v["height"])
    pts = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time",
               "-of", "csv=p=0", path], text=True).stdout.replace(",", "").split()
    times = sorted(float(t) for t in pts if t not in ("N/A", ""))
    if times:
        t0 = times[0]
        times = [t - t0 for t in times]
    dur = float(d["format"].get("duration") or (times[-1] + 1 / fps if times else 0))
    return {"path": path, "width": w, "height": h, "fps": fps, "nominal_fps": rate(v.get("r_frame_rate")),
            "duration": dur, "times": times, "video": v, "audio": a, "format": d["format"]}


def frames(path, w, h, pix="gray", vf="", start=None, length=None, fps=None):
    """Yield every decoded frame as bytes, scaled to w x h. pix: gray or rgb24."""
    chain = [vf] if vf else []
    if fps:
        chain.append(f"fps={fps}")
    chain.append(f"scale={w}:{h}:flags=area")
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if start is not None:
        cmd += ["-ss", f"{start:.4f}"]
    if length is not None:
        cmd += ["-t", f"{length:.4f}"]
    cmd += ["-i", path, "-an", "-sn", "-vf", ",".join(chain), "-fps_mode", "passthrough",
            "-pix_fmt", pix, "-f", "rawvideo", "-"]
    size = w * h * (3 if pix == "rgb24" else 1)
    p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                         bufsize=size * 8)
    try:
        while True:
            b = p.stdout.read(size)
            if len(b) < size:
                break
            yield b
    finally:
        p.stdout.close()
        p.wait()


def samples(path, rate=22050, af=""):
    """The whole soundtrack, mixed to one channel, as 16-bit samples."""
    chain = ",".join(x for x in [af, f"aresample={rate}"] if x)
    r = run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-vn", "-ac", "1", "-af", chain,
             "-f", "s16le", "-"])
    a = array.array("h")
    a.frombytes(r.stdout[:len(r.stdout) // 2 * 2])
    if sys.byteorder == "big":
        a.byteswap()
    return a


def envelope(a, rate, hz=100):
    """Loudness (dB, full scale = 0) in 1/hz second steps."""
    n = rate // hz
    out = []
    for i in range(0, len(a) - n + 1, n):
        s = a[i:i + n]
        p = sum(x * x for x in s) / n
        out.append(10 * math.log10(p / 1073741824) if p > 0 else -100.0)
    return out


# ---------- small maths ----------

def median(v):
    s = sorted(v)
    n = len(s)
    return 0.0 if not n else s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def quantile(v, q):
    s = sorted(v)
    return s[min(len(s) - 1, max(0, int(q * len(s))))] if s else 0.0


def smooth(v, k):
    """Centred moving average over k values."""
    if k < 2:
        return list(v)
    half, out, run_sum = k // 2, [], 0.0
    pre = [0.0]
    for x in v:
        run_sum += x
        pre.append(run_sum)
    for i in range(len(v)):
        a, b = max(0, i - half), min(len(v), i + half + 1)
        out.append((pre[b] - pre[a]) / (b - a))
    return out


def binom_tail(k, n, p):
    """Chance of k or more successes in n tries when each succeeds with probability p."""
    if n == 0:
        return 1.0
    p = min(max(p, 0.0), 1.0)
    return min(1.0, sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)))


def clock(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


# ---------- pictures ----------

# A 3 x 5 pixel typeface, so labels work even when ffmpeg was built without text support.
FONT = {
    "0": (7, 5, 5, 5, 7), "1": (2, 6, 2, 2, 7), "2": (7, 1, 7, 4, 7), "3": (7, 1, 7, 1, 7),
    "4": (5, 5, 7, 1, 1), "5": (7, 4, 7, 1, 7), "6": (7, 4, 7, 5, 7), "7": (7, 1, 1, 2, 2),
    "8": (7, 5, 7, 5, 7), "9": (7, 5, 7, 1, 7), ".": (0, 0, 0, 0, 2), ":": (0, 2, 0, 2, 0),
    "-": (0, 0, 7, 0, 0), " ": (0, 0, 0, 0, 0), "%": (5, 1, 2, 4, 5), "/": (1, 1, 2, 4, 4),
    "a": (2, 5, 7, 5, 5), "b": (6, 5, 6, 5, 6), "c": (3, 4, 4, 4, 3), "d": (6, 5, 5, 5, 6),
    "e": (7, 4, 6, 4, 7), "f": (7, 4, 6, 4, 4), "g": (3, 4, 5, 5, 3), "h": (5, 5, 7, 5, 5),
    "i": (7, 2, 2, 2, 7), "j": (1, 1, 1, 5, 2), "k": (5, 5, 6, 5, 5), "l": (4, 4, 4, 4, 7),
    "m": (5, 7, 7, 5, 5), "n": (6, 5, 5, 5, 5), "o": (2, 5, 5, 5, 2), "p": (6, 5, 6, 4, 4),
    "q": (2, 5, 5, 7, 3), "r": (6, 5, 6, 5, 5), "s": (3, 4, 2, 1, 6), "t": (7, 2, 2, 2, 2),
    "u": (5, 5, 5, 5, 7), "v": (5, 5, 5, 5, 2), "w": (5, 5, 7, 7, 5), "x": (5, 5, 2, 5, 5),
    "y": (5, 5, 2, 2, 2), "z": (7, 1, 2, 4, 7),
}


class Canvas:
    """A small picture you can draw on and save as PNG. mode: 3 = RGB, 4 = RGBA."""

    def __init__(self, w, h, fill=(18, 18, 20), mode=3):
        self.w, self.h, self.n = w, h, mode
        self.px = bytearray(bytes(fill[:mode] if len(fill) >= mode else tuple(fill) + (255,)) * (w * h))

    def rect(self, x0, y0, x1, y1, c):
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        if x1 <= x0:
            return
        row = bytes(tuple(c) if len(c) == self.n else tuple(c) + (255,)) * (x1 - x0)
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            i = (y * self.w + x0) * self.n
            self.px[i:i + len(row)] = row

    def text(self, x, y, s, c=(255, 255, 255), size=2):
        for ch in str(s).lower():
            for r, bits in enumerate(FONT.get(ch, FONT[" "])):
                for k in range(3):
                    if bits >> (2 - k) & 1:
                        self.rect(x + k * size, y + r * size, x + (k + 1) * size, y + (r + 1) * size, c)
            x += 4 * size
        return x

    def label(self, x, y, s, size=2):
        """White text on a black plate."""
        w = len(str(s)) * 4 * size
        self.rect(x, y, x + w + size, y + 7 * size, (0, 0, 0))
        self.text(x + size, y + size, s, (255, 255, 255), size)

    def save(self, path):
        kind = {3: 2, 4: 6}[self.n]
        stride = self.w * self.n
        raw = b"".join(b"\0" + bytes(self.px[y * stride:(y + 1) * stride]) for y in range(self.h))

        def chunk(tag, data):
            c = tag + data
            return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xffffffff)

        with open(path, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, kind, 0, 0, 0))
                    + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def outdir(path):
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    return path
