#!/usr/bin/env python3
"""words.py: when does each word of a recording begin? Also writes captions.

  python3 -I words.py voice.wav --script script.txt      word times for your exact words
  python3 -I words.py voice.wav                          hears the words itself (needs whisper.cpp and a model)
  python3 -I words.py film.mp4 --script s.txt --cuts     also: do the cuts follow the words?

  --out DIR      where words.json and captions.srt go (default: next to the recording)
  --model FILE   whisper.cpp model file (or set WHISPER_MODEL)
  --lang en      language of the recording. auto: find out
  --tall         captions for tall video (shorter lines)

words.json is a list of {"word", "at", "until"} in seconds, the same shape as speak() in kit/motion.js,
so a film can start with the estimate and switch to the real thing without other changes.

With only a script, the times are an ESTIMATE: the pauses are found in the sound, and the words between two
pauses are spread by their length. Good enough to animate words in clusters. For exact lip or beat work, use a model.
"""
import csv
import json
import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filmlib as fl

HZ = 100


def voiced(path):
    """Stretches of speech as [(start, end)], in seconds."""
    a = fl.samples(path, 16000, "highpass=f=90")
    if not a:
        sys.exit("There is no sound in this file.")
    db = fl.smooth(fl.envelope(a, 16000, HZ), 3)          # loudness in dB, a hundred times a second
    low, high = fl.quantile(db, 0.08), fl.quantile(db, 0.92)
    if high < -55:
        sys.exit("This recording is almost silent.")
    line = max(low + 0.3 * (high - low), high - 32)
    out, start = [], None
    for i, v in enumerate(db + [-120.0]):
        if v > line and start is None:
            start = i
        elif v <= line and start is not None:
            out.append([start / HZ, i / HZ])
            start = None
    joined = []
    for s, e in out:
        if joined and s - joined[-1][1] < 0.13:
            joined[-1][1] = e
        elif e - s >= 0.05:
            joined.append([s, e])
    return joined


def weight(word):
    """How long a word takes to say, roughly: its syllables, plus a bit for every word."""
    w = re.sub(r"[^\w]", "", word.lower())
    if w.isdigit():
        return 0.5 + 1.7 * len(w)
    return 0.55 + max(1, len(re.findall(r"[aeiouyàáâäèéêëìíîïòóôöùúûüɨəɛɔ]+", w))) + 0.05 * len(w)


def estimate(path, script):
    words = script.split()
    if not words:
        sys.exit("The script is empty.")
    parts = voiced(path)
    n, m = len(words), len(parts)
    if m > n:                                            # more pauses than words: join across the shortest ones
        while len(parts) > n:
            i = min(range(1, len(parts)), key=lambda k: parts[k][0] - parts[k - 1][1])
            parts[i - 1][1] = parts[i][1]
            del parts[i]
        m = len(parts)
    w = [weight(x) for x in words]
    cum = [0.0]
    for x in w:
        cum.append(cum[-1] + x)
    talk = sum(e - s for s, e in parts)
    rate = talk / cum[-1]                                # seconds for one unit of weight
    stop = [bool(re.search(r"[.!?:;,…]['’”\")]*$", x)) or x in ("-", "–", "—") for x in words]
    # best place to cut the words into m groups: each group must fit its stretch, and pauses belong after punctuation
    INF, band = 1e18, max(12, n // max(1, m) * 3)
    best = {0: (0.0, None)}
    trail = []
    heard = 0.0
    for j, (s, e) in enumerate(parts):
        heard += e - s
        middle = next((i for i, c in enumerate(cum) if c * rate >= heard), n)
        nxt = {}
        ends = [n] if j == m - 1 else range(max(j + 1, middle - band), min(n - (m - 1 - j), middle + band) + 1)
        gap = parts[j + 1][0] - e if j < m - 1 else 0
        for i in ends:
            for k, (cost, _) in best.items():
                if k >= i:
                    continue
                want = (cum[i] - cum[k]) * rate
                c = cost + ((want - (e - s)) ** 2) / (0.06 + 0.12 * (e - s)) + (0 if i == n or stop[i - 1] else 0.25 + min(gap, 0.6))
                if c < nxt.get(i, (INF, None))[0]:
                    nxt[i] = (c, k)
        if not nxt:
            sys.exit("The script does not fit this recording. Is it the right text?")
        trail.append(nxt)
        best = nxt
    cuts = [n]
    for nxt in reversed(trail):
        cuts.append(nxt[cuts[-1]][1])
    cuts.reverse()
    out = []
    for j, (s, e) in enumerate(parts):
        a, b = cuts[j], cuts[j + 1]
        unit = (e - s) / (cum[b] - cum[a])
        for i in range(a, b):
            out.append({"word": words[i], "at": round(s + (cum[i] - cum[a]) * unit, 3), "until": round(s + (cum[i + 1] - cum[a]) * unit, 3)})
    pace = n / max(0.1, parts[-1][1] - parts[0][0])
    return out, pace


def listen(path, model, lang):
    tool = shutil.which("whisper-cli") or shutil.which("whisper-cpp")
    model = model or os.environ.get("WHISPER_MODEL") or ""
    if not model:
        home = os.path.expanduser("~/.whisper-models")
        found = sorted(f for f in (os.listdir(home) if os.path.isdir(home) else []) if f.endswith(".bin"))
        model = os.path.join(home, found[-1]) if found else ""
    if not tool or not os.path.isfile(model):
        sys.exit("To hear the words by itself this needs whisper.cpp and a model file:\n"
                 "  Mac: brew install whisper-cpp   (the program)\n"
                 "  a model from https://huggingface.co/ggerganov/whisper.cpp, for example ggml-base.en.bin (about 150 MB), then --model FILE\n"
                 "Everything runs on this computer. Without it, give the text: --script script.txt")
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "a.wav")
        fl.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", path, "-vn", "-ac", "1", "-ar", "16000", wav])
        r = fl.run([tool, "-m", model, "-f", wav, "-l", lang, "-ml", "1", "-sow", "-ocsv", "-of", os.path.join(d, "w"), "-np"], text=True)
        name = os.path.join(d, "w.csv")
        if not os.path.isfile(name):
            sys.exit("whisper.cpp could not read this recording.\n" + (r.stderr or "")[-400:])
        with open(name, newline="", encoding="utf-8", errors="replace") as f:
            rows = [(int(x["start"]) / 1000, int(x["end"]) / 1000, x["text"].strip()) for x in csv.DictReader(f)]
    out = []
    for s, e, t in rows:
        if not t or t[0] in "[(":
            continue
        if out and not re.search(r"\w", t):              # lone punctuation belongs to the word before it
            out[-1]["word"] += t
        else:
            out.append({"word": t, "at": round(s, 3), "until": round(e, 3)})
    if not out:
        sys.exit("No words were heard.")
    return out


def lines(words, wide):
    """Captions of one or two lines: they break where the sentence breathes."""
    room, groups, cur = wide * 2, [], []
    for i, w in enumerate(words):
        cur.append(w)
        text = " ".join(x["word"] for x in cur)
        after = words[i + 1] if i + 1 < len(words) else None
        end = re.search(r"[.!?…]['’”\")]*$", w["word"])
        soft = re.search(r"[,:;–—-]$", w["word"])
        pause = after and after["at"] - w["until"] > 0.35
        full = after and len(text) + 1 + len(after["word"]) > room
        if not after or full or (end and len(text) > 12) or (len(text) > room * 0.55 and (soft or pause)) or (pause and after["at"] - w["until"] > 0.9):
            groups.append(cur)
            cur = []
    out = []
    for i, g in enumerate(groups):
        text = " ".join(x["word"] for x in g)
        limit = groups[i + 1][0]["at"] - 0.08 if i + 1 < len(groups) else g[-1]["until"] + 1.5
        end = min(limit, max(g[-1]["until"] + 0.25, g[0]["at"] + max(5 / 6, len(text) / 20)))
        if len(text) > wide:                             # two lines, about equal, never ending on a small word
            spots = [k for k, ch in enumerate(text) if ch == " " and k <= wide and len(text) - k - 1 <= wide]
            small = {"a", "an", "the", "of", "to", "in", "on", "and", "or", "for", "with", "is", "my", "your"}
            if spots:
                k = min(spots, key=lambda q: abs(q - len(text) / 2) + (9 if text[:q].split()[-1].lower() in small else 0) - (7 if text[q - 1] in ",;:." else 0))
                text = text[:k] + "\n" + text[k + 1:]
        out.append((g[0]["at"], end, text))
    return out


def srt(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def follow(path, words):
    """Do the cuts of a film sit on word beginnings more than luck would put them there?"""
    import pulse
    cuts = pulse.measure(path)[0]["cuts"]
    at = [w["at"] for w in words]
    cuts = [c for c in cuts if at[0] - 0.5 <= c <= at[-1] + 0.5]
    if len(cuts) < 5:
        return f"{len(cuts)} cuts while someone speaks: too few to say anything."
    near = sum(min(abs(c - a) for a in at) <= 0.1 for c in cuts)
    grid = [at[0] + (at[-1] - at[0]) * i / 2000 for i in range(2001)]
    luck = sum(min(abs(g - a) for a in at) <= 0.1 for g in grid) / len(grid)
    p = fl.binom_tail(near, len(cuts), luck)
    return f"{near} of {len(cuts)} cuts within 0.1 s of a word beginning; luck would give {luck * len(cuts):.0f}. " + ("The cuts follow the words." if p < 0.02 else "No sign that the cuts follow the words.")


def main():
    args, opt = [], {}
    rest = sys.argv[1:]
    while rest:
        x = rest.pop(0)
        if x in ("--tall", "--cuts", "--help", "-h"):
            opt[x.strip("-")] = True
        elif x.startswith("--"):
            opt[x[2:]] = rest.pop(0) if rest else sys.exit(f"{x} needs a value")
        else:
            args.append(x)
    if not args or "help" in opt or "h" in opt:
        print(__doc__.strip())
        return
    fl.need("ffmpeg", "ffprobe")
    path = args[0]
    if not os.path.isfile(path):
        sys.exit(f"No such file: {path}")
    out = opt.get("out") or os.path.dirname(os.path.abspath(path))
    os.makedirs(out, exist_ok=True)
    if "script" in opt:
        with open(opt["script"], encoding="utf-8") as f:
            words, pace = estimate(path, f.read())
        how = "estimated from the pauses and your script"
    else:
        words = listen(path, opt.get("model"), opt.get("lang", "auto"))
        pace = len(words) / max(0.1, words[-1]["until"] - words[0]["at"])
        how = "heard by whisper.cpp"
    with open(os.path.join(out, "words.json"), "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=0)
    caps = lines(words, 24 if "tall" in opt else 42)
    with open(os.path.join(out, "captions.srt"), "w", encoding="utf-8") as f:
        f.write("\n".join(f"{i + 1}\n{srt(a)} --> {srt(b)}\n{t}\n" for i, (a, b, t) in enumerate(caps)))
    print(f"{len(words)} words, {how}. {pace:.1f} words a second" + (" (brisk; 2.3 to 2.7 is comfortable)" if pace > 3 else "") + ".")
    holes = [(a["until"], b["at"]) for a, b in zip(words, words[1:]) if b["at"] - a["until"] > 0.3 and not re.search(r"[.!?…]['’”\")]*$", a["word"])]
    if holes:
        print("Silence longer than 0.3 s inside a sentence at " + ", ".join(fl.clock(a) for a, _ in holes[:6]) + ". Meant, or a hole?")
    if "cuts" in opt:
        print(follow(path, words))
    fast = [fl.clock(a) for a, b, t in caps if len(t) / max(0.1, b - a) > 20.5]
    print(f"{len(caps)} captions" + (f", {len(fast)} of them faster than 20 characters a second (first at {fast[0]}): say less there" if fast else ", all readable") + ".")
    print(f"Written: {os.path.join(out, 'words.json')} and captions.srt. Read the captions once: a program wrote them.")


if __name__ == "__main__":
    main()
