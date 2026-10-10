# Workflow: analyse a motion reference

Scripts are in this skill's `scripts/` folder (ffmpeg + plain Python). `track.py` also needs OpenCV + numpy. Install them in a virtual environment (`python3 -m venv .venv && .venv/bin/pip install opencv-python-headless numpy`) and run it with `.venv/bin/python`.
Download links with `yt-dlp` into their own folder first. Transcribe voiceover with `scripts/transcribe.sh` (needs whisper-cli + a local model).

1. **First pass:** `scripts/analyze.sh <video> work/<ID> 4` (run from a working folder; outputs go to `work/<ID>/`)
   - Writes `probe.txt`, `cuts.txt` (hard cuts), `motion.csv` (per-frame motion energy), `audio.csv` (loudness every ~33 ms) and `sheet_XX.jpg` (6×5 contact sheets at 4 fps, row-major).
2. **Read every contact sheet** before concluding anything. Write the beat structure as a time table.
3. **Measure movements:** `python3 -I scripts/bursts.py work/<ID>/motion.csv <fps>`
   - `pos` is where the speed peaks inside a movement:
     - < 0.3 means a fast start with a long settle (ease-out)
     - around 0.5 means eased on both ends (ease-in-out)
     - > 0.7 means a build into an impact (ease-in)
   - Energy mixes speed with the size of what moves, so always confirm on frames.
4. **Frame-check key moments:** `scripts/strip.sh <video> <start> <end> work/<ID>/d_<name>.jpg <cols> [crop]`
   - This gives every native frame. Count frames for durations and staggers, and look at the overlap between elements.
4b. **Track one element to get its real curve:** `track.py <video> <start> <end> <x> <y> <w> <h> --ref=end`
   - The box is taken from the frame where the element is settled.
   - It reports a best-fit cubic-bezier, the closest named curve, the peak position and any overshoot.
   - Limits:
     - translation only (rotating or scaling elements fail)
     - exact bezier values are only valid when the whole move is on screen; partial moves give the family, not the values
     - split multi-phase moves into separate windows (L08's rise and sink)
   - **Never claim a reference's easing from `bursts.py` alone.** Energy merges overlapping moves.
5. **Sound:** `python3 -I scripts/onsets.py work/<ID>/audio.csv 6`
   - Compare hit times with movement starts.
   - When hits are denser than ~1 per 0.4 s, chance alignment is high, so don't claim sync without a sparse hit to test.
   - For voiceover: run `transcribe.sh`, then `sync.py work/<ID>`. It reports the cut→word offset against a chance baseline and the number of clause starts.
6b. **Provenance:** check the last 6 s for a studio logo or credit. References from one studio count as one source.
6. **Write `knowledge/refs/<ID>.md`** using the L01 record as the template: structure, characteristics, timing table, sound, 2–3 reverse-engineering breakdowns, principles, limits, critique. Tag every claim [O]/[M]/[I]/[H].
7. **Update `principles.md`:** merge with existing principles (raise their support level), add counterexamples, and only add new IDs for genuinely new ideas.
8. **Keep a research log** (which refs are analysed, what's still open).
