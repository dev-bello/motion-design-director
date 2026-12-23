#!/usr/bin/env python3
"""Checks words.py and mix.py on sounds whose answers are known.  python3 tests/test_sound.py"""
import array
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "..", "skills", "motion-director")
R, bad = 48000, []


def check(name, ok, detail=""):
    print(("  ok    " if ok else "  WRONG ") + name + ("" if ok else f"   {detail}"))
    if not ok:
        bad.append(name)


def save(path, f, seconds, channels=1):
    a = array.array("h")
    for i in range(int(R * seconds)):
        a.extend([int(max(-1, min(1, f(i / R))) * 32000)] * channels)
    with wave.open(path, "wb") as o:
        o.setnchannels(channels)
        o.setsampwidth(2)
        o.setframerate(R)
        o.writeframes(a.tobytes())


def load(path, channels=1):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-ac", str(channels), "-ar", str(R), "-f", "s16le", "-"],
                         capture_output=True, stdin=subprocess.DEVNULL).stdout
    a = array.array("h")
    a.frombytes(raw)
    return a


def rises(a, start, end, share=0.3):
    """The first moment a stretch of sound reaches a share of its own peak."""
    s = a[int(start * R):int(end * R)]
    top = max(abs(v) for v in s)
    return start + next(i for i, v in enumerate(s) if abs(v) >= share * top) / R


def tool(path, *args, env=None):
    return subprocess.run([sys.executable, "-I", os.path.join(SKILL, path), *args], capture_output=True, text=True, env=env)


def mixing(d):
    random.seed(4)
    p = lambda n: os.path.join(d, n)
    save(p("thud.wav"), lambda t: 0 if t < .3 else .9 * math.exp(-(t - .3) * 22) * (math.sin(565 * (t - .3)) + .5 * random.uniform(-1, 1) * math.exp(-(t - .3) * 90)), .9)
    save(p("whoosh.wav"), lambda t: .5 * random.uniform(-1, 1) * math.exp(-((t - .4) / .12) ** 2), .8)
    save(p("tick.wav"), lambda t: .8 * math.exp(-t * 300) * math.sin(15708 * t), .1)
    save(p("music.wav"), lambda t: .3 * (math.sin(1382 * t) + math.sin(2073 * t)) / 2, 13, 2)
    save(p("voice.wav"), lambda t: .25 * (1 if t % 1.9 < 1.4 else 0) * (.55 + .45 * math.sin(25 * t)) * sum(math.sin(880 * k * t) / k for k in range(1, 9)), 5)

    # effects alone: does each one sound when it was asked to?
    with open(p("fx.json"), "w") as f:
        json.dump({"seconds": 12, "effects": [{"file": "thud.wav", "at": 1}, {"file": "whoosh.wav", "at": 3}, {"file": "thud.wav", "at": 6, "pitch": -5, "pan": -1},
                                              {"file": "tick.wav", "at": 9, "pan": 1}, {"file": "thud.wav", "at": .1}]}, f)
    r = tool("kit/mix.py", p("fx.json"), p("fx.wav"))
    check("effects are mixed", r.returncode == 0, r.stderr[-300:])
    a = load(p("fx.wav"))
    check("the mix is exactly as long as the film", len(a) == 12 * R, len(a) / R)
    for name, want, a0, a1 in (("a thud with silence in front", 1, .6, 1.6), ("a thud five semitones lower", 6, 5.5, 6.6), ("a tick", 9, 8.5, 9.4), ("a hit just after the start", .1, 0, .5)):
        got = rises(a, a0, a1)
        check(f"{name} lands on its moment", abs(got - want) < .008, f"asked {want}, heard {got:.4f}")
    n = R // 20
    top = max(range(int(2.4 * R), int(3.6 * R) - n, 480), key=lambda i: sum(v * v for v in a[i:i + n:4]))
    check("a whoosh peaks on its moment", abs((top + n / 2) / R - 3) < .02, (top + n / 2) / R)
    s = load(p("fx.wav"), 2)
    side = lambda t, c: max(map(abs, s[int(t * R) * 2 + c:int((t + .3) * R) * 2 + c:2]))
    check("panning goes to the right side", side(5.95, 0) > 20 * side(5.95, 1) and side(8.95, 1) > 20 * side(8.95, 0), (side(5.95, 0), side(5.95, 1)))

    # everything together: is the voice on top, and is the level right?
    with open(p("all.json"), "w") as f:
        json.dump({"seconds": 12, "voice": {"file": "voice.wav", "at": 3}, "music": {"file": "music.wav"}, "effects": [{"file": "thud.wav", "at": 1}, {"file": "tick.wav", "at": 11}]}, f)
    r = tool("kit/mix.py", p("all.json"), p("all.wav"))
    check("a full mix is made", r.returncode == 0, r.stderr[-300:])
    margin = float(r.stdout.split("voice   ")[1].split(" dB")[0]) if "voice   " in r.stdout else 0
    check("the voice stands 12 dB above the rest", margin >= 11.8, r.stdout)
    m = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", p("all.wav"), "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    level, peak = (float(next(x for x in m[m.rfind("Summary"):].splitlines() if k in x).split(":")[1].split()[0]) for k in ("I:", "Peak:"))
    check("the whole is as loud as asked, without clipping", abs(level + 14) < .6 and peak <= -1.3, (level, peak))
    b = load(p("all.wav"))
    loud = lambda t0, t1: math.sqrt(sum(v * v for v in b[int(t0 * R):int(t1 * R):3]) / ((t1 - t0) * R / 3))
    pause = loud(4.45, 4.85)                             # a breath inside the voice: only the music is left
    check("music steps back under the voice and returns", pause < .5 * loud(9.5, 10.5), (pause, loud(9.5, 10.5)))
    check("and does not jump up in a breath", loud(4.45, 4.6) < 1.3 * loud(4.7, 4.85) and loud(4.7, 4.85) < 1.3 * loud(4.45, 4.6))

    r = tool("kit/mix.py", p("fx.json"), "--help")
    check("help is shown", "cues.json" in r.stdout)
    with open(p("no.json"), "w") as f:
        json.dump({"seconds": 3, "effects": [{"file": "gone.wav", "at": 1}]}, f)
    r = tool("kit/mix.py", p("no.json"), p("no.wav"))
    check("a missing sound is named", r.returncode and "gone.wav" in r.stderr, r.stderr)


def timing(d):
    # "speech": one buzz for every syllable, a breath at every comma, a pause at every full stop
    p = lambda n: os.path.join(d, n)
    text = "Every morning, the same line forms outside. Nobody knows how long it takes. So we asked: what if the line could wait for you?"
    beats = {"Every": 3, "morning,": 2, "outside.": 2, "Nobody": 3}
    t, truth, parts = .5, [], []
    for w in text.split():
        truth.append(t)
        for _ in range(beats.get(w, 1)):
            parts.append((t, t + .15))
            t += .17
        t += .5 if w[-1] in ".?" else .28 if w[-1] in ",:" else .02
    on = bytearray(int((t + .5) * 1000))
    for s, e in parts:
        on[int(s * 1000):int(e * 1000)] = b"\1" * (int(e * 1000) - int(s * 1000))
    save(p("say.wav"), lambda x: .4 * on[min(len(on) - 1, int(x * 1000))] * math.sin(1100 * x), t + .5)
    with open(p("say.txt"), "w") as f:
        f.write(text)
    r = tool("scripts/words.py", p("say.wav"), "--script", p("say.txt"), "--out", p("w"))
    check("words are timed from a script", r.returncode == 0, r.stderr[-300:])
    words = json.load(open(p("w/words.json")))
    off = [abs(a["at"] - b) for a, b in zip(words, truth)]
    check("every word is there, in order", [w["word"] for w in words] == text.split())
    starts = [i for i, w in enumerate(text.split()) if i == 0 or text.split()[i - 1][-1] in ".,:?"]
    check("a word after a pause is exact", max(off[i] for i in starts) < .05, [round(off[i], 3) for i in starts])
    check("the others are close", sorted(off)[int(len(off) * .8)] < .2, sorted(off)[-3:])
    srt = open(p("w/captions.srt")).read()
    body = [b.split("\n")[2:] for b in srt.strip().split("\n\n")]
    check("captions hold every word once", " ".join(" ".join(b) for b in body).split() == text.split())
    check("captions have two short lines at most", all(len(b) <= 2 and all(len(x) <= 42 for x in b) for b in body), body)

    # with a pretend whisper.cpp: is its output read the right way?
    os.mkdir(p("bin"))
    with open(p("bin/whisper-cli"), "w") as f:
        f.write("#!/bin/sh\nwhile [ $# -gt 0 ]; do [ \"$1\" = -of ] && out=\"$2\"; shift; done\n"
                "printf 'start,end,text\\n0,40,\" [BLANK_AUDIO]\"\\n500,900,\" Hello\"\\n900,910,\",\"\\n1300,1700,\" world.\"\\n' > \"$out.csv\"\n")
    os.chmod(p("bin/whisper-cli"), 0o755)
    open(p("model.bin"), "w").close()
    r = tool("scripts/words.py", p("say.wav"), "--model", p("model.bin"), "--out", p("h"), env={**os.environ, "PATH": p("bin") + os.pathsep + os.environ["PATH"]})
    heard = json.load(open(p("h/words.json"))) if r.returncode == 0 else r.stderr
    check("heard words are read", heard == [{"word": "Hello,", "at": .5, "until": .9}, {"word": "world.", "at": 1.3, "until": 1.7}], heard)
    save(p("none.wav"), lambda x: 0, 1)
    r = tool("scripts/words.py", p("none.wav"), "--script", p("say.txt"))
    check("silence is refused with a reason", r.returncode and "silent" in r.stderr, r.stderr)


def pack(d):
    """The kit's own sounds."""
    p, home = lambda n: os.path.join(d, n), os.path.join(SKILL, "kit", "sounds")
    book = json.load(open(os.path.join(home, "sounds.json")))["sounds"]
    files = {f for f in os.listdir(home) if f.endswith(".flac")}
    check(f"all {len(book)} sounds are there, described and free", {s["file"] for s in book} == files and all(s["licence"] == "CC0 1.0" and s["page"].startswith("https://") and s["for"] for s in book))
    off = []
    for s in book:
        a = load(os.path.join(home, s["file"]))
        top = max(map(abs, a)) / 32768
        if not (0.05 < top < 0.99 and abs(len(a) / R - s["seconds"]) < 0.02 and s["hit"] <= s["seconds"] + 0.01 and max(abs(a[0]), abs(a[-1])) < 900):
            off.append((s["file"], round(top, 2), len(a) / R, a[0], a[-1]))
    check("none is clipped, silent, or begins or ends with a click", not off, off)
    with open(p("kit.json"), "w") as f:
        json.dump({"seconds": 9, "effects": [{"file": "tap-*", "at": 1}, {"file": "tap-*", "at": 1.5}, {"file": "tap-*", "at": 2}, {"file": "rise-short", "at": 5}, {"file": "land-logo", "at": 7}]}, f)
    r = tool("kit/mix.py", p("kit.json"), p("kit.wav"))
    check("kit sounds are found by name, variants take turns", all(x in r.stdout for x in ("tap-1", "tap-2", "tap-3")), r.stdout + r.stderr)
    a = load(p("kit.wav"))
    loud = lambda t0, t1: sum(v * v for v in a[int(t0 * R):int(t1 * R)]) / (t1 - t0)
    check("a rise stops on the moment", loud(4.8, 4.98) > 300 * loud(5.02, 5.2), (loud(4.8, 4.98), loud(5.02, 5.2)))
    check("the logo hit lands on its moment", abs(rises(a, 6.6, 7.4) - 7) < .01, rises(a, 6.6, 7.4))
    db = lambda x, t0, t1: 10 * math.log10(max(1e-12, sum(v * v for v in x[int(t0 * R):int(t1 * R)]) / ((t1 - t0) * R) / 32768 ** 2))
    levels = []
    for room in (None, -50):
        with open(p("room.json"), "w") as f:
            json.dump({"seconds": 5, "effects": [{"file": "tap-1", "at": 1}, {"file": "knock", "at": 1.03}, *({"file": "tick-*", "at": 4 + i * .04} for i in range(6))], **({"room": room} if room else {})}, f)
        r = tool("kit/mix.py", p("room.json"), p("room.wav"))
        levels.append(db(load(p("room.wav")), 2, 3.8))
    check("a pause is empty, or has the quiet air of a room at the level asked for", levels[0] < -85 and abs(levels[1] + 50) < 2, levels)
    check("two hits almost together are pointed out, a rattle is not", r.stdout.count("too close to be two") == 1 and "tap-1 and knock" in r.stdout, r.stdout)
    r = tool("kit/mix.py", p("bad.json") if open(p("bad.json"), "w").write('{"seconds":2,"effects":[{"file":"boing","at":1}]}') else "", p("x.wav"))
    check("a wrong name lists what there is", "boing" in r.stderr and "whoosh" in r.stderr, r.stderr)


def hearing(d):
    """ears.py on sounds and small pieces of music that were made for it."""
    p = lambda n: os.path.join(d, n)
    random.seed(9)
    noise = [random.uniform(-1, 1) for _ in range(R * 3)]
    save(p("e-tick.wav"), lambda t: .8 * noise[int(t * R)] * math.exp(-t * 260), .3)
    save(p("e-thud.wav"), lambda t: .9 * math.sin(2 * math.pi * 70 * t) * math.exp(-t * 9), .9)
    air = [0.0] * (R * 2)
    for i in range(1, len(air)):                                             # air: noise without the very low and the very high
        air[i] = air[i - 1] + .25 * (noise[i] - air[i - 1])
    save(p("e-whoosh.wav"), lambda t: 1.6 * (air[int(t * R)] - air[max(0, int(t * R) - 40)]) * math.exp(-((t - .5) / .17) ** 2), 1.2)
    save(p("e-rise.wav"), lambda t: 1.4 * (air[int(t * R)] - air[max(0, int(t * R) - 40)]) * (t / 1.5) ** 3 if t < 1.5 else 0, 1.7)
    save(p("e-chime.wav"), lambda t: .6 * math.sin(2 * math.pi * 880 * t) * math.exp(-t * 5), 1.4)
    save(p("e-knocks.wav"), lambda t: .8 * noise[int(t * R)] * sum(math.exp(-(t - k) * 60) for k in (.2, .6, 1.0) if t >= k), 1.6)
    names = ["e-tick", "e-thud", "e-whoosh", "e-rise", "e-chime", "e-knocks"]
    r = tool("scripts/ears.py", *[p(n + ".wav") for n in names], "--json")
    got = dict(zip(names, json.loads(r.stdout))) if r.returncode == 0 else {}
    want = {"e-tick": "tick", "e-thud": "heavy landing", "e-whoosh": "whoosh", "e-rise": "swell or riser", "e-chime": "chime", "e-knocks": "a series of 3"}
    wrong = {n: got.get(n, {}).get("use") for n, w in want.items() if not str(got.get(n, {}).get("use")).startswith(w)}
    check("tick, thud, whoosh, rise, chime and knocks are told apart", not wrong, wrong or r.stderr)
    if got:
        check("the hit is where it was put", abs(got["e-whoosh"]["hit"] - .5) < .06 and got["e-thud"]["hit"] < .03, (got["e-whoosh"]["hit"], got["e-thud"]["hit"]))
        check("a clear note is named, a whoosh has none", got["e-chime"]["note"] == "A5" and got["e-whoosh"]["note"] is None, (got["e-chime"]["note"], got["e-whoosh"]["note"]))
        check("three knocks at the right times", [round(t, 1) for t in got["e-knocks"]["blows"]] == [.2, .6, 1.0], got["e-knocks"]["blows"])

    def song(name, bpm, chords, lift=None, long=32, low=1.0):
        """Chords that change every bar, a kick on every beat. After the lift: louder, with a hi-hat."""
        beat, tone = 60 / bpm, lambda n: 440 * 2 ** ((n - 69) / 12)

        def f(t):
            b, on = t / beat, lift is None or t >= lift
            chord = chords[int(b // 4) % len(chords)]
            x = sum(math.sin(2 * math.pi * tone(n) * t) + .4 * math.sin(4 * math.pi * tone(n) * t) for n in chord) * .05 * (1 if on else .45)
            k = (b % 1) * beat
            x += .5 * low * (1 if on else .3) * math.sin(2 * math.pi * 60 * k) * math.exp(-k * 22)
            h = (b * 2 % 1) * beat / 2
            return x + (.16 * noise[int(t * R) % len(noise)] * math.exp(-h * 90) if on and lift is not None else 0)
        save(p(name), f, long)
    song("m-major.wav", 100, [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)])                       # C F G C
    song("m-minor.wav", 126, [(57, 60, 64), (62, 65, 69), (64, 67, 71), (57, 60, 64)], lift=16)              # Am Dm Em Am
    r = tool("scripts/ears.py", p("m-major.wav"), p("m-minor.wav"), "--seconds", "20", "--json")
    m = {os.path.basename(x["file"]): x for x in json.loads(r.stdout)} if r.returncode == 0 else {}
    a, b = m.get("m-major.wav", {}), m.get("m-minor.wav", {})
    check("tempo", abs((a.get("bpm") or 0) - 100) < 1.5 and abs((b.get("bpm") or 0) - 126) < 2, (a.get("bpm"), b.get("bpm"), r.stderr[-200:]))
    check("key", a.get("key") == "C major" and b.get("key") == "A minor", (a.get("key"), b.get("key")))
    check("the lift is found", any(abs(t - 16) < 1 for t in b.get("lifts", [])) and not a.get("lifts"), (b.get("lifts"), a.get("lifts")))
    check("the suggested part has the lift in its second half", b.get("use_lifts") and 9 <= b["use_lifts"][0] <= 16.5, (b.get("use_from"), b.get("use_lifts")))
    check("the first beat is on the beat", min(a.get("first_beat", 9) % .6, .6 - a.get("first_beat", 9) % .6) < .05, a.get("first_beat"))
    r = tool("scripts/ears.py", p("m-major.wav"), "--look", p("look.png"))
    check("a picture of the sound is made", os.path.isfile(p("look.png")) and os.path.getsize(p("look.png")) > 3000, r.stderr)
    r = tool("scripts/ears.py", p("m-major.wav"), "--for", "wobbly")
    check("a feeling it doesn't know is said, with the ones it knows", "wobbly" in r.stdout and "hopeful" in r.stdout, r.stdout + r.stderr)


def main():
    with tempfile.TemporaryDirectory() as d:
        mixing(d)
        timing(d)
        pack(d)
        hearing(d)
    print("all right" if not bad else f"{len(bad)} wrong")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
