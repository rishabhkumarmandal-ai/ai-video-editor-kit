#!/usr/bin/env bash
set -euo pipefail

# Idempotent environment setup for ai-video-editor-kit (Ubuntu/Debian remote VMs).
# Follows AGENTS.md and README.md requirements:
#   - FFmpeg/FFprobe with libzimg (zscale HLG->bt709), libx264, libvpx-vp9, aac
#   - HyperFrames CLI + cached headless Chrome
#   - whisper.cpp (whisper-cli) + ggml-large-v3-turbo-q5_0.bin
#   - Python Pillow (for kit/scripts/make_card.py)
#   - Workspace folders (exports/, hyperprojects/, raw footage/, assets/)

# Ensure non-interactive shells source PATH updates from ~/.bashrc
if [ -f "$HOME/.bashrc" ]; then
  sed -i '/case \$- in/,/esac/d' "$HOME/.bashrc" 2>/dev/null || true
  grep -qxF 'export PATH="$HOME/.local/bin:$PATH"' "$HOME/.bashrc" || \
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"
fi
export PATH="$HOME/.local/bin:$PATH"

mkdir -p "$HOME/.local/bin" "$HOME/tools" exports hyperprojects "raw footage" assets

# 1. System packages (FFmpeg with zscale, build toolchain for whisper.cpp)
need_apt=0
for tool in ffmpeg ffprobe cmake g++ make curl git; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    need_apt=1
    break
  fi
done
if [ "$need_apt" -eq 0 ] && ! (ffmpeg -hide_banner -filters 2>/dev/null | grep -w zscale >/dev/null); then
  need_apt=1
fi
if [ "$need_apt" -eq 1 ]; then
  if command -v apt-get >/dev/null 2>&1; then
    sudo_cmd=""
    if [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1; then
      sudo_cmd="sudo"
    fi
    $sudo_cmd env DEBIAN_FRONTEND=noninteractive apt-get update -qq
    $sudo_cmd env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      ffmpeg cmake build-essential libzimg-dev ca-certificates curl git
  else
    echo "Error: missing required system packages and apt-get is unavailable." >&2
    exit 1
  fi
fi

# 2. HyperFrames CLI + cached headless Chrome
if ! command -v hyperframes >/dev/null 2>&1; then
  npm install -g hyperframes
fi
if ! hyperframes browser path >/dev/null 2>&1; then
  hyperframes browser ensure
fi

# 3. Python packages (Pillow for make_card.py, numpy + librosa for motion-broll & sound-effects)
if ! python3 -c "import PIL" >/dev/null 2>&1; then
  python3 -m pip install --quiet Pillow
fi
if ! python3 -c "import numpy" >/dev/null 2>&1; then
  python3 -m pip install --quiet numpy || python3 -m pip install --quiet --break-system-packages numpy
fi
if ! python3 -c "import librosa" >/dev/null 2>&1; then
  python3 -m pip install --quiet librosa soundfile || python3 -m pip install --quiet --break-system-packages librosa soundfile
fi

# 4. whisper.cpp (whisper-cli) + large-v3-turbo-q5_0 model
WHISPER_DIR="$HOME/tools/whisper.cpp"
if [ ! -d "$WHISPER_DIR/.git" ]; then
  git clone --depth 1 https://github.com/ggml-org/whisper.cpp.git "$WHISPER_DIR"
fi
if [ ! -x "$WHISPER_DIR/build/bin/whisper-cli" ]; then
  cmake -S "$WHISPER_DIR" -B "$WHISPER_DIR/build" \
    -DCMAKE_BUILD_TYPE=Release \
    -DWHISPER_BUILD_TESTS=OFF \
    -DWHISPER_BUILD_EXAMPLES=ON
  cmake --build "$WHISPER_DIR/build" --config Release -j "$(nproc)" --target whisper-cli
fi
ln -sfn "$WHISPER_DIR/build/bin/whisper-cli" "$HOME/.local/bin/whisper-cli"

MODEL_PATH="$WHISPER_DIR/models/ggml-large-v3-turbo-q5_0.bin"
if [ ! -s "$MODEL_PATH" ]; then
  bash "$WHISPER_DIR/models/download-ggml-model.sh" large-v3-turbo-q5_0
fi

# 5. Node Playwright + Chromium for motion-broll 4-subframe motion-blur renderer
PW_DIR="$HOME/.local/share/motion-broll-pw"
if [ ! -d "$PW_DIR/node_modules/playwright" ]; then
  mkdir -p "$PW_DIR"
  [ -f "$PW_DIR/package.json" ] || echo '{"private":true}' > "$PW_DIR/package.json"
  (cd "$PW_DIR" && npm install --silent playwright && npx playwright install chromium)
fi
if [ -f "$HOME/.bashrc" ]; then
  grep -qxF 'export MOTION_PW_NODE_PATH="$HOME/.local/share/motion-broll-pw/node_modules"' "$HOME/.bashrc" || \
    echo 'export MOTION_PW_NODE_PATH="$HOME/.local/share/motion-broll-pw/node_modules"' >> "$HOME/.bashrc"
fi

# 6. Quick health check
hyperframes doctor
echo "ai-video-editor-kit environment ready (HyperFrames + whisper.cpp + motion-graphics skills)."
