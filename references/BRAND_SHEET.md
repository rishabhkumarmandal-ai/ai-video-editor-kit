# BRAND SHEET & EDITING BLUEPRINT

> Primary model: 1:1 architecture of reference-1 (refernce-1.mp4).
> Enriched with kinetic motion from reference-4, reference-6 and reference-7.
> Target: 9:16 vertical short-form (1080x1920 native, 720x1280 also works).
> Niche: premium AI / tech tutorials = creator talking head + programmatic UI demonstration.

---

## 1. CANVAS ARCHITECTURE : THE 45 / 55 SPLIT

Reference-1 never clutters the frame with random floating boxes. It uses a strict spatial hierarchy:

```
+----------------------------------+  0px (top)
|  SEGMENTED PROGRESS  (- - -  -)  |
|  STEP 01 / 06      [STATUS PILL] |
|                                  |  TOP 45% (0 - 860px)
|  +----------------------------+  |  One floating
|  | (o)(o)(o) Documents > App  |  |  macOS / neumorphic
|  |                            |  |  application card
|  |  [ FOLDERS / PROMPTS / UI ]| |  cream or deep forest bg
|  +----------------------------+  |
+----------------------------------+  860px (handoff line)
|                                  |
|          TALKING HEAD            |  BOTTOM 55% (860 - 1920px)
|       creator, chest-up         |  framed from chest to head
|                                  |
|     "one-word" serif caption     |  short phrase, kinetic, over collar
|                                  |
+----------------------------------+  1920px
```

Two layout modes, switch by segment:
- MODE A (default) : top 45% card + bottom 55% headshot. Card carries the "screen" content, headshot stays fully visible.
- MODE B (proof moments) : full-frame screen recording with a thin status strip on top and a one-line caption at the bottom. Used for terminal / browser / DevTools evidence.

---

## 2. TYPOGRAPHY SYSTEM (three tiers)

| Tier | Role | Family | Treatment |
|---|---|---|---|
| 1 - Editorial hook | topic headers, title cards, big claims | Playfair Display / Instrument Serif | sentence case, -0.01em tracking, weight 500-700 |
| 2 - Technical / UI | breadcrumbs, file paths, step tags, code | JetBrains Mono / SF Mono | all-caps or lowercase, +0.05em tracking, 500/700 |
| 3 - Spoken captions | live word-sync | Playfair Display Italic | one word or short phrase, white/cream, soft dark drop shadow |

Sizes (on 720x1280 canvas) :
- HOOK / macro title : 58-72px serif, top card or full-frame
- SECTION header : 34-44px serif
- STEP label / pill : 20-24px mono
- CAPTION word : 44-52px italic serif, one phrase max on screen
- MONO micro body : 20-24px mono inside cards

---

## 3. COLOR PALETTE (exact swatches)

Foundations
- Deep Forest / slate green : #2A382E and #1C2A20  (section cards, active bars, progress)
- Warm Cream / parchment    : #F4F3ED and #EBE9DF  (primary card surface - never pure white)
- Midnight navy / black     : #11141A and #161922  (stage background, dark UI mockups)

Accents
- Sunset gold / amber       : #E89A3C and #F4B40C  (glow text highlights, borders, active key)
- Tech sky blue             : #4A90E2 and #57A6EC  (folder icons, links, active URL)
- Forest emerald            : #3D7A50 and #2FAE5B  (verify badges : Installed, READY, ticks)
- Coral salmon              : #E76F51               (alert points, brand asterisk)
- Cream text on dark       : #F4F3ED               (body captions over navy)

Contrast rule : cards are warm cream or deep forest; text is midnight ink #1A1A2E on cream, cream #F4F3ED on dark. Accent only one color per card so the eye has a single target.

---

## 4. CARD & MORPHISM DESIGN SYSTEM

### A. Window container
- Corner radius 24-28px (modern squircle)
- Header bar 48px with a 1px divider (#E2DFD2 on cream)
- Traffic lights left : red #FF5F56, amber #FFBD2E, green #27C93F, 12px dots, 8px gap
- Breadcrumb : "Documents > AI Video Editor" in mono 14px bold
- Status pill docked top-right : SUBFOLDERS, 6 STEPS, FREE, CODE, MUSIC ready

### B. The morph states (cards evolve, they do not just cut)
1. Empty folder to populated : folder drops in, labels type out, three child folders slide out sideways with a soft click
2. Prompt to terminal : text types character by character, up-arrow send clicks, result badges appear (HyperFrames, Whisper, FFmpeg)
3. Multi-track timeline : three stacked tracks (VIDEO, CAPTIONS, MUSIC) grow left-to-right with a red playhead sweeping across
4. Grid reveal : 2x3 or 3x3 thumbnail matrix slides up, one tile gets a green tick or a speech-bubble note
5. Slider callouts : a gradient range bar with a draggable knob that jumps between labels (Beginner to Professional)
6. Side-by-side preview : two preset panels appear at 25% scale reduction, one highlighted

---

## 5. MOTION & KINETIC RULES

- Card entrance : slide-down with spring overshoot cubic-bezier(0.34,1.56,0.64,1), about 0.4s
- Cut cadence : a state change every 1.4-1.8s; no still frame over 2.0s
- Headshot punch : on a transition phrase, a 105% zoom-in on the creator, snap back to 100%
- Caption motion : word pops in on the syllable, holds, pops out; never a persistent two-line box
- Icon motion : badges scale in 90 to 100% with a 0.2s pop; progress segments fill left to right
- Graphic motion : a red playhead sweep, a highlight sweep across a row, a count-up number
- Transition shake : a 2-frame horizontal shake on hard scene changes (reference-7 style)

---

## 6. SOUND DESIGN MAPPING (tactile, not loud)

- UI click : sharp subtle wooden/mechanical click. On folder create/select, radio toggle, checkbox tick
- Typewriter tap : soft key strike, per character typed in a prompt
- Chime / ding : clean sine ding. On Installed, READY, step progress 01/06 to 02/06
- Air pop : 0.15s gentle puff when one card replaces another. NEVER a loud aggressive whoosh across clip changes

Rule : sound follows the UI action, not the video cut. Voice always sits on top.

---

## 7. SCENE STRUCTURE (55s template)

1. HOOK 0-4s     : full-frame claim, macro serif, one accent, a soft pop. Strong opening question
2. SETUP 4-15s   : MODE A top card + headshot. Folder or tool card builds, step counter ticks, clicks
3. DEMO 15-35s   : MODE B full-frame evidence (terminal, browser, DevTools). Short captions. Clicks and one ding
4. MORPH 35-48s  : card morphs through its states (timeline, grid, slider). Dings on each completion
5. CTA 48-56s    : clean cream end card, follow hook, single ding, hold 2s

---

## 8. TECHNIQUES PULLED FROM THE OTHER REFERENCES

From reference-4 (neumorphic + warm glow)
- Neumorphic raised icon plates with a single soft drop shadow, no hard borders
- A warm amber glow behind the emphasized keyword
- A statue / object with a floating smartphone overlay for scale

From reference-6 (data callouts)
- Dual-color gradient badge ("These three mistakes")
- A slider bar (Beginner to Professional) with a moving knob
- A circular icon zoom-in on each point
- A 25% scale-reduction callout for UI previews

From reference-7 (pacing + kinetic text)
- Fast kinetic word pops centered over the speaker
- Side-by-side preset previews at reduced scale
- A 2-frame transition shake

---

## 9. WHAT THIS MEANS FOR YOUR RAW TECH VIDEOS (headshot + screen recording)

- Your talking-head clips get the 55% bottom framing with a MODE A card over the top 45%
- Your screen-recorded clips get MODE B full-frame with a thin top status strip and a bottom caption
- All cards, morphs, icons, sliders and grid reveals are built as transparent overlays and composited over the footage, not drawn on top of a timeline
- Captions are one-word serif italics, never multi-line boxes
- Sound is tactile (clicks, type taps, dings, soft pops), voice on top

See the companion mockup gallery for every component, rendered at 9:16.
