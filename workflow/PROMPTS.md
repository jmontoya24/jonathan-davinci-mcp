# The prompts from the video

These are the exact messages from the video "Claude edits my videos inside DaVinci Resolve".
Copy them, change the project and file names to match yours, and send them one at a time.
Wait until Claude has completely finished before you send the next one.

Tested on DaVinci Resolve Studio 21.2.2 on a Mac, December 22 and 23, 2026, through Resolve's built-in MCP server.
For the video, these nine messages went to a new Claude chat that had only Resolve's tools and had never seen my footage.

## Message 1: test the connection

```
What project and timelines are open in DaVinci Resolve right now? Don't change anything.
```

If Claude answers with your real project name, you are connected. If the answer is vague, check three things:
Resolve is open, it is the Studio edition, and Claude was fully quit and reopened after the install.

## Message 2: the five rules

```
Rules for every edit in this chat:
1. Never touch the original. Every version is a new timeline. Never delete or overwrite a clip or a timeline I made.
2. Show me the cut list before you build. Tell me what is going and why.
3. Keep every number I say: prices, dates, results. If a retake drops one, tell me.
4. Check your own work. Transcribe the finished cut and read it back. Tell me if any join does not read like a clean sentence.
5. Stop when the cut is built. I watch it before anything is exported or posted.
```

## Message 3 (prompt 1): a clean project

```
Create a new project called Funnel Intro AI Cut. 4K, 60 frames a second. Import the file "YOUR FILE NAME.mp4" from my Downloads folder and put it on a timeline.
```

Use a new project. Claude does not need to open the projects you already have.

## Message 4 (prompt 2): pick the best takes

```
This clip is me recording the intro and the outro for a video. It has retakes, notes to my editor and dead air. Transcribe it. Find every retake and keep the best complete take of each line. Cut the notes to my editor and the dead air. Keep every number I say. Watch for silence hiding inside a word: if one word runs longer than a second and a half, the extra is dead air, so cut it. Show me the cut list before you build anything.
```

Read the cut list before you answer. Mine came back with two things I did not expect: a retake that dropped a number, and a line where my camera went black.

## Message 5: build it

```
Build it. Make the intro one new timeline and the outro another new timeline. Leave the original timeline alone. Tell me the length before and after, and how many cuts you made.
```

## Message 6 (prompt 3): take the pauses out of a long recording

```
Now import "YOUR LONG VIDEO.mp4" from the same Downloads folder and put it on its own timeline. Remove every pause longer than one second. Do not touch the words. Build it as a new timeline and tell me the length before and after.
```

It does what you say. Because I said "do not touch the words", it left the retakes and a note to my editor in, and told me so.

## Message 7: search your own footage

```
Where do I talk about Facebook ads in that long video? Give me the timecodes.
```

## Message 8 (prompt 4): the vertical Reel

```
Go back to the intro cut. Build a vertical Reel from it, 1080 by 1920, under 35 seconds. Start on the strongest line. Keep my face centered and fill the frame. Add captions.
```

## Message 9 (prompt 5): export

```
Export the intro, the outro and the Reel to my Downloads folder. Name each file after its timeline. Tell me how long the export took.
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

## What I got, and how long Claude worked

| Message | Result | Time Claude worked |
| --- | --- | --- |
| 1 and 2: test and rules | It named my open project and repeated the rules | under 1 minute |
| 3: clean project | New 4K 60 fps project, clip imported, 6:16 raw timeline | about 1 minute |
| 4: cut list | Transcribing the 6:16 clip took 34 seconds. Cut list for my OK, nothing built | about 9 minutes |
| 5: build | Intro 1:29 (14 pieces) and outro 0:50 (5 pieces plus one cover shot). 3:57 removed in 20 sections | about 18 minutes |
| 6: long recording | 22:04 became 17:57. 97 pauses longer than one second removed (4:07). 98 pieces, picture and sound in sync | about 11 minutes |
| 7: search | Five places, with timecodes in both timelines | about 1 minute |
| 8: Reel | 1080 x 1920, 34 seconds, 5 pieces, 26 captions | about 10 minutes |
| 9: export | Three files in my Downloads folder. 2:40 of rendering | about 4 minutes |
| All nine | One recording became an intro, an outro and a Reel | about 55 minutes |

This is not instant. It is about an hour of Claude working while I did something else. I sent nine messages and never touched the timeline.
Your times depend on your computer and your footage.

## What it got wrong

**The first run.** The first time I ran this, the intro opened with 12 seconds of me staring at the camera.
Resolve's transcript said the word "So" lasted 11.8 seconds. It was dead air attached to a word.
In that run the problem was found by measuring the audio with a separate tool, outside Resolve.
That is why prompt 2 now has the line "Watch for silence hiding inside a word".

**The run in the video.** With that line in the prompt, Claude found four long words: "So" 11.8 s, "But" 3.5 s, "Now" 11.1 s and "All" 8.9 s.
In the cut list it told me it would cut the opening "So". When it built the cut it measured the sound, saw that the "So" is the first tenth of a second of the real line, kept it, and told me the cut list had been wrong.
I did not ask for that. Rule 4 did.

**What it left for me.** Claude cannot hear. It checked the transcript and the sound level, not how a join sounds.
It gave me three joins to listen to first. In the long recording it left about 50 seconds of sounds with no words, because they are not silence.

That is why rule 4 and rule 5 in [RULES.md](RULES.md) exist. An example of the kind of script Claude writes for a cut is in [build_cut.py](build_cut.py).
