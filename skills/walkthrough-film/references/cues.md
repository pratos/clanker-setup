# Cues

A cue is `LINE`, `LINE@words` or `start`, with an optional offset in seconds: `a3`, `a3@sources`, `a3@the_sources-0.2`, `start+0.1`. Use `_` for a space. The builder stops if the words aren't in the line.

| Attribute | Does |
|---|---|
| `data-in="CUE:EFFECT"` | Enters. `pop rise left right drop blur wipe grow big lit line fade0` |
| `data-out="CUE:EFFECT"` | Leaves just before the cue. `fade left up shrink dim` |
| `data-fall="CUE" data-r="24"` | Falls off the bottom, turning by `r` degrees |
| `data-spin="CUE"` | Turns twice, for clock hands |
| `class="ch"` | A character or object that tilts now and then, so a held frame stays alive |

`{a3}` and `{a3d}` in a scene become line `a3`'s start and length inside that scene, for `<video data-start="{a3}" data-duration="{a3d}" data-hf-media-start-basis="local" muted playsinline>`. Give every video an `id`.

`film.shot("watch.png", [["b2",0,0,1520],["b2@three",800,60,560]])` shows a capture from `assets/screens` and moves to each `[cue, x, y, width]`, in the capture's CSS pixels. Captures are read as 2x unless you pass `scale=1`.

**States.** Wrap what shares the screen in `<div class="state" data-out="NEXT:up">`. A state's elements start hidden only if they have `data-in`, so give each of them one, or put a `fade0` on the state.

**Rests.** `HOLD={"a3": .8}` adds time after a line for the viewer to read. Use it when `check` reports unread text.

**Custom moves.** Pass `fx={"hop": fn}` to `Film`. `data-hop="VALUE"` calls `fn(id, VALUE, at)`, where `at(cue)` gives seconds in the scene, and it returns a list of GSAP lines. Use `fromTo` when an element can be visible before its move.

**Don't** put a CSS `transform` on an element that also has a cue. The animation replaces it.
