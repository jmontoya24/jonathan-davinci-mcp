# The prompts from the video

These are the prompts I use with Claude Desktop connected to DaVinci Resolve Studio.
Copy them, change the names to match your files, and send them one at a time.

Tested on DaVinci Resolve Studio 21.2.2 on a Mac, December 22, 2026, through Resolve's built-in MCP server.

## Before you edit: test the connection

```
What project and timelines are open in DaVinci Resolve right now? Don't change anything.
```

If Claude answers with your real project name, you are connected. If the answer is vague, check three things:
Resolve is open, it is the Studio edition, and Claude was fully quit and reopened after the install.

## Prompt 1: make a clean project

```
Create a new project called Low Ticket Funnel Intro. 4K, 60 frames a second.
Then import my raw intro from my Downloads folder and put it on a timeline.
```

Use a new project. Claude does not need to open the projects you already have.

## Prompt 2: pick the best takes

```
Transcribe this clip. Find every retake. Keep the best complete take of each line.
Cut the notes to my editor and the dead air. Keep every number I say.
Show me the cut list before you build anything.
```

Read the cut list. When it looks right, say "build it as a new timeline".

## Prompt 3: take the dead air out of a long recording

```
Remove every pause longer than one second. Do not touch the words.
Build it as a new timeline and tell me the length before and after.
```

## Prompt 4: make the vertical Reel

```
Build a vertical Reel from the intro, under 35 seconds. Start on the strongest line.
Keep my face centered. Add captions.
```

## Prompt 5: export

```
Export all three with quick export into one folder. Name each file after its timeline.
```

## Search your own footage

Once a clip is transcribed, you can ask where you said something.

```
Where do I talk about Facebook ads? Give me the timecodes.
```

## Three more to try

```
Build a 60 second highlight reel from this interview. Pick the best lines from the transcript.
```

```
Sort my clips into a bin for each camera.
```

```
Render this timeline as a master file and a YouTube file at the same time.
```

## How to prompt it

"Edit my video" gets you a mess. Do this instead.

1. Name the exact clip or timeline.
2. Say what to keep.
3. Say what it is not allowed to change.
4. Ask for the cut list first.
5. Ask it to report the numbers: length before, length after, number of cuts.

If the numbers look strange, you caught the problem before you watched a frame.

## What I got from one recording

| Step | Before | After |
| --- | --- | --- |
| Raw intro and outro recording | 6:16 | Intro 1:25 (13 cuts) and outro 0:50 (5 cuts) |
| Transcribing the 6:16 clip | | 21 seconds |
| Main recording, pauses over one second removed | 22:04 | 18:00 (85 pieces, 4:04 removed) |
| Transcribing the 22:04 clip | | 90 seconds |
| Vertical Reel, 1080 x 1920 | | 32 seconds, 27 captions |
| Blank project to three exported files | | about 6 minutes 20 seconds |

Your times depend on your computer and your footage.

## The mistake it made

The first intro cut opened with 12 seconds of me staring at the camera.
Resolve's transcript said the word "So" lasted 11.8 seconds. It was dead air attached to a word.
Claude found it by checking the audio level, moved the start point, and rebuilt the timeline.

That is why rule 4 and rule 5 in [RULES.md](RULES.md) exist. The script behind the cut is in [build_cut.py](build_cut.py).
