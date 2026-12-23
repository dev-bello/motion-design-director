#!/usr/bin/env python3
"""cutout.py: takes the subject out of a picture, on this computer.

  cutout.py photo.jpg                       photo-cut.png: only the subject, trimmed, clean edges
  cutout.py photo.jpg --outline 16          with a paper edge around it, like something cut out with scissors
  cutout.py photo.jpg --one                 only the largest subject, when there are several
  cutout.py photo.jpg --check               also photo-check.png: on a loud colour, to judge the edges

  --out FILE    --colour f4f1ea (of the paper)    --size 2400 (longest side)    --soft 0    --keep (do not trim)
  --how mac | rembg | plain                 otherwise it takes the best one that works here

mac: the engine behind "Copy Subject" (macOS 14 or newer), nothing to install. rembg: used when that program is installed.
plain: for pictures with an even background, works everywhere. Nothing is uploaded. Run with python3 -I.
"""
import json
import math
import os
import platform
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filmlib as fl  # noqa: E402

MAC = r"""
ObjC.import("Foundation"); ObjC.import("Vision"); ObjC.import("CoreImage"); ObjC.import("AppKit");
function run(argv) {
  const err = Ref(), url = (p) => $.NSURL.fileURLWithPath(p), none = $.NSDictionary.dictionary;
  const ask = $.VNGenerateForegroundInstanceMaskRequest.alloc.init;
  const work = $.VNImageRequestHandler.alloc.initWithURLOptions(url(argv[0]), none);
  if (!work.performRequestsError($.NSArray.arrayWithObject(ask), err)) return "failed: " + ObjC.unwrap(err[0].localizedDescription);
  if (!ask.results || !ask.results.count) return "0";
  const seen = ask.results.objectAtIndex(0), n = Number(seen.allInstances.count), ctx = $.CIContext.context;
  for (let i = 1; i <= Math.min(n, 12); i++) {
    const m = seen.generateScaledMaskForImageForInstancesFromRequestHandlerError($.NSIndexSet.indexSetWithIndex(i), work, err);
    if (!ctx.writePNGRepresentationOfImageToURLFormatColorSpaceOptionsError($.CIImage.imageWithCVPixelBuffer(m), url(argv[1] + i + ".png"), $.kCIFormatL8, $.CGColorSpaceCreateDeviceGray(), none, err)) return "failed: could not save";
  }
  return String(Math.min(n, 12));
}
"""


def ff(*args):
    r = fl.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args])
    if r.returncode:
        sys.exit("ffmpeg: " + r.stderr.decode(errors="replace")[-400:])
    return r.stdout


def size(path):
    r = fl.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", path], text=True)
    try:
        s = json.loads(r.stdout)["streams"][0]
        if s["width"] and s["height"]:
            return s["width"], s["height"]
    except (ValueError, KeyError, IndexError):
        pass
    sys.exit(f"This is not a picture I can read: {path}")


def grey(path, w, h):
    return ff("-i", path, "-vf", f"scale={w}:{h}:flags=area,format=gray", "-frames:v", "1", "-f", "rawvideo", "-")


def by_mac(work, tmp, one):
    if platform.system() != "Darwin" or not shutil.which("osascript"):
        return None, "this is not a Mac"
    script = os.path.join(tmp, "lift.js")
    with open(script, "w") as f:
        f.write(MAC)
    try:
        r = fl.run(["osascript", "-l", "JavaScript", script, work, os.path.join(tmp, "mask")], text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return None, "the Mac's engine did not answer"
    said = r.stdout.strip()
    if not said.isdigit():
        return None, "the Mac's engine is not available (it needs macOS 14 or newer)" + (": " + (said or r.stderr.strip())[-120:] if platform.mac_ver()[0].split(".")[0] >= "14" else "")
    if said == "0":
        return None, "the Mac's engine sees no clear subject in it"
    masks = [os.path.join(tmp, f"mask{i + 1}.png") for i in range(int(said))]
    if one and len(masks) > 1:
        masks = [max(masks, key=lambda p: sum(grey(p, 160, 160)))]
    out = os.path.join(tmp, "mask.png")
    if len(masks) == 1:
        os.replace(masks[0], out)
    else:                                                # several subjects: one mask for all
        ff(*[x for p in masks for x in ("-i", p)], "-filter_complex", "".join(f"[{i}:v]format=gray[m{i}];" for i in range(len(masks))) + "[m0]" + "".join(f"[m{i}]blend=all_mode=lighten" + (f"[x{i}];[x{i}]" if i < len(masks) - 1 else "") for i in range(1, len(masks))), "-frames:v", "1", out)
    return out, f"{said} subject" + ("s" if said != "1" else "") + " found"


def by_rembg(work, tmp, one):
    if not shutil.which("rembg"):
        return None, "rembg is not installed"
    out = os.path.join(tmp, "rembg.png")
    r = fl.run(["rembg", "i", work, out])
    if r.returncode or not os.path.isfile(out):
        return None, "rembg failed"
    ff("-i", out, "-vf", "alphaextract", "-frames:v", "1", os.path.join(tmp, "mask.png"))
    return os.path.join(tmp, "mask.png"), "found by rembg"


def surface(points):
    """The smooth surface (six numbers) that lies closest to a set of points (x, y, value), without the odd ones out."""
    for _ in range(3):
        a = [[0.0] * 7 for _ in range(6)]
        for x, y, v in points:
            t = (1, x, y, x * y, x * x, y * y)
            for i in range(6):
                for j in range(6):
                    a[i][j] += t[i] * t[j]
                a[i][6] += t[i] * v
        for i in range(6):
            a[i][i] += 1e-6
            k = max(range(i, 6), key=lambda r: abs(a[r][i]))
            a[i], a[k] = a[k], a[i]
            for r in range(6):
                if r != i:
                    m = a[r][i] / a[i][i]
                    a[r] = [p - m * q for p, q in zip(a[r], a[i])]
        f = [a[i][6] / a[i][i] for i in range(6)]
        off = [abs(v - (f[0] + f[1] * x + f[2] * y + f[3] * x * y + f[4] * x * x + f[5] * y * y)) for x, y, v in points]
        most = max(6.0, 2.5 * fl.median(off))
        kept = [p for p, d in zip(points, off) if d <= most]
        if len(kept) == len(points) or len(kept) < 40:
            break
        points = kept
    return f


def by_plain(work, tmp, one):
    """An even background is removed from the outside in, so that the same colour inside the subject stays."""
    W, H = size(work)
    k = min(1, 900 / max(W, H))
    w, h = max(8, round(W * k)), max(8, round(H * k))
    px = ff("-i", work, "-vf", f"scale={w}:{h}:flags=area,format=rgb24", "-frames:v", "1", "-f", "rawvideo", "-")
    edge = [y * w + x for y in range(h) for x in (0, 1, w - 2, w - 1)] + [y * w + x for x in range(w) for y in (0, 1, h - 2, h - 1)]
    fits = [surface([(i % w / w, i // w / h, px[3 * i + c]) for i in edge[::3]]) for c in range(3)]      # studio light falls off: follow it

    def away(i):
        x, y = i % w / w, i // w / h
        return math.sqrt(sum((px[3 * i + c] - (f[0] + f[1] * x + f[2] * y + f[3] * x * y + f[4] * x * x + f[5] * y * y)) ** 2 for c, f in enumerate(fits)))
    near = sorted(away(i) for i in edge)
    noise = near[int(len(near) * 0.8)]
    if noise > 14:                                       # shadows and scenery: a bad cutout is worse than none
        return None, "the background is not even"
    lo, hi = max(14.0, noise * 1.6), max(40.0, noise * 1.6 + 26)
    out, todo = bytearray(b"\xff" * (w * h)), [i for i in edge if away(i) < hi]
    seen = bytearray(w * h)
    for i in todo:
        seen[i] = 1
    while todo:
        i = todo.pop()
        d = away(i)
        out[i] = 0 if d <= lo else min(255, int(255 * (d - lo) / (hi - lo)))
        if d > lo:
            continue
        x = i % w
        for j in (i - 1 if x else -1, i + 1 if x < w - 1 else -1, i - w, i + w):
            if 0 <= j < w * h and not seen[j] and away(j) < hi:
                seen[j] = 1
                todo.append(j)
    if not 0.01 < sum(v > 127 for v in out) / (w * h) < 0.97:
        return None, "I cannot tell subject and background apart"
    raw, mask = os.path.join(tmp, "m.raw"), os.path.join(tmp, "mask.png")
    with open(raw, "wb") as f:
        f.write(out)
    ff("-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-i", raw, "-vf", f"gblur=sigma=0.6,scale={W}:{H}:flags=bicubic", "-frames:v", "1", mask)
    return mask, "even background removed"


def main():
    pos, o, rest = [], {}, sys.argv[1:]
    while rest:
        a = rest.pop(0)
        if a in ("--one", "--check", "--keep", "--help"):
            o[a[2:]] = True
        elif a.startswith("--"):
            o[a[2:]] = rest.pop(0) if rest else sys.exit(f"{a} needs a value")
        else:
            pos.append(a)
    if len(pos) != 1 or "help" in o:
        print(__doc__.strip())
        return
    path = pos[0]
    fl.need("ffmpeg", "ffprobe")
    if not os.path.isfile(path):
        sys.exit(f"No such file: {path}")
    out = fl.outdir(o.get("out") or path.rsplit(".", 1)[0] + "-cut.png")
    if os.path.abspath(out) == os.path.abspath(path):
        sys.exit("The result would overwrite the picture. Choose another --out.")
    edge, colour = float(o.get("outline", 0)), o.get("colour", o.get("color", "f4f1ea")).lstrip("#")
    if len(colour) != 6 or any(c not in "0123456789abcdefABCDEF" for c in colour):
        sys.exit("--colour is six letters and digits, like f4f1ea")
    with tempfile.TemporaryDirectory() as tmp:
        work, most = os.path.join(tmp, "work.png"), int(o.get("size", 2400))
        size(path)
        ff("-i", path, "-vf", f"scale='min(iw,{most})':'min(ih,{most})':force_original_aspect_ratio=decrease:flags=lanczos,format=rgb24", "-frames:v", "1", "-map_metadata", "-1", work)
        W, H = size(work)
        ways = {"mac": by_mac, "rembg": by_rembg, "plain": by_plain}
        if o.get("how") and o["how"] not in ways:
            sys.exit("--how is mac, rembg or plain")
        said = []
        for name in [o["how"]] if o.get("how") else list(ways):
            mask, note = ways[name](work, tmp, "one" in o)
            if mask:
                break
            said.append(note)
        else:
            sys.exit("Not cut out: " + "; ".join(said) + ".\nTry a picture with an even background (scout.py pictures ... --plain), or install rembg: pip install \"rembg[cpu,cli]\"")
        tiny = grey(mask, 240, 240)
        xs = [i % 240 for i, v in enumerate(tiny) if v > 40]
        ys = [i // 240 for i, v in enumerate(tiny) if v > 40]
        share = sum(tiny) / 255 / 57600
        sides = [n for n, hit in (("left", min(xs) == 0), ("right", max(xs) == 239), ("top", min(ys) == 0), ("bottom", max(ys) == 239)) if hit]
        # colours of the old background are still mixed into the edge: replace them with colours from inside
        soft = float(o.get("soft", 0))
        far = max(3.0, max(W, H) / 400)
        graph = (f"[1:v]format=gray,{f'gblur=sigma={soft},' if soft else ''}split=3[a0][a1][a2];[a0]lutyuv=y='if(gt(val,235),255,0)',erosion,split[in0][in1];[0:v]format=gbrp,split[p0][p1];"
                 f"[in0]format=gbrp[inrgb];[p0][inrgb]blend=all_expr='A*B/255',gblur=sigma={far}[near];[in1]format=gbrp,gblur=sigma={far}[weight];[near][weight]blend=all_expr='if(lt(B,2),A,min(255,A*255/B))'[fill];"
                 f"[a1]format=gbrp,lutrgb=r='clip((val-238)*20,0,255)':g='clip((val-238)*20,0,255)':b='clip((val-238)*20,0,255)'[trust];[fill][p1][trust]maskedmerge[rgb];[a2]lutyuv=y='clip((val-22)*1.11,0,255)'[al];[rgb]format=rgb24[rgb8];[rgb8][al]alphamerge,format=rgba[cut]")
        pad = int(edge * 2 + 8) if edge else 0
        if edge:
            graph += (f";[cut]pad=iw+{2 * pad}:ih+{2 * pad}:{pad}:{pad}:color=black@0,split[c0][c1];[c1]alphaextract,gblur=sigma={edge:.2f}:steps=2,lutyuv=y='clip((val-36)*25,0,255)',gblur=sigma=0.7[big];"
                      f"color=0x{colour}:s={W + 2 * pad}x{H + 2 * pad},format=rgb24[paper];[paper][big]alphamerge[under];[under][c0]overlay=format=auto:shortest=1,format=rgba[cut2]")
        full = os.path.join(tmp, "full.png")
        ff("-i", work, "-i", mask, "-filter_complex", graph, "-map", "[cut2]" if edge else "[cut]", "-frames:v", "1", full)
        FW, FH = size(full)
        if "keep" in o:
            shutil.copyfile(full, out)
        else:
            m = 2 + pad
            x0, x1 = max(0, min(xs) * W // 240 - m + pad), min(FW, (max(xs) + 1) * W // 240 + m + pad + 1)
            y0, y1 = max(0, min(ys) * H // 240 - m + pad), min(FH, (max(ys) + 1) * H // 240 + m + pad + 1)
            ff("-i", full, "-vf", f"crop={x1 - x0}:{y1 - y0}:{x0}:{y0}", "-frames:v", "1", out)
        w, h = size(out)
        if "check" in o:
            loud = out.rsplit(".", 1)[0].removesuffix("-cut") + "-check.png"
            ff("-i", out, "-filter_complex", f"color=0xE4572E:s={w}x{h}[b];[b][0:v]overlay=shortest=1,format=rgb24", "-frames:v", "1", loud)
    print(f"{out}: {w}x{h}, {note}, {share:.0%} of the picture" + (f". Look at {loud}" if "check" in o else ""))
    if sides:
        print(f"It is cut off at the {' and '.join(sides)}: put that side against the edge of the frame, or behind something.")
    if share < 0.04:
        print("The subject was small in the picture, so it will be soft when it is large in the film.")


if __name__ == "__main__":
    main()
