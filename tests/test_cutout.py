#!/usr/bin/env python3
"""Checks cutout.py on pictures whose outline is known.  python3 tests/test_cutout.py"""
import math
import os
import platform
import stat
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "skills", "motion-director", "scripts", "cutout.py")
bad = []


def check(name, ok, detail=""):
    print(("  ok    " if ok else "  WRONG ") + name + ("" if ok else f"   {detail}"))
    if not ok:
        bad.append(name)


def ff(*a):
    return subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], capture_output=True, stdin=subprocess.DEVNULL)


def tool(*a, env=None):
    r = subprocess.run([sys.executable, "-I", TOOL, *a], capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def rgba(path):
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(","))
    return w, h, ff("-i", path, "-vf", "format=rgba", "-frames:v", "1", "-f", "rawvideo", "-").stdout


def main(d):
    p = lambda n: os.path.join(d, n)
    # a red ring on light grey that gets darker to the right: the grey inside the ring belongs to the subject's hole
    dist = "hypot(X-500,Y-350)"
    ff("-f", "lavfi", "-i", "color=black:s=1000x700", "-vf", f"format=gbrp,geq=r='if(lt({dist},220),if(lt({dist},90),225-X/40,200),225-X/40)':g='if(lt({dist},220),if(lt({dist},90),225-X/40,40),225-X/40)':b='if(lt({dist},220),if(lt({dist},90),225-X/40,50),225-X/40)',gblur=sigma=1.2", "-frames:v", "1", p("ring.png"))
    code, said = tool(p("ring.png"), "--how", "plain", "--keep", "--check")
    check("an even background goes away", code == 0, said)
    w, h, px = rgba(p("ring-cut.png"))
    wrong = hole = red = edge = 0
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            r, g, b, a = px[4 * (y * w + x):4 * (y * w + x) + 4]
            away = math.hypot(x - 500, y - 350)
            if away < 84:
                hole += a < 200
            elif 96 < away < 214:
                wrong += a < 250
                red += not (r > 180 and g < 70)
            elif away > 226:
                wrong += a > 5
            elif 214 <= away <= 226 and 60 < a < 250:    # the soft edge: its colour has to be the ring's, not the wall's
                edge += g > 95
    check("subject whole, background gone", wrong < 15, wrong)
    check("the same colour inside the subject stays", hole == 0, hole)
    check("the subject keeps its colour", red == 0, red)
    check("no rim of old background around it", edge < 4, edge)
    check("a picture for checking is made", os.path.isfile(p("ring-check.png")))

    tool(p("ring.png"), "--how", "plain", "--out", p("trim.png"))
    w, h, _ = rgba(p("trim.png"))
    check("trimmed to the subject", 440 <= w <= 456 and 440 <= h <= 456, (w, h))
    code, said = tool(p("ring.png"), "--how", "plain", "--out", p("paper.png"), "--outline", "20", "--colour", "00ff00")
    w, h, px = rgba(p("paper.png"))
    row = h // 2
    green = sum(1 for x in range(0, w // 4) if px[4 * (row * w + x) + 3] > 200 and px[4 * (row * w + x) + 1] > 200 and px[4 * (row * w + x)] < 80)
    check("the paper edge is as wide as asked", 15 <= green <= 25, green)

    ff("-f", "lavfi", "-i", "testsrc2=s=900x600", "-frames:v", "1", p("busy.png"))
    code, said = tool(p("busy.png"), "--how", "plain")
    check("a busy background is refused, with a way forward", code != 0 and "not even" in said and "scout.py" in said and not os.path.exists(p("busy-cut.png")), said)
    ff("-i", p("ring.png"), "-vf", "crop=600:350:200:350", p("half.png"))
    check("a subject that is cut off is mentioned", "cut off at the top" in tool(p("half.png"), "--how", "plain")[1])
    before = open(p("ring.png"), "rb").read()
    check("the original is never overwritten", tool(p("ring.png"), "--out", p("ring.png"))[0] != 0 and open(p("ring.png"), "rb").read() == before)
    with open(p("text.jpg"), "w") as f:
        f.write("hello")
    check("something that isn't a picture is refused", "not a picture" in tool(p("text.jpg"))[1])
    check("a missing file is named", "No such file" in tool(p("none.jpg"))[1])

    # rembg isn't needed to test that we call it correctly
    os.mkdir(p("bin"))
    with open(p("bin/rembg"), "w") as f:
        f.write('#!/bin/sh\n[ "$1" = i ] && ffmpeg -nostdin -v error -y -i "$2" -vf "format=rgba,geq=r=\'r(X,Y)\':g=\'g(X,Y)\':b=\'b(X,Y)\':a=\'if(lt(hypot(X-500,Y-350),220),255,0)\'" -frames:v 1 "$3"\n')
    os.chmod(p("bin/rembg"), stat.S_IRWXU)
    code, said = tool(p("ring.png"), "--how", "rembg", "--out", p("r.png"), env={**os.environ, "PATH": p("bin") + os.pathsep + os.environ["PATH"]})
    check("rembg is used when it is installed", code == 0 and "rembg" in said, said)

    if platform.system() == "Darwin" and int(platform.mac_ver()[0].split(".")[0]) >= 14:
        # a shaded ball on a table in front of a striped wall: no even background
        ball = "hypot(X-640,Y-430)"
        ff("-f", "lavfi", "-i", "color=black:s=1280x860", "-vf", f"format=gbrp,geq=r='if(lt({ball},210),255-hypot(X-560,Y-340)*0.6,if(gt(Y,560),120,150+40*mod(floor(X/90),2)))':g='if(lt({ball},210),120-hypot(X-560,Y-340)*0.35,if(gt(Y,560),90,170+30*mod(floor(X/90),2)))':b='if(lt({ball},210),40,if(gt(Y,560),70,190))',gblur=sigma=1.5", "-frames:v", "1", p("ball.png"))
        code, said = tool(p("ball.png"), "--how", "mac", "--keep")
        ok = False
        if code == 0:
            w, h, px = rgba(p("ball-cut.png"))
            same = both = 0
            for y in range(0, h, 6):
                for x in range(0, w, 6):
                    a, b = px[4 * (y * w + x) + 3] > 127, math.hypot(x - 640, y - 430) < 210
                    same += a and b
                    both += a or b
            ok = same / max(1, both) > 0.93
        check("the Mac's own engine finds a ball in front of stripes", ok, said)
    else:
        print("  --    the Mac's own engine can't be tested here")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        main(folder)
    print(f"\n{len(bad)} wrong" if bad else "\nall right")
    sys.exit(1 if bad else 0)
