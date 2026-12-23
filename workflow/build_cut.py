"""build_cut.py: the cut builder from the video "Claude edits inside DaVinci Resolve".

This is the script Claude wrote and ran through Resolve's built-in MCP server (the run_script tool)
on Dec 22, 2026, in DaVinci Resolve Studio 21.2.2. It is here so you can see what a real cut looks like.
You do not run this file yourself. You ask Claude with prompt 2 in PROMPTS.md and it writes one like it.

What it does
  1. Reads the clip's Resolve transcript (every word has a start and an end time).
  2. Takes the word ranges Claude chose to keep (PLAN). The word numbers below belong to my recording.
     Yours will be different.
  3. Joins words into spans, cuts any pause longer than MAX_GAP_FRAMES, and leaves a few frames
     of padding on each side so no word is clipped.
  4. Builds a NEW timeline for each cut. The original clip and the raw timeline are never changed.
  5. Returns a report: cuts, seconds kept, and the text of what was kept.

Two things worth copying
  - A 'start' override. Resolve's transcript sometimes glues dead air to a word (my word "So" was
    11.8 seconds long). Claude checked the audio level and set the real start by hand.
  - A ('time', start, end) part. One retake was missing from the transcript, so that span was picked
    from the audio itself. That is how the "12 hours" line stayed in the cut.

Result on my 6:16 recording in that first run: intro 1:25 (13 cuts), outro 0:50 (5 cuts).

Note. This file is from my first run. In that run the audio level behind the 'start' overrides was measured
with a separate audio tool, outside Resolve. The numbers in the video come from a second run, where a new
Claude chat with only Resolve's built-in tools wrote its own script from the prompts in PROMPTS.md:
intro 1:29 (14 pieces), outro 0:50 (5 pieces plus a cover shot).
"""
# Parameters
CLIP_NAME = 'Intro outro Low ticket Funnel Video.mp4'
FPS = 60
MAX_GAP_FRAMES = 24      # 0.4 s: pauses longer than this are cut out
PAD_HEAD = 4             # frames kept before a span
PAD_TAIL = 6             # frames kept after a span
# Each part: ('words', first, last) inclusive word numbers, with optional start/end override in seconds,
# or ('time', startSec, endSec) for a span picked from the audio itself.
PLAN = {
    '01 Intro - Claude cut': [
        ('words', 106, 127, {'start': 51.84}), ('words', 129, 131), ('words', 137, 146),
        ('words', 154, 170, {'start': 99.16}), ('words', 172, 196),
        ('time', 131.80, 137.59),
        ('words', 257, 262, {'start': 159.52}),
        ('words', 264, 290), ('words', 292, 304),
        ('words', 348, 385, {'start': 223.95}),
        ('words', 387, 409), ('words', 445, 468), ('words', 470, 473),
    ],
    '02 Outro - Claude cut': [
        ('words', 494, 510), ('words', 511, 539), ('words', 566, 608), ('words', 609, 625), ('words', 630, 642),
        ('words', 649, 655), ('words', 657, 670),
    ],
}
BUILD_RAW = True   # also make '00 Raw recording' with the untouched clip

import time
t_begin = time.time()
project = resolve.GetProjectManager().GetCurrentProject()
pool = project.GetMediaPool()
clip = [c for c in pool.GetRootFolder().GetClipList() if c.GetName() == CLIP_NAME][0]
tr = clip.GetTranscription()
assert tr, 'no transcription'
source_frames = int(clip.GetClipProperty('Frames'))

def F(tc):
    h, m, s, f = (int(x) for x in tc.replace(';', ':').split(':'))
    return ((h * 60 + m) * 60 + s) * FPS + f

words = []
for seg in tr['segments']:
    for w in seg['words']:
        words.append((w['text'].strip(), F(w['start']), F(w['end'])))

existing = {project.GetTimelineByIndex(i).GetName() for i in range(1, project.GetTimelineCount() + 1)}
report, long_words = {}, []

if BUILD_RAW and '00 Raw recording' not in existing:
    raw = pool.CreateEmptyTimeline('00 Raw recording')
    assert raw and project.SetCurrentTimeline(raw)
    assert pool.AppendToTimeline([{'mediaPoolItem': clip}])
    report['00 Raw recording'] = {'seconds': round((raw.GetEndFrame() - raw.GetStartFrame()) / FPS, 2)}

REPLACE = True   # rebuild a timeline this script made earlier under the same name
for name, parts in PLAN.items():
    if name in existing:
        assert REPLACE, f'{name} exists'
        old = [project.GetTimelineByIndex(i) for i in range(1, project.GetTimelineCount() + 1)]
        assert pool.DeleteTimelines([t for t in old if t.GetName() == name]), f'could not delete {name}'
    spans, text = [], []
    for part in parts:
        if part[0] == 'time':
            spans.append([round(part[1] * FPS), round(part[2] * FPS)])
            text.append('[time span]')
            continue
        first, last = part[1], part[2]
        opt = part[3] if len(part) > 3 else {}
        cur = []
        for i in range(first, last + 1):
            t, s, e = words[i]
            if t == '(...)':
                continue
            if e - s > 1.2 * FPS:
                long_words.append((i, t, round((e - s) / FPS, 2)))
            if i == first and 'start' in opt:
                s = round(opt['start'] * FPS) + PAD_HEAD   # pad is taken off again below
            text.append(t)
            if cur and s - cur[-1][1] <= MAX_GAP_FRAMES:
                cur[-1][1] = max(cur[-1][1], e)
            else:
                cur.append([s, e])
        spans += [[max(0, s - PAD_HEAD), min(source_frames, e + PAD_TAIL)] for s, e in cur]
    # Parts that sit next to each other in the source are one continuous piece: merge them so no audio repeats
    merged = []
    for s, e in spans:
        if merged and 0 <= s - merged[-1][1] <= MAX_GAP_FRAMES or (merged and merged[-1][0] <= s < merged[-1][1]):
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    spans = [s for s in merged if s[1] - s[0] >= 4]
    tl = pool.CreateEmptyTimeline(name)
    assert tl and project.SetCurrentTimeline(tl)
    items = pool.AppendToTimeline([{'mediaPoolItem': clip, 'startFrame': s, 'endFrame': e} for s, e in spans])
    assert len(items) == len(spans), f'appended {len(items)} of {len(spans)}'
    kept = sum(e - s for s, e in spans)
    report[name] = {'cuts': len(spans), 'seconds': round(kept / FPS, 2), 'timeline_seconds': round((tl.GetEndFrame() - tl.GetStartFrame()) / FPS, 2),
                    'id': tl.GetUniqueId(), 'text': ' '.join(text), 'spans_s': [[round(s / FPS, 2), round(e / FPS, 2)] for s, e in spans]}

result = {'report': report, 'long_words': long_words, 'source_seconds': round(source_frames / FPS, 2), 't_begin': t_begin, 't_end': time.time()}
