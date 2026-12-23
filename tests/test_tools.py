#!/usr/bin/env python3
"""Runs the measuring tools on films whose answers are known.  python3 tests/test_tools.py"""
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "skills", "motion-director", "scripts")
bad = []


def check(name, ok, detail=""):
    print(("  ok    " if ok else "  WRONG ") + name + ("" if ok else f"   {detail}"))
    if not ok:
        bad.append(name)


def tool(script, *args):
    r = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, script), *args], capture_output=True, text=True)
    return r


def near(got, want, tol):
    return len(got) == len(want) and all(abs(a - b) <= tol for a, b in zip(sorted(got), sorted(want)))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "make_known.py"), tmp], check=True)
        names = sorted(f[:-4] for f in os.listdir(tmp) if f.endswith(".mp4"))
        film = lambda n: os.path.join(tmp, n + ".mp4")
        truth = {n: json.load(open(os.path.join(tmp, n + ".json"))) for n in names}
        with ThreadPoolExecutor(4) as ex:
            pulses = dict(zip(names, ex.map(lambda n: tool("pulse.py", film(n), "--json", "--out", os.path.join(tmp, "p", n)), names)))
            docs = dict(zip(names, ex.map(lambda n: tool("doctor.py", film(n), "--json"), names)))
        for n in names:
            if pulses[n].returncode or not docs[n].stdout.startswith("["):
                check(f"{n}: tools ran", False, (pulses[n].stderr + docs[n].stderr)[-400:])
        if bad:
            sys.exit(1)
        P = {n: json.loads(r.stdout) for n, r in pulses.items()}
        D = {n: {x["what"]: x for x in json.loads(r.stdout)} for n, r in docs.items()}
        level = lambda n, what: D[n].get(what, {}).get("level")

        print("pulse.py")
        for n in ("cuts_on_hits", "cuts_by_luck", "healthy"):
            check(f"{n}: every cut found, nothing extra", near(P[n]["cuts"], truth[n]["cuts"], 0.04), P[n]["cuts"])
        for n in ("eased_moves", "one_bad_frame"):
            check(f"{n}: no false cuts", P[n]["cuts"] == [], P[n]["cuts"])
        check("cuts on hits are called real sync", P["cuts_on_hits"]["cut_sync"]["p_value"] < 0.001)
        check("chance is reported higher when sound is busy",
              P["cuts_by_luck"]["cut_sync"]["chance"] > 3 * P["cuts_on_hits"]["cut_sync"]["chance"])
        check("two moves found", len(P["eased_moves"]["moves"]) == 2, P["eased_moves"]["moves"])
        if len(P["eased_moves"]["moves"]) == 2:
            a, b = P["eased_moves"]["moves"]
            check("ease-out peaks early, ease-in peaks late", a["peak"] < 0.35 and b["peak"] > 0.65, (a["peak"], b["peak"]))
            check("move times right", abs(a["start"] - 1.0) < 0.08 and abs(b["end"] - 4.1) < 0.12, (a["start"], b["end"]))
        check("three holds found", len(P["eased_moves"]["holds"]) == 3, P["eased_moves"]["holds"])
        check("tempo of a steady beat", abs((P["beat_120"]["tempo"] or 0) - 120) < 2, P["beat_120"]["tempo"])
        check("flash told apart from a cut", near(P["one_bad_frame"]["flashes"], truth["one_bad_frame"]["flashes"], 0.04))

        print("doctor.py")
        check("healthy film: nothing to fix", not [x for x in D["healthy"].values() if x["level"] == "FIX"], D["healthy"])
        check("healthy film: nothing to look at", not [x for x in D["healthy"].values() if x["level"] == "LOOK"],
              [x for x in D["healthy"].values() if x["level"] == "LOOK"])
        check("wrong frame caught", level("one_bad_frame", "single frames") == "LOOK")
        check("wrong frame time right", "0:02.4" in D["one_bad_frame"]["single frames"]["text"])
        for n in ("strobe", "panel_blink"):
            check(f"{n}: unsafe flashing caught", level(n, "flashing") == "FIX")
        for n in ("tiny_lights", "small_blink", "healthy", "one_bad_frame", "eased_moves"):
            check(f"{n}: no false flashing alarm", level(n, "flashing") == "OK", D[n].get("flashing"))
        check("stutter caught", level("stutter", "stutter") == "LOOK")
        check("no false stutter", level("eased_moves", "stutter") == "OK" and level("tiny_lights", "stutter") == "OK")
        check("blank start, empty end, frozen middle caught",
              all(level("dead_air", k) == "LOOK" for k in ("first frame", "ending", "frozen")))
        check("quiet sound caught", level("dead_air", "loudness") == "FIX")

        print("eyes.py")
        for args in (["sheet", film("healthy"), "a.jpg"], ["strip", film("eased_moves"), "b.jpg", "--at", "1"],
                     ["curves", film("eased_moves"), "c.png", "--at", "0.5", "--for", "2", "--row", "50"],
                     ["curves", film("eased_moves"), "c2.png", "--at", "0.5", "--for", "2", "--col", "50"],
                     ["trail", film("eased_moves"), "d.png", "--at", "0.9", "--for", "0.8"],
                     ["phone", film("healthy"), "e.jpg"], ["pair", film("healthy"), film("eased_moves"), "f.jpg"]):
            args = [os.path.join(tmp, a) if a.endswith((".jpg", ".png")) else a for a in args]
            r = tool("eyes.py", *args)
            out = next(a for a in args if a.endswith((".jpg", ".png")))
            check(args[0] + (" " + args[-2] if args[0] == "curves" else ""), r.returncode == 0 and os.path.getsize(out) > 500, r.stderr[-300:])
        for n, vf in (("same", "null"), ("moved", "crop=iw-160:ih:0:0,pad=iw+160:ih:160:0:black"), ("tinted", "colorchannelmixer=rr=0.6")):
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=1280x720", "-vf", vf, "-frames:v", "1", os.path.join(tmp, n + ".png")], check=True)
        score = {}
        for n in ("same", "moved", "tinted"):
            r = tool("eyes.py", "compare", os.path.join(tmp, "same.png"), os.path.join(tmp, n + ".png"), os.path.join(tmp, "cmp.jpg"))
            score[n] = [int(x) for x in r.stdout.replace("of 100", "").split("layout")[1].split("colour")[0].split() + r.stdout.split("colour")[1].split()[:1]] if r.returncode == 0 else r.stderr
        check("compare: the same picture scores 100, a moved one loses layout, a tinted one loses colour",
              score["same"] == [100, 100] and score["moved"][0] < 80 and score["tinted"][0] > 85 and score["tinted"][1] < 95, score)
        r = tool("eyes.py", "strip", film("healthy"), os.path.join(tmp, "x.jpg"))
        check("a missing option gives a plain message", r.returncode != 0 and "--at is needed" in r.stderr, r.stderr)
    print(f"\n{len(bad)} wrong" if bad else "\nall right")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
