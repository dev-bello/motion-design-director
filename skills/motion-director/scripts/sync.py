"""sync.py <work/ID> - compare hard cuts (cuts.txt) with spoken word onsets (words.csv from whisper -ml 1 -ocsv).
Reports median |offset|, share within 100 ms, a chance baseline, and how many cuts sit on clause-opening words."""
import csv, sys, statistics as st, random
d = sys.argv[1]
w = [(int(r['start'])/1000, r['text'].strip()) for r in csv.DictReader(open(f"{d}/words.csv")) if r['text'].strip()]
cuts = [float(l.split()[0]) for l in open(f"{d}/cuts.txt") if l.strip()]
cuts = [c for c in cuts if w[0][0] - 0.5 <= c <= w[-1][0] + 0.5]   # only cuts during speech
if len(cuts) < 3 or len(w) < 10: sys.exit(f"{d}: too few cuts ({len(cuts)}) or words ({len(w)})")
starts = [t for t, _ in w]
OPENERS = {"and","but","then","so","when","until","that's","now","because","which","or","if","this","it's","you","we","the","what","why","how"}
def near(c): return min(w, key=lambda x: abs(x[0]-c))
offs = [abs(c - near(c)[0]) for c in cuts]
# clause-start = word follows punctuation in the previous word, or is a common opener
prev_punct = {w[i][0] for i in range(1, len(w)) if w[i-1][1][-1:] in ".,?!;:"}
clause = sum(1 for c in cuts if near(c)[0] in prev_punct or near(c)[1].lower().strip(".,?!") in OPENERS)
random.seed(1)
base = [abs(t - near(t)[0]) for t in (random.uniform(starts[0], starts[-1]) for _ in range(2000))]
print(f"{d.split('/')[-1]}: cuts={len(cuts)} median|off|={1000*st.median(offs):.0f}ms within100={sum(o<=.1 for o in offs)}/{len(cuts)} "
      f"chance_median={1000*st.median(base):.0f}ms chance_within100={100*sum(b<=.1 for b in base)/len(base):.0f}% clause_starts={clause}/{len(cuts)}")
