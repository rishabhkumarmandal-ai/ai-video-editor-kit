# Branded `motion-broll` Preset

Generates flat minimalist, spring-physics B-roll clips (with 4-subframe **180° shutter motion blur**) styled with this repo's `references/BRAND_SHEET.md` palette and bundled fonts (`kit/fonts/`).

## Palette Overrides (`brand-theme.css`)
- **Canvas:** `#FBF8EE` (cutaways) or `bg: null` (transparent `.mov` ProRes 4444 alpha panel)
- **Card Surface:** `#F5F2EB` (border `2px solid #E8B04B`, flat shadow, no glows)
- **Ink / Muted:** `#1A1A24` / `#5C584E`
- **Accents:** `#1E5A38` (forest green), `#A85E14` (warm amber)
- **Fonts:** `Instrument Serif` (regular & italic), `Inter` (400–800), `JetBrains Mono`

## Quick Usage
```bash
# 1. Build a self-contained branded HTML clip
python3 kit/motion-broll/build_branded.py motion/dist motion/clips/01-hero.html

# 2. Render to 1080x1920 @ 60 fps MP4 (or .mov for transparent bg:null panel)
NODE_PATH="$HOME/.local/share/motion-broll-pw/node_modules" \
  node .agents/skills/motion-broll/engine/render.js \
  motion/dist/01-hero.html motion/out/01-hero.mp4 60
```

Drop rendered clips straight into `hyperprojects/<name>/assets/media/` for card windows and full-screen punch-in flashes.
