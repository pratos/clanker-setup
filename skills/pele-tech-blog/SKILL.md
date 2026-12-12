---
name: pele-tech-blog
description: The primary explainer skill. Explain architecture, state machines, event streams, sequences, decisions between options and what an agent did as Mermaid figures drawn by Pele (obsidianmd/pele) and stepped by pele-animate (dkdev24/pele-animate), either as one standalone figure page built from a small spec (scripts/explain.mjs) or as a concise, eye-friendly editorial technical blog post with animated Mermaid diagrams and Distill-style interactive explainers in D3 or three.js. Use whenever an explanation would be a diagram, a wall of Markdown describing a system or a choice, or a question whose options the reader has to picture; and when turning deep research, architecture teardowns, postmortems, design languages or system designs into a readable page with calm mineral-paper / soft-charcoal styling. Other skills (create-plan, ddd-vocabulary, event-sourcing) build their figures with it.
---

# Pele Technical Blog (`pele-tech-blog`)

Turn dense technical research, architecture audits, or system proposals into a **concise, magazine-grade HTML technical blog** with step-by-step animated Mermaid diagrams (`pele` + `pele-animate`), Distill-style explainers the reader operates (D3, or three.js for real 3D), and calm, zero-eye-bleed typography.

---

## 0. One figure or a whole post

This skill is the explainer for everything: a single figure, a decision between options, or a full post. Pick the smallest one that answers the question.

| The reader asks | Build | With |
|---|---|---|
| How does this one thing work, move or happen? | One figure page | `scripts/explain.mjs` and a figure spec |
| Which of these options should we take? | One decision report | `scripts/explain.mjs` and a decision-report spec |
| What did we find, and what should we do about it? | A post | `templates/blog-shell.html` (sections 1 to 3 below) |
| A plan with phases | A plan page | the `create-plan` skill, which calls `explain.mjs` for its figures |

Do not build a figure for a single fact, a code snippet, or anything one sentence already says. A diagram with two boxes is prose in a costume.

### The figure spec

```json
{ "kind": "state-explorer",
  "question": "What happens to a private value?",
  "meta": { "builtBy": "Claude Code", "builtAt": "2026-12-11", "source": "docs/SPEC.md section 15" },
  "diagram": "stateDiagram-v2\n  [*] --> Asked: the bot asks\n  Asked --> Sealed: the person types it",
  "steps": [ { "caption": "The bot asks for a named value; the log records the question.", "focus": ["Asked"] },
             { "caption": "The device sends the value to the sealed store.", "focus": ["Sealed"] } ] }
```

- `kind` names the shape: `architecture-map` (flowchart of parts a person would name), `state-explorer` (`stateDiagram-v2`, transitions labelled with the domain's command names), `event-stream` (`sequenceDiagram`, or a flowchart of events), `trace` (flowchart of the files and tools an agent touched).
- `question` is the title. One figure answers one question; two questions are two figures.
- `diagram` is Mermaid. Write a `%% pa:` line to set the step order (section 2). If you leave it out, the builder writes one from each step's `focus` list of node ids, so step N shows what caption N talks about. Sequence diagrams, timelines, journeys, git graphs and Gantt charts step in source order and take no pins.
- `steps` are the captions, shown as a numbered list under the figure. Eight at most, each a sentence someone would say aloud, under twenty words. Run `slop-guard` on the collected captions before building.

### The decision-report spec

```json
{ "kind": "decision-report", "question": "What does a new thread take from its template?",
  "axes": [ { "key": "risk", "label": "What could leak to new members" } ],
  "options": [ { "id": "setup", "label": "Setup only", "summary": "Instructions, skills and routines; no content.",
                 "diagram": "sequenceDiagram\n  ...", "tried": { "kind": "branch", "ref": "spike/setup", "summary": "Copied on a spike branch" },
                 "axes": { "risk": "Nothing: no messages or files" } } ],
  "decision": { "optionId": "setup", "by": { "name": "pratos" }, "at": "2026-12-11" } }
```

The page is a table (one column per option, one row per axis, plus "In one line" and "Tried") followed by each option's own diagram, opened on demand. Rules: never ask in prose what could be a compared choice; say what was tried for each option, and an untried one says "Not explored yet"; a recorded decision carries who and when (`decision`), and the page never pretends one was made.

### Build and check

```sh
bun <skill dir>/scripts/explain.mjs spec.json out.html
```

It stops on a Mermaid error with the line it is on, warns past eight steps or twenty-word captions, and writes one self-contained page in the blog shell's look, with the Maximize and zoom bar on every figure. Open the page and step through it once: if a step needs its caption to make sense, the diagram is wrong, not the caption. Hand it over with one line: the path, the question it answers, and what the reader is asked to do.

Other skills import the same module: `figure(spec)`, `decisionReport(spec)` and `pageParts()` return the figure markup, and the stylesheet and script a host page needs. Figures are drawn in the page itself, never in a frame.

---

## 1. Editorial, Voice & Visual Rules (Never Bleed the Eyes)

1. **Plain, direct engineering prose (600–950 words in the main flow; up to about 1,400 when the post carries explainers, since each one needs a short lead-in and a paragraph on what to notice).**
   - Lead with the punchline/verdict in the first two short paragraphs + one calm verdict callout.
   - **Write like an engineer explaining a system to the person who built it, never like an architecture slide deck.**
     - Use plain words and concrete nouns/verbs (*"How each call is priced"*, *"What stays in Rust, and what moves to TypeScript"*). Never invent capitalized buzzword phrases (*"Dual-Truth Dimensional Metering"*, *"Algebraic Control-Plane Factorization"*).
     - Keep paragraphs to **2–4 short sentences** (one clear idea per paragraph).
     - Make every `h2` state the takeaway (*"Why adding a provider touches 33 files"* instead of *"Baseline Structural Friction"*).
     - Keep inline code blocks in the main flow compact (**8–14 lines** showing the exact delta). Move full interface definitions, evidence ledgers, and multi-platform audits into **2–3 collapsible `<details class="appendix">`** sections at the bottom.
     - Keep comparison tables scannable (3–4 short columns, 1-line cells a reader can parse in 3 seconds).
   - Cut filler, repeated summaries, and AI-slop phrasing (`uvx --from slop-guard sg -v` if checking prose).
2. **Low-glare cool mineral paper (Light default) + soft charcoal moss (Dark toggle).**
   - **Never** use stark `#FFFFFF` ground with `#000000` ink, reflexive warm-beige `#f7f5f0` cream, or neon electric blues (`#60a5fa`, `#3b82f6`, `#00ff88`) on pitch black.
   - **Never apply `opacity < 1` to colored text on tinted backgrounds** (`--accent-soft`, `--danger-soft`, `--warn-soft`) — it silently drops contrast below WCAG AA 4.5:1. Keep full opacity (`1`) on all labels and `<code>` inside tinted headers/badges.
   - Use the calm, WCAG AA+ verified palette in [templates/blog-shell.html](templates/blog-shell.html):
     - **Light:** cool mineral mist `#F3F5F4`, surface `#E9EEEC`, card `#FCFDFD`, deep charcoal ink `#1B221F` (`~14.2:1`), secondary `#44504A` (`~7.6:1`), muted `#56615C` (`~5.8:1` AA+), single pine-teal accent `#1B685B`, muted ochre `#8C5616` / terracotta `#9E3830` only for real warnings/failures.
     - **Dark:** soft charcoal moss `#141716`, surface `#1B1F1D`, bone ink `#E4E8E5`, secondary `#ADB8B1`, muted `#929E97` (`~6.5:1`), soft sage-teal accent `#66BAA9`.
   - Keep `h: 64` on `pele-animate` square icon nodes and set `overflow: visible` on `.pa-scene svg.pele` with `padding: 22px 16px 16px` so top-row icons never clip.
   - Avoid em-dash saturation in body prose (prefer periods, colons, commas, and parentheses).
3. **Typography & Measure:**
   - Display serif (`Newsreader`) for title & `h2`, clean humanist sans (`IBM Plex Sans`) for body (`16.5px`, `line-height: 1.72`, `68ch` measure), `JetBrains Mono` strictly for code and `tabular-nums` tables.
   - Diagrams and data tables break out cleanly to `920px` while prose stays centered at `68ch`.
4. **Refuse sloppy UI tropes:**
   - No eyebrows/kickers above headings.
   - No hero-metric KPI card grids, no nested cards, no one-sided colored border bars (`border-left: 4px solid ...`), no cartoon SVG figures.
   - Give every bordered table wrapper (`padding: 10px 14px`) and table cell (`padding: 11px 12px`) generous breathing room.

---

## 2. Animated Mermaid Diagrams with `pele` + `pele-animate`

Use real Mermaid syntax rendered by **`pele@1.13.0`** and animated by **`pele-animate@0.19.1`** (MIT, ~20 KB core, synchronous SVG layout, honors `prefers-reduced-motion`).

### Step-Pinning Syntax (`%% pa:`)
- Put a single `%% pa:` comment inside each diagram to control the exact teaching order:
  ```mermaid
  flowchart LR
    %% pa: autoplay 1=A 2=A>B 3=B>C
    A@{ icon: "photo-ai", form: "square", h: 76, label: "Input" }
    B@{ icon: "cpu", form: "square", h: 76, label: "Transform" }
    C@{ icon: "movie", form: "square", h: 76, label: "Output" }
    A -->|parse| B
    B -->|render| C
  ```
- **Rules that prevent visual glitches:**
  - Always call `mount(el, prepare(src), { icons })` (so `prepare()` pads icon node labels and arrowheads never collide with icons) followed by `watch(el, src, { interval: 1350, hold: 2600 })`.
  - **Pin nodes before edges** (`1=A 2=A>B`), and never rename node IDs without updating `%% pa:`.
  - Keep diagrams scannable: **5–9 nodes per diagram**, short 2–4 word node labels, 2–3 diagrams per blog post (one for architecture/flow, one for failure mode or comparison, one for rollout/sequence).
  - **Never guess Tabler icon names** — unknown names fall back to a neutral square. Verify exact keys from the category pack (`https://cdn.jsdelivr.net/npm/pele-animate@0.19.1/tabler/<category>.js`) before using them, and import **only** the Tabler categories actually used on the page (`design`, `media`, `devices`, `database`, `development`, `weather`, `document`, `computers`, `arrows`, `charts`, etc.).
  - **Load everything from jsDelivr, never esm.sh.** A page published as a Claude artifact may load scripts only from `cdnjs.cloudflare.com`, `cdn.jsdelivr.net/npm/` and `unpkg.com`; an `esm.sh` import is blocked there with no error on the page, and the diagram stays a block of Mermaid text. Import `https://cdn.jsdelivr.net/npm/pele@1.13.0/+esm` for `mount`, and the **raw** modules for the rest: `…/pele-animate@0.19.1/pele-animate.js`, `…/glyphs.js` and `…/tabler/<category>.js`. Do not use `+esm` on pele-animate: jsDelivr's bundler tree-shakes the icon packs down to nothing. The raw packs import `../glyphs.js` themselves, so they share one registry with `icons`, and pele-animate never imports pele, so there is no second instance to worry about. Link `https://cdn.jsdelivr.net/npm/pele-animate@0.19.1/pele-animate.css`.

### Maximize & Zoom Lightbox (Required on Every Diagram)
Wide horizontal flowcharts shrink inside a `920px` column. Always keep the built-in `initDiagramMaximize()` helper from [templates/blog-shell.html](templates/blog-shell.html):
- Every `figure.diagram` gets a quiet **Maximize** button in `.diagram-bar` that expands the **live** `figure.diagram` in-place (`position: fixed; inset: 0`) rather than cloning the SVG, so `pele-animate` step state, `.pa-controls`, `Space`, and `←/→` continue working seamlessly.
- In maximized mode, compute exact vector pixel `width`/`height` from `svg.viewBox.baseVal` (with `max-width: none !important` and `align-items: safe center` on `.pa-scene`) so diagrams scale up cleanly to fill the viewport, support crisp vector zoom (`−`, `Fit`, `+`, or `-`/`0`/`+` keys from `50%` to `250%`), lock body scroll without page jump via a height-matching placeholder, and close cleanly on `Esc` or **Close**.

### Theme Integration
Map `--pa-*` and `--pele-*` variables inside `figure.diagram .pa-scene` to the page’s CSS custom properties (`--surface`, `--paper`, `--ink`, `--accent`, `--accent-soft`, `--border-strong`). Because both `pele` and `pele-animate` read CSS variables live, toggling `data-theme="light" | "dark"` re-themes every SVG diagram instantly without re-rendering!

The template leaves `<html>` without a `data-theme`, so the page follows the viewer: the light palette is the bare `:root` block, the dark one is repeated under `@media (prefers-color-scheme: dark)` for `:root:not([data-theme="light"])` and under `[data-theme="dark"]`. The toggle pins one and remembers it inside a `try/catch`, because storage can be missing in a sandboxed frame. Keep all three blocks in step when you change a token.

---

## 3. Distill-Style Explainers (D3, or three.js)

A Pele diagram shows the shape of a system. An explainer lets the reader run it: step one event through a pipeline, drag a slider and watch state change, flip between two cases, press the buttons of an API. Use one wherever a paragraph would say "imagine that…". The reference is `distill.pub`: the figure carries the argument, and the prose around it says what to try and what to notice.

**Pick the figure by what the reader should do.**

| The reader should… | Build | Library |
|---|---|---|
| Follow one thing through fixed stages | A stepper: tokens that move between zones, one sentence per step | D3 |
| See how a value depends on position or time | A scrubber: a slider or clickable rows, readout tiles, a small chart with a cursor | D3 |
| Compare two or three cases | A segmented control that redraws the same layout | D3, or plain DOM |
| Learn the rules of an interface | A playground: real commands as buttons, a console of requests and responses | Plain DOM |
| Understand something that is spatial (geometry, embeddings, a surface) | An orbitable scene | three.js |

Reach for three.js only when the subject really has three dimensions. A log, a queue, a state machine or a protocol is flat, and a 3D scene of it is decoration.

**Rules that keep an explainer honest and readable.**

1. **Run it on real data.** Embed a real log, trace or measurement as a `const DATA = {…}` in the page and say in the caption where it came from. If the tool itself can produce the numbers (a CLI that prints state at a given line), generate them with it instead of recomputing them in JavaScript. When a figure is a simulation written from a spec, the caption says so in plain words.
2. **Check the script against the data.** Hand-written step narration drifts. Where steps follow a real log, assert at load that each step's event matches the log's, and warn in the console when it does not.
3. **Complete at rest.** The figure opens on its most telling step, paused, with everything visible: no blank canvas, nothing waiting for a click or a scroll. A playground opens mid-run with a few lines already in it. That first frame is also the thumbnail.
4. **`render(step)` draws any step from scratch.** Key every D3 join by a stable id and compute positions from the step number, never from the previous frame. Then the slider, the Back button and Play all work, and going backwards is free.
5. **One sentence of narration per step,** under the stage in `.ex-narr` (`aria-live="polite"`), in the same plain voice as the prose. Name the real things: event kinds, function names, status codes.
6. **Never encode by colour alone.** A pass gets `ok` as well as the accent, a refusal gets its code as well as the danger colour. Colour every mark from the tokens through CSS classes (`fill: var(--accent-soft)`), so the theme toggle re-colours the figure without a redraw. Do not transition a `fill` to a `var(…)` string in D3: swap a class and let a CSS `transition` do it.
7. **Controls are real controls.** Buttons and an `<input type="range">` with an `aria-label`, arrow keys when the figure has focus, a visible focus ring. `Explainer.duration(ms)` returns 0 under `prefers-reduced-motion`.
8. **It must fit a phone.** HTML grids stack to one column at 780px. A wide SVG gets a `min-width` and scrolls inside `.ex-stage`, so the page body never scrolls sideways.
9. **Three to five per post, each making one point.** After each figure, write a short paragraph on the two or three things the reader only sees by operating it.

**What the template gives you.** [templates/blog-shell.html](templates/blog-shell.html) carries `figure.explainer` (stage, controls, narration, caption), the `.ex-*` styles, and `Explainer.stepper(fig, { count, start, interval, render, noun })`, which builds Play, Back, Next, the slider and the counter, and calls `render(step)`; `render` returns the narration as HTML. It returns `{ go(n), step }` so rows or chart marks can jump to a step. The sample figure is thirty lines of D3: copy it, replace `STEPS` and the drawing.

**Loading the libraries.** D3 is one UMD tag before the inline scripts: `https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js`. For three.js use an import map to jsDelivr, pinned, with the add-ons you need:

```html
<script type="importmap">{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/" } }</script>
<script type="module">
  import * as THREE from 'three';
  import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
</script>
```

Read the scene's colours from the tokens with `getComputedStyle(document.documentElement).getPropertyValue('--accent')`, and read them again when `data-theme` changes (a `MutationObserver` on the root). Render on demand, when the controls change or a step runs, and not in a permanent `requestAnimationFrame` loop. Give the canvas a fixed aspect ratio, cap `setPixelRatio` at 2, and keep a caption that says what dragging does.

---

## 4. Workflow

1. **Start from the starter shell:** Copy [templates/blog-shell.html](templates/blog-shell.html) into `docs/artifacts/<lowercase_underscore>.html` (in Emmarie; or the user's requested path).
2. **Distill the story first:** Write 3–5 tight sections (`Verdict` → `How It Works` → `Where It Breaks / Trade-Offs` → `Comparison Table` → `Rollout / Next Steps`) and move bulky specs/tables into `<details class="appendix">`.
3. **Plan the figures:** decide which points need an explainer (section 3) and which need only a diagram, gather the real data for each, and write the lead-in and the what-to-notice paragraph for each explainer before drawing it.
4. **Author 1–3 Pele diagrams:** Verify every Tabler icon name against its category pack, pin every reveal step with `%% pa:`, include the `initDiagramMaximize()` maximize/zoom toolbar from the template, and add a concise `<figcaption>` explaining the takeaway + keyboard controls (`Click`, `Space`, `←/→`, `Maximize to zoom`).
5. **Verify before finishing:**
   - Validate HTML tag balance (no unclosed tags).
   - Run `impeccable detect <path>` (if installed) and fix any spacing/contrast/cramped-padding findings (`EXIT=0`).
   - Open in a headless browser (Playwright / `impeccable shot`) when available to confirm `pele` mounts every `<pre class="mermaid">` into an `<svg class="pele">` in both light and dark modes with zero console errors.
   - For each explainer: step it to the first, a middle and the last step; press every playground command, including the ones that should be refused; and check at 400px wide that `document.documentElement.scrollWidth` equals the window width.
   - If the page will be published as a Claude artifact, confirm that no URL in it points at `esm.sh` or any host outside `cdnjs.cloudflare.com`, `cdn.jsdelivr.net/npm/`, `unpkg.com` and Google Fonts.
   - In Emmarie, index every new artifact in `docs/artifacts/README.md` and `docs/artifacts/index.html`.
