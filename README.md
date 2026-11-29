# AI Video Editor Kit (Antigravity + HyperFrames)

Edit clean, minimal, motion-graphics short-form videos (**1080×1920 @ 60 fps**) using **Antigravity IDE**, **Claude Code**, **Codex**, or **Gemini CLI**—with **zero paid video-editing subscriptions**.

Drop your raw talking-head video into `raw footage/`, drop your screenshots/GIFs/logos into `assets/`, and let your AI coding agent handle transcription, storyboard mockups, animated HTML/GSAP cards, synced serif captions, UI sound effects, and Instagram-ready high-bitrate H.264 rendering.

---

## Folder Structure

```text
ai-video-editor-kit/
├── raw footage/        # Drop your unedited raw video (.mov / .mp4) here
├── assets/             # Drop logos, screenshots, GIFs, AVIFs, B-roll here
├── references/         # Brand sheet & optional reference edits (BRAND_SHEET.md included)
├── exports/            # Final rendered 1080x1920 60fps MP4s land here
├── kit/
│   ├── fonts/          # Inter, Instrument Serif, Playfair Display, JetBrains Mono, etc.
│   ├── sfx/            # Subtle UI clicks, chimes, interface pops
│   ├── presets/        # Proven FFmpeg filter & audio presets
│   └── scripts/        # Helper scripts
├── templates/          # Starter HyperFrames composition template
├── AGENTS.md           # Step-by-step instructions for your AI coding agent
├── EDIT_PLAN.md        # Standing production runbook
└── README.md
```

---

## Prerequisites & Installation

Install these tools once on your machine (Linux / macOS):

### 1. Node.js (v20+) & HyperFrames CLI
```bash
npm install -g hyperframes
# Verify installation:
npx hyperframes doctor
```
*HyperFrames repo:* <https://github.com/heygen-com/hyperframes>

### 2. FFmpeg & FFprobe
```bash
# Ubuntu / Debian
sudo apt-get update && sudo apt-get install -y ffmpeg

# macOS
brew install ffmpeg
```

### 3. Whisper.cpp (Local Word-Level Transcription — No API Key)
```bash
git clone https://github.com/ggml-org/whisper.cpp.git ~/tools/whisper.cpp
cd ~/tools/whisper.cpp
cmake -B build && cmake --build build -j --config Release

# Download the large-v3-turbo (or small) model for accurate Hinglish/English timestamps:
./models/download-ggml-model.sh large-v3-turbo-q5_0
```
*Or use HyperFrames' built-in transcriber:*
```bash
npx hyperframes transcribe "raw footage/your_clip.mov" --json
```

### 4. Recommended AI Skills (Optional)
- **HyperFrames:** <https://github.com/heygen-com/hyperframes> (`npx hyperframes skills update`)
- **Video-Use:** <https://github.com/browser-use/video-use>
- **Herk Edit Kit:** <https://github.com/nateherkai/herk-edit-kit>
- **Claude Code Video Toolkit:** <https://github.com/digitalsamba/claude-code-video-toolkit>

---

## Quick Start

1. **Clone this repository** and open the folder in **Antigravity IDE** (or your preferred AI coding IDE):
   ```bash
   git clone https://github.com/Rishabhkumarmandal-ai/ai-video-editor-kit.git
   cd ai-video-editor-kit
   ```
2. **Add your media:**
   - Put your raw clip in `raw footage/` (e.g. `raw footage/my_video.mov`)
   - Put your supporting visuals (logos, screenshots, GIFs, AVIFs) in `assets/`
   - *(Optional)* Add example edited videos in `references/` if you want a custom style
3. **Customize Your Brand (`references/BRAND_SHEET.md`):**
   Before running your first edit, fill in your own brand identity in `references/BRAND_SHEET.md` (or tell your AI agent directly in the prompt):
   - **Creator / Brand Name & Handle:** e.g. `@yourhandle`
   - **Brand Colors:**
     - Card Surface (e.g. `#F5F2EB` warm cream or `#161922` dark)
     - Primary Accent (e.g. `#E89A3C` amber / `#1E5A38` forest green)
     - Text Color (e.g. `#1A1A24` ink on light, `#F4F3ED` cream on dark)
   - **Typography:**
     - Editorial / Hook Serif (default: `Instrument Serif` / `Playfair Display`)
     - UI / Card Sans (default: `Inter`)
     - Code / Terminal Mono (default: `JetBrains Mono`)
     - Spoken Captions (default: `Instrument Serif Italic` collar pills)
   - **CTA Keyword:** Your comment trigger word (e.g. `Comment "EDIT"` or `Comment "GIT"`)
   - **Watermark Cleanup:** Tell the agent if your raw footage has a corner watermark (e.g. CapCut) to blur automatically

4. **Paste this prompt into your AI agent:**
   ```text
   Analyze the raw video in raw footage/ and transcribe it with word-level timestamps.
   Read AGENTS.md and references/BRAND_SHEET.md.
   Use my brand name, colors, typography, and CTA keyword: [YOUR BRAND DETAILS].
   Map all relevant files from assets/ to the spoken words.
   First generate a visual storyboard mockup image for my approval.
   Once approved, build the HyperFrames project and render an Instagram-ready
   1080x1920 60fps H.264 High Profile (bt709, 15-20 Mbps, +faststart) MP4 in exports/.
   ```

---

## Instagram Algorithm & Quality Standard (Built-In)

This kit is tuned specifically to prevent Instagram from compressing, washing out, or downranking your Reels:

| Requirement | Standard Used in This Kit | Why It Matters for Instagram |
| :--- | :--- | :--- |
| **Resolution & FPS** | `1080×1920` (`9:16`) @ **`60 fps`** | Native vertical Reels resolution with `lanczos` upscale + subtle `unsharp` (`3:3:0.35`) |
| **Codec & Bitrate** | **H.264 High Profile** (`CRF 15`, `15–20 Mbps`, `+faststart`) | Prevents Instagram's server from crushing HEVC uploads into blocky H.264 |
| **Color Space** | **HLG HDR → `bt709` SDR** (`yuv420p`) | Fixes washed-out highlights and color banding from phone HDR recordings |
| **Watermark Removal** | Localized `delogo` blur on corner watermarks | Instagram's algorithm suppresses Reels with visible CapCut/TikTok logos |
| **Reels Safe Zones** | Top cards `y=150–860px`, captions `y=1150px` | Keeps text clear of Instagram's top header, right buttons, and bottom caption bar |
| **Audio Loudness** | Denoised + `loudnorm` (`-14 LUFS`, `AAC 320 kbps`) | Clean voice clarity with subtle UI SFX (`0.20–0.25` volume) |

> **Before Posting on Instagram:** Enable **Settings → Data usage and media quality → Upload at highest quality** in the Instagram app so your phone does not pre-compress the video.

---

## License

MIT — see [LICENSE](LICENSE).
