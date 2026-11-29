# EDIT PLAN — standing runbook for every video you drop in `raw footage/`

When you give me a clip, I run this pipeline. Nothing here is improvised:
every asset, preset and rule is pre-built in `kit/` and `references/`.

---

## 1. Toolchain (all installed, all user-space)

| Tool | Location | Used for |
|---|---|---|
| ffmpeg (static, has libvpx-vp9) | `~/.local/bin/ffmpeg` | grade, sharpen, denoise, logo box, mux, render |
| whisper.cpp + small model | `~/tools/whisper.cpp` (wrapper `~/.local/bin/whisper-cli`) | word/segment timings (local, no API key) |
| hyperframes 0.9.75 | nvm node | HTML/GSAP -> 1080x1920 MP4 (real spring morphs) |
| 11 editing skills | `~/.claude/skills/` (repo at `_ref/claude-editing-skills`) | `/explainer`, `/split-screen`, `/trial-reels`, `/picture-stack`, ... |
| matting model (RVM) | `_ref/claude-editing-skills/kit/models/` | person cutout for behind-the-person / explainer |
| SFX library (tactile, quiet) | `kit/sfx/` click / type / ding / pop | UI-driven sound, voice always on top |
| Fonts | `kit/fonts/` | Playfair + JetBrains + repo's full set |
| Grade/denoise presets | `kit/presets/README.md` | proven filter strings, no re-tuning |
| Card generator | `kit/scripts/make_card.py` | transparent card + caption PNGs + manifest.json |
| Brand spec | `references/BRAND_SHEET.md` | 45/55 split, 6 morph states, 3-type type hierarchy |
| Component gallery | `mockup-gallery.html` | 16 9:16 components, 4 categories |

---

## 2. Pipeline (one video in, one 9:16 short out)

```
raw footage/<clip>
   |
   1. PROBE     ffprobe: res, fps, duration, streams
   2. CLASSIFY  headshot vs screen segments (contact sheet + grid)
   3. TRANSCRIBE  whisper-cli small model -> srt/json
                  (always on the denoised 16k mono track,
                   NEVER on raw audio: base model loops/hallucinates)
   4. AUDIO     denoise + loudnorm -> clean mono voice track
                  preset: kit/presets (highpass 80, afftdn,
                  alimiter, loudnorm I=-14 TP=-1.5 LRA=11)
   5. VIDEO     base filter chain, in order:
                  eq (contrast 1.15, sat 1.05)
                  unsharp (5:5:1.0:3:3:0.5)
                  drawbox (logo cover, per-clip coords)
                  colorbalance (midnight on headshot segments only)
                  (see kit/presets/README.md for exact strings)
   6. CARDS     make_card.py -> transparent PNGs + manifest.json
                  MODE A: card in top 45%, headshot in bottom 55%
                  MODE B: full-frame evidence + thin status strip
                  captions = one-word italic-serif, NEVER boxes
   7. COMPOSITE  ffmpeg overlay chain (each layer has
                  enable='between(t,S,E)'), voice + SFX bed (click,
                  type, ding, pop) at -6 to -10 dB under the voice
   8. VERIFY     probe + spot-check frames (logo area, card area,
                  caption area, face area) + ebur128 loudness
   9. EXPORT    exports/<Clip>_final.mp4  (h264 + aac)
```

---

## 3. Rules that are locked (from last session + reference-1 analysis)

- **Never** a loud whoosh on clip change. Sound follows UI actions only.
- **Captions:** one word / short phrase, italic serif, bottom of the
  headshot zone or below the top card. No multi-line subtitle strips.
- **Cards:** bottom-safe zone in MODE B, top 45% in MODE A.
  Never cover the face or key UI elements.
- **Denoise before transcribe.** Raw-audio whisper = hallucination loops.
- **Logo box coords** must be measured from a full-res corner crop,
  not estimated from a contact sheet.
- **Midnight grade** only on headshot segments, never on screen recordings.
- **SFX bed:** click on UI actions, type on typing, ding on completions,
  pop on card swaps. All kept under -6 dB relative to the voice.

---

## 4. What changes per video

- Segment map (headshot vs screen timestamps)
- Logo position (or no logo at all)
- Card content (from the actual spoken transcript)
- CTA copy (from you)

Everything else is the same pipeline, same assets, same presets.

---

## 5. Quick start

```bash
# drop the clip
cp /path/to/clip.mp4 "raw footage/"

# I run this end-to-end. Output lands in:
exports/<clip>_final.mp4
```

If you want me to use one of the 11 repo skills instead of the
custom pipeline (for example `/trial-reels` for a 3-variant opener,
or `/picture-stack` for the 3-card morph), just say which one.
