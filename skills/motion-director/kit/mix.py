#!/usr/bin/env python3
"""mix.py: puts voice, music and effects together at the right moments and the right levels.

  python3 -I mix.py cues.json mix.wav           then: node render.mjs film.html film.mp4 --audio mix.wav

cues.json (files are found next to it; everything except "seconds" is optional):

  { "seconds": 20,
    "voice":   [ { "file": "voice.wav", "at": 1.2 } ],
    "music":   { "file": "music.wav", "from": 0, "gain": 0, "fade": 1.0 },
    "effects": [ { "file": "land-soft-1", "at": 2.0, "gain": -4, "pan": -0.3 },
                 { "file": "tap-*", "at": 2.8 }, { "file": "tap-*", "at": 3.0 },
                 { "file": "my-whoosh.wav", "at": 3.6, "pitch": -2, "length": 0.6 } ],
    "room": -50, "loudness": -14, "peak": -1.5, "margin": 12, "duck": 8 }

  at       the moment you HEAR it. For effects that is their loudest rise: the tool finds it and lines it up,
           so a thud with silence in front still lands on the frame. Add "hit": 0.12 to say yourself where it
           is in the file, "hit": "start" to line up the beginning, "hit": "end" for a rise that stops on the moment. Voice always starts at its beginning.
  file     a sound next to cues.json, or the name of one in kit/sounds (see sounds.json there). A star takes the
           variants in turn, so that the same recording never comes twice in a row.
  gain     decibels. pan: -1 left to 1 right. pitch: semitones. length: stop after so many seconds.
  room     the faint air of an empty room under everything, in decibels (-46 is audible on headphones, -54 barely). Without it, a pause sounds broken.
  duck     how much quieter the music gets under the voice. margin: how far the voice must stand above everything else.

Only Python and ffmpeg. Tells you what it measured in the result, not what it hoped for.
"""
import array
import fnmatch
import json
import math
import os
import subprocess
import sys
import tempfile

RATE = 48000


def stop(text):
    sys.exit(text)


def ff(*args, take=False):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", *(["-v", "error"] if take is not None else []), "-y", *args], capture_output=True)
    if r.returncode:
        stop("ffmpeg: " + r.stderr.decode(errors="replace")[-500:])
    return r.stdout if take else r.stderr.decode(errors="replace")


def read(path, rate=8000, af=""):
    """The sound as numbers, one channel."""
    raw = ff("-i", path, "-vn", *(["-af", af] if af else []), "-ac", "1", "-ar", str(rate), "-f", "s16le", "-", take=True)
    a = array.array("h")
    a.frombytes(raw[: len(raw) // 2 * 2])
    if sys.byteorder == "big":
        a.byteswap()
    return a


def energy(a, rate, ms=5):
    n = max(1, rate * ms // 1000)
    return [sum(v * v for v in a[i:i + n]) / n for i in range(0, len(a) - n + 1, n)]


def hit(path):
    """Seconds from the start of the file to the moment the ear takes as "now"."""
    e = energy(read(path, 16000), 16000)
    if not e or max(e) < 4:
        return None
    s = [sum(e[max(0, i - 1):i + 2]) / len(e[max(0, i - 1):i + 2]) for i in range(len(e))]
    top = max(s)
    i = next(k for k, v in enumerate(s) if v >= 0.5 * top)           # the first moment at half of its full power
    return max(0, i - 0.5) * 0.005 if s[max(0, i - 3)] < 0.1 * top else s.index(top) * 0.005   # sharp: its edge. soft: its top


def seconds(path):
    return len(read(path, 8000)) / 8000


def loudness(path):
    text = ff("-i", path, "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-", take=None)
    tail = text[text.rfind("Summary:"):]
    get = lambda name: next((float(line.split(":")[1].split()[0]) for line in tail.splitlines() if line.strip().startswith(name) and "-inf" not in line), -99.0)
    return get("I:"), get("Peak:")


def speaking(e):
    """Which 50 ms pieces of the voice are really speech."""
    top = sorted(e)[int(len(e) * 0.95)] if e else 0
    return [v > top * 0.004 and v > 4 for v in e]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if len(args) != 2:
        print(__doc__.strip())
        return
    try:
        with open(args[0], encoding="utf-8") as f:
            cues = json.load(f)
    except (OSError, ValueError) as e:
        stop(f"Cannot read {args[0]}: {e}")
    home, out = os.path.dirname(os.path.abspath(args[0])), args[1]
    long = float(cues.get("seconds") or stop('"seconds" is missing: how long is the film?'))
    target, peak, margin, duck = float(cues.get("loudness", -14)), float(cues.get("peak", -1.5)), float(cues.get("margin", 12)), float(cues.get("duck", 8))
    pack, turn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds"), {}
    known = {}
    if os.path.isfile(os.path.join(pack, "sounds.json")):
        with open(os.path.join(pack, "sounds.json"), encoding="utf-8") as f:
            known = {s["file"][:-5]: s for s in json.load(f)["sounds"]}

    def find(name):
        if "*" in name:
            some = sorted(k for k in known if fnmatch.fnmatch(k, name)) or stop(f"No sound in the kit fits {name}. There are: {', '.join(known)}")
            turn[name] = turn.get(name, -1) + 1
            name = some[turn[name] % len(some)]
        for p in (name, os.path.join(home, name), os.path.join(pack, name + ".flac"), os.path.join(pack, name)):
            if os.path.isfile(p):
                return p
        stop(f"No such sound: {name}" + (f". The kit has: {', '.join(known)}" if "." not in name else ""))

    def moment(path):
        """Where the hit is. For the kit's own sounds it is written down."""
        s = known.get(os.path.basename(path)[:-5]) if os.path.dirname(os.path.abspath(path)) == pack else None
        return float(s["hit"]) if s else hit(path)
    voice, effects, music, notes = cues.get("voice", []), cues.get("effects", []), cues.get("music"), []
    voice = [voice] if isinstance(voice, dict) else voice
    if not (voice or effects or music):
        stop("There is nothing to mix.")

    with tempfile.TemporaryDirectory() as tmp:
        def stem(name, clips):
            """Lays clips on one long track. A clip is (file, start in the film, filters)."""
            path = os.path.join(tmp, name + ".wav")
            if not clips:
                return None
            inputs, chains, labels = [], [], ""
            for i, (file, start, filters) in enumerate(clips):
                inputs += ["-i", file]
                trim = f"atrim=start={-start:.4f},asetpts=PTS-STARTPTS," if start < 0 else ""
                lead = round(max(0, start) * RATE)
                chains.append(f"[{i}:a]aresample={RATE},aformat=sample_fmts=fltp:channel_layouts=stereo,{filters}{trim}adelay={lead}S|{lead}S[c{i}]")
                labels += f"[c{i}]"
            graph = ";".join(chains) + f";{labels}amix=inputs={len(clips)}:normalize=0:dropout_transition=0,apad,atrim=end={long}[o]"
            script = os.path.join(tmp, name + ".txt")
            with open(script, "w") as f:
                f.write(graph)
            ff(*inputs, "-/filter_complex", script, "-map", "[o]", "-c:a", "pcm_f32le", path)
            return path

        # effects land on their hit, not on the beginning of their file
        clips, moved = [], []
        for e in effects:
            file, at = find(e["file"]), float(e["at"])
            speed = 2 ** (float(e.get("pitch", 0)) / 12)
            h = e.get("hit", "auto")
            inside = 0.0 if h == "start" else seconds(file) if h == "end" else float(h) if h != "auto" else moment(file)
            if inside is None:
                notes.append(f"{e['file']} is silent.")
                continue
            inside /= speed
            pan, gain = max(-1, min(1, float(e.get("pan", 0)))), float(e.get("gain", 0))
            left, right = math.cos((pan + 1) * math.pi / 4) * math.sqrt(2), math.sin((pan + 1) * math.pi / 4) * math.sqrt(2)
            f = (f"asetrate={round(RATE * speed)},aresample={RATE}," if speed != 1 else "") + (f"atrim=end={float(e['length'])},afade=t=out:st={max(0, float(e['length']) - 0.06)}:d=0.06," if "length" in e else "")
            f += f"volume={gain}dB,pan=stereo|c0={left:.4f}*c0|c1={right:.4f}*c1," + "afade=t=in:d=0.003,"
            clips.append((file, at - inside, f))
            moved.append((at, os.path.splitext(os.path.basename(file))[0], inside))
            if at > long:
                notes.append(f"{e['file']} at {at} s is after the end.")
        fx = stem("fx", clips)
        vo = stem("vo", [(find(v["file"]), float(v.get("at", 0)), f"volume={float(v.get('gain', 0))}dB,afade=t=in:d=0.008,") for v in voice])
        mu = None
        if music:
            fade = float(music.get("fade", 1.0))
            mu = stem("mu", [(find(music["file"]), float(music.get("at", 0)) - float(music.get("from", 0)), f"volume={float(music.get('gain', 0))}dB,")])
            ff("-i", mu, "-af", f"afade=t=in:d=0.01,afade=t=out:st={max(0, long - fade)}:d={fade}", "-c:a", "pcm_f32le", mu + ".wav")
            mu += ".wav"

        # where someone speaks, everything else steps back: it starts to leave a little before the first word
        def under(depth_mu, depth_fx):
            parts = []
            for track, depth in ((mu, depth_mu), (fx, depth_fx)):
                if not track:
                    continue
                path = track + ".u.wav"
                if spoken and depth > 0.05:
                    g = 10 ** (-depth / 20)
                    pieces = "+".join(f"between(t,{a - 0.25:.3f},{b + 0.45:.3f})*min(1,min((t-{a - 0.25:.3f})/0.2,({b + 0.45:.3f}-t)/0.4))" for a, b in spoken)
                    script = path + ".txt"
                    with open(script, "w") as f:
                        f.write(f"asetnsamples=n=240,volume=eval=frame:volume='1-{1 - g:.5f}*min(1,{pieces})'")
                    ff("-i", track, "-/filter:a", script, "-c:a", "pcm_f32le", path)
                else:
                    path = track
                parts.append(path)
            return parts

        def join(parts, name):
            path = os.path.join(tmp, name + ".wav")
            if not parts:
                return None
            ff(*[x for p in parts for x in ("-i", p)], "-filter_complex", f"amix=inputs={len(parts)}:normalize=0", "-c:a", "pcm_f32le", path)
            return path

        spoken, measured = [], None
        if vo:
            e = energy(read(vo, 8000), 8000, 50)
            talk = speaking(e)
            for i, on in enumerate(talk):
                if on:
                    a, b = i * 0.05, (i + 1) * 0.05
                    if spoken and a - spoken[-1][1] < 0.7:
                        spoken[-1][1] = b
                    else:
                        spoken.append([a, b])

        def gap(rest):
            """Decibels between the voice and everything else, only while someone speaks. Ears do not count deep bass, so neither do we."""
            ear = "highpass=f=150"
            v, r = energy(read(vo, 8000, ear), 8000, 50), energy(read(rest, 8000, ear), 8000, 50)
            pairs = [(a, b) for a, b, on in zip(v, r, talk) if on]
            return 10 * math.log10(max(1e-9, sum(a for a, _ in pairs)) / max(1e-9, sum(b for _, b in pairs)))

        rest = join(under(duck, 0), "rest")
        if vo and rest:
            measured = gap(rest)
            if measured < margin - 0.2:
                more = margin - measured + 0.3
                rest = join(under(duck + more, more), "rest")
                notes.append(f"Under the voice I lowered music and effects by another {more:.1f} dB, because the voice was only {measured:.1f} dB above them.")
                measured = gap(rest)

        # loudness of the whole film, with a ceiling for the peaks
        whole = join([x for x in (vo, rest) if x], "all")
        now, _ = loudness(whole)
        if now < -70:
            stop("The mix is silent.")
        gain, air = target - now, None
        if cues.get("room") is not None:                     # soft low noise, a little different in each ear
            level, air = float(cues["room"]), os.path.join(tmp, "air.wav")
            if not -90 <= level <= -30:
                stop("room is a level in decibels between -90 and -30, for example -50")
            noise = ";".join(f"anoisesrc=d={long:.3f}:c=brown:r={RATE}:a=0.5:seed={seed},highpass=f=90,lowpass=f=700[n{seed}]" for seed in (7, 8)) + ";[n7][n8]amerge=inputs=2"
            ff("-f", "lavfi", "-i", noise, "-c:a", "pcm_f32le", air)
            e = energy(read(air, 8000), 8000, 50)
            quiet = level - 10 * math.log10(max(1e-12, sum(e) / len(e) / 32768 ** 2))
        for _ in range(3):
            limit = 10 ** ((peak - 0.2) / 20)
            chain = f"volume={gain:.3f}dB,aresample=192000,alimiter=limit={limit:.5f}:attack=2:release=60:level=disabled:latency=1,aresample={RATE}"
            if air:
                ff("-i", whole, "-i", air, "-filter_complex", f"[0:a]{chain}[a];[1:a]volume={quiet:.2f}dB,afade=t=in:d=0.4,afade=t=out:st={max(0, long - 0.4):.3f}:d=0.4[b];[a][b]amix=inputs=2:normalize=0", "-c:a", "pcm_s24le", out)
            else:
                ff("-i", whole, "-af", chain, "-c:a", "pcm_s24le", out)
            got, top = loudness(out)
            if abs(got - target) < 0.3:
                break
            gain += target - got
        if target - got > 0.7:
            notes.append(f"The loudest moments stop it at {got:.1f} LUFS. They are far louder than the rest: lower them, and the film gets louder as a whole.")

    print(f"{out}: {long:g} s, {got:.1f} LUFS (aim {target:g}), highest peak {top:.1f} dB")
    if measured is not None:
        print(f"voice   {measured:.1f} dB above everything else while someone speaks (at least {margin:g})")
    if moved:
        print("lined up  " + ", ".join(f"{name} at {at:g} s" + (f" (its hit is {inside * 1000:.0f} ms into the file)" if inside > 0.004 else "") for at, name, inside in sorted(moved)[:12]) + (" …" if len(moved) > 12 else ""))
    hits = sorted(moved)
    for a, b in zip(hits, hits[1:]):
        # two alone are a mistake. Many in a row are a rattle, a count, a crowd: those are meant
        if 0.012 < b[0] - a[0] < 0.05 and sum(abs(h[0] - a[0]) < 0.2 for h in hits) < 4:
            notes.append(f"{a[1]} and {b[1]} are {(b[0] - a[0]) * 1000:.0f} ms apart: too close to be two, too far to be one.")
    for n in notes:
        print("note    " + n)
    print("Now listen to it: on headphones, on a phone, and once very quietly.")


if __name__ == "__main__":
    main()
