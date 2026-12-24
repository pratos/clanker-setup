---
name: walkthrough-film
description: Make a narrated product walkthrough film from real use of the product, starting with a grill-me interview that pins down the viewer, the true origin story, the proof and what must stay private. Writes the script, records one local Caramel-2 voice, builds and renders with HyperFrames, and checks the finished file. Use for a feature tour, sales or demo video, agency or client pitch film, "walk through my threads", "script and video for X", or "grill me about the video". Also rehearses the pitch afterwards by playing a hard buyer.
---

# Walkthrough film

A walkthrough film shows one kind of viewer how real work gets done, starting easy and getting harder. The script decides whether it works, and the script depends on facts only the person has. So interview first, then build.

Read the `hyperframes` skill before building scenes. It owns the render contract; this skill owns the interview, the script and the voice-timed builder.

## Pick the mode

| The person says | Do |
|---|---|
| "Make a video about X" | Full grill, then build |
| "Quick", or gives a detailed brief | The four must-ask questions, then build |
| "Just make it", "don't ask" | No questions. Write the brief yourself, mark every guess, and list the guesses in the final message |
| "Grill me about the script" | Grill the draft (`references/grill.md`, part 2), no build |
| "Rehearse", "play the client" | Buyer rehearsal (`references/grill.md`, part 3), no build |

## 1. Look before asking

Read the product, its docs and the real examples the person pointed at. Never ask what you can look up. Collect candidate examples with what each one proves and who it exposes.

Check each feature is wired up before the film claims it. A finished-looking screen can be a design mock: find the route or the data behind it, and note anything nobody has used yet.

When reading a signed-in browser, use your own tab and change nothing. If the person denies a tool or page script, do without it: take plain screenshots and cover names locally.

## 2. Grill

Follow `references/grill.md`, part 1. One question at a time, each with your recommended answer, and push on vague replies. Stop when the brief has no blanks.

Write `BRIEF.md` in the project folder:

- **Viewer**, what they believe now, and what they do the day after watching
- **Origin story** in the person's own words
- **Steps**, easiest first: feature, real example, what it proves
- **Claims**: each claim, its evidence, and `confirmed`, `seen` or `guess`
- **Never show**: names, deals, numbers, topics. Put the exact words in `never.txt`, one per line, for the final check
- **Look**, length, language, where it will be played, and the closing ask

Show the brief and get a yes before recording. Recording is the slow step, so a wrong brief costs most after it.

## 3. Write the script

Edit `lines.py`. The order that works:

1. A pain the viewer had this week. No product yet
2. Why it was built, in the person's words
3. One step per feature, each slightly harder than the last, each a real example
4. The worry about control answered early, before the big claims
5. One honest limit, shown plainly
6. The same steps in the viewer's own job
7. One small thing to do first

Rules for the lines:

- Words a busy person says aloud. One idea a sentence, about 8 to 25 words a line
- Say what it did, not what it "enables". No claim without a row in the brief
- Spell out awkward numbers and names the way they sound, and map them back in `SPOKEN`
- The screen shows the thing while the voice says why it matters. Don't print the narration

Then grill the draft yourself with part 2 and fix what fails.

## 4. Build

`SKILL` is the folder this file is in, whichever agent loaded it. Nothing below depends on where that is.

```sh
bash $SKILL/scripts/doctor.sh               # what this machine has and lacks; read it before promising a voice
bash $SKILL/scripts/new.sh videos/NAME      # copies the starter; refuses a folder that already has one
cd videos/NAME
python3 film.py                             # works before any voice exists, with estimated timing
bash snap.sh 0.9                            # one frame late in every line, on readable sheets
${CARAMEL:-~/personal/nyi/caramel-2}/.venv/bin/python voice.py    # in the background; safe to rerun
python3 film.py && bash snap.sh 1.0         # real timing
```

Put the film folder outside the product's repo, or in a folder its `.gitignore` covers: captures and renders are large.

- `lines.py` holds the narration, `film.py` the scenes, and `filmkit.py` the engine. Edit the first two
- Scenes are HTML with cues on spoken words: `data-in="a3@sources-0.2:rise"` enters 0.2 s before the word "sources" in line `a3`. `references/cues.md` lists them all
- Lay out every scene on estimated timing while the voice records
- Give the film one recurring device of its own that grows as the story does. Choose it for this subject, not from the last film
- Take captures in the browser the person names, signed in the way they say, at twice the screen's pixels so a zoom stays sharp. One tall capture of a page that shows every step beats five small ones
- Look at every capture on one contact sheet before writing a line about it. A press that missed leaves a capture of the wrong screen
- Cover names in captures with `mask.py`: solid paint, never blur, then look at the result at full size
- Label invented examples as examples, and say in the narration if screens were redrawn

Look at every sheet. Common faults: two states on screen at once, text crossing a pill, squashed table rows, a clip cropped through its words, or a panel with nothing in its lower half.

## 5. Check and render

```sh
bash hf.sh check --json > check.json                   # hf.sh finds the HyperFrames skill for this agent
bash hf.sh render --output renders/NAME.mp4 --fps 30   # run in the background
python3 verify.py renders/NAME.mp4
```

Fix every error, and each "unread" or "dead stretch" warning you can see in the frames. `verify.py` checks the rendered file: size, loudness, a transcript against the script, words from `never.txt`, and a sheet of every cut. It cannot read names inside pictures, so look at each capture yourself.

## 6. Hand over

Give the film, `SCRIPT.md` and captions, then:

- what was checked, and that nobody has watched it in real time if that is so
- every claim still marked `guess`, quoted, for the person to confirm
- what was left out to protect someone, described without repeating the private detail
- what is real, redrawn or invented on screen
- an offer to rehearse the pitch (part 3)

Don't publish, commit, or pay for generated media unless asked.

## In each agent

The steps are the same everywhere. These are the differences.

| | Asking the grill questions | Long steps (voice, render) | Looking at sheets and captures |
|---|---|---|---|
| Claude Code | The question tool, one question a call, recommended answer first | A background command; carry on laying out scenes | Read the PNG |
| Codex | Plain chat, options lettered so "b" is an answer | `nohup … > voice.log 2>&1 &`, then read the log | View the image file |
| Pi | Plain chat, or its question extension if loaded | A background shell, or a herdr-core pane | Read the PNG |
| Antigravity (agy) | Plain chat. In print mode nobody can answer: take "just make it" mode and list every guess | Run in the foreground with a long timeout | View the image file |

If the agent cannot see pictures, say so in the hand-over and name the sheets the person must look at. Never report a frame as checked that was not seen.

## For Ósanwë

- The characters, font and six-step look are in `videos/osanwe-agency-walkthrough` of the osanwe repo. Reuse the characters; give a new film a new device
- No model, vendor or infrastructure names on screen or in the voice
- Write the name as `Oh-sahn-way` in `lines.py`; the starter already maps it back
