# AGENTS.md — AI Video Editor Playbook

When a user drops a raw video in `raw footage/` and assets in `assets/`, follow this exact pipeline:

## 1. Probe & Transcribe
1. Probe the raw video with `ffprobe` (check resolution, fps, duration, `pix_fmt`, `color_transfer`, `color_primaries`).
2. Extract denoised 16k mono WAV (`highpass=f=80,afftdn=nf=-25`) and transcribe with `whisper-cli` (prefer `ggml-large-v3-turbo-q5_0.bin` or `ggml-small.bin`) to get word-level timestamps (`-ojf`).
3. Extract a 4×3 contact sheet to inspect framing, collar caption zone, and any corner watermark (e.g., CapCut).

## 2. Storyboard First (Before Rendering)
1. Check if the user provided custom brand colors, typography, brand name, or CTA keyword; otherwise default to `references/BRAND_SHEET.md`.
2. Map every spoken beat to assets in `assets/` and design rules in `references/BRAND_SHEET.md`:
   - **Top 45%:** Floating cream/amber macOS-style cards (`#F5F2EB`, border `#E8B04B`, forest `#1E5A38`, amber `#A85E14`) or full-page cutaways (`#FBF8EE`).
   - **Bottom 55%:** Talking-head footage with `Instrument Serif` italic collar captions (`top: 1150px` on `1080×1920`).
   - **Audio:** Clean loudnormed voice (`-14 LUFS`) + subtle UI SFX from `kit/sfx/` (`0.20–0.25` volume).
2. Render a visual storyboard mockup PNG using headless Chrome and ask the user for approval (and confirm CTA keyword + watermark blur) before the final render.

## 3. Prepare Footage (Instagram Quality Standard)
- If the raw video is **10-bit HLG HDR** (`arib-std-b67` / `bt2020nc`), tone-map to `bt709` (`yuv420p`):
  `zscale=t=linear:npl=100,format=gbrpf32le,tonemap=hable:desat=0,zscale=p=bt709:t=bt709:m=bt709:r=tv,format=yuv420p`
- Upscale `720×1280` → `1080×1920` with `flags=lanczos` and subtle `unsharp=3:3:0.35:3:3:0.0`.
- Blur any corner watermark with `delogo` using measured coordinates.
- Encode intermediate footage with `-g 30` keyframes for fast HyperFrames seeking.
- Convert any short animated `.gif` assets to looping `.mp4` (`-stream_loop -1 -g 15 -pix_fmt yuv420p`) so HyperFrames frame extraction never stalls.

## 4. Branded Motion-Graphics B-Roll & Skills (`.agents/skills/`)
Six MIT/CC0 skills from `Barty-Bart/motion-graphics` are installed in `.agents/skills/`:
- **`motion-broll`** *(primary B-roll upgrade)* — spring-physics HTML/SVG UI morphs with 4-subframe 180° shutter motion blur, stretching indicators, smooth camera zooms, and animated cursor clicks. Always build clips using `kit/motion-broll/build_branded.py` so they inherit the flat minimalist chrome with `references/BRAND_SHEET.md` colors (`#FBF8EE` / `#F5F2EB`, border `#E8B04B`, forest `#1E5A38`, amber `#A85E14`) and bundled fonts (`Instrument Serif`, `Inter`, `JetBrains Mono`).
  - Use `motion-broll` for short hero B-roll clips (1.5–5s) instead of flawed/typo-ridden AI-generated B-roll.
  - Render to `1080×1920 @ 60 fps` MP4 (full-screen cutaway/flash) or transparent ProRes 4444 `.mov` (`bg: null`, panel overlay), then drop into `hyperprojects/<name>/assets/media/`.
  - `NODE_PATH="$HOME/.local/share/motion-broll-pw/node_modules" node .agents/skills/motion-broll/engine/render.js motion/dist/01-clip.html motion/out/01-clip.mp4 60`
- **`sound-effects`** — 100+ CC0 real SFX (`click`, `pop`, `ding`, `typing`, `whoosh`, `transition`, `riser`, `impact`, `ambience`) + beat-checked mixing script (`report.html`). Keep voice loudness on top (`-14 LUFS`).
- **`object-separation`** — local person/product/hand cutout for text-behind-subject effects.
- **`explainer-default` / `explainer-engaging` / `explainer-high-energy`** — standalone product demo, one-take story, and hype promo skills.

## 5. Build, Validate & Render
1. Build the HyperFrames project in `hyperprojects/<name>/` (using `templates/`, `kit/fonts/`, `kit/sfx/`, and any rendered `motion-broll` clips in `assets/media/`).
2. Run `npx hyperframes lint --json` (must pass with `0` errors) and `npx hyperframes snapshot --at ...` to visually inspect frames.
3. Render at `60 fps` (`npx hyperframes render --fps 60 --quality high -o exports/raw_render.mp4`).
4. Encode the final Instagram master with **H.264 High Profile**:
   ```bash
   ffmpeg -y -i exports/raw_render.mp4 \
     -c:v libx264 -profile:v high -level:v 4.2 -preset slow -crf 15 -maxrate 20M -bufsize 40M \
     -pix_fmt yuv420p -colorspace bt709 -color_trc bt709 -color_primaries bt709 -color_range tv \
     -c:a aac -b:a 320k -ar 48000 -movflags +faststart \
     exports/<name>_final_60fps_instagram.mp4
   ```
5. Verify the final MP4 with `ffprobe` before delivering.
