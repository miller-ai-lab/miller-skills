#!/usr/bin/env bash
# astra-oneshot-director: Render a Blender Cycles Python script on free Google Colab GPU (L4/A100)
# with GUARANTEED auto-stop on exit so compute units never leak.
# Usage: bash colab_blender_cycles.sh <scene_script.py> <output_local.png> [L4|A100]
set -euo pipefail

SCRIPT_PATH="${1:?Usage: bash colab_blender_cycles.sh <scene_script.py> <output_local.png> [L4|A100]}"
OUT_LOCAL="${2:?Missing output local path}"
GPU_TYPE="${3:-L4}"

command -v colab >/dev/null 2>&1 || {
  echo "Error: google-colab-cli ('colab') not found. Install via: pip install google-colab-cli"
  exit 1
}

SESSION_ID=""
cleanup() {
  if [[ -n "$SESSION_ID" ]]; then
    echo "[auto-stop] Shutting down Colab session $SESSION_ID to protect compute units..."
    colab stop "$SESSION_ID" || true
  fi
}
trap cleanup EXIT

echo "[1/4] Launching Colab $GPU_TYPE session..."
SESSION_ID=$(colab start --gpu "$GPU_TYPE" --format id)
echo "      Active session: $SESSION_ID"

echo "[2/4] Uploading lightweight scene script ($(du -h "$SCRIPT_PATH" | awk '{print $1}'))..."
colab cp "$SCRIPT_PATH" "${SESSION_ID}:/content/scene.py"

echo "[3/4] Running headless Blender Cycles (OPTIX/CUDA) on cloud $GPU_TYPE..."
colab exec "$SESSION_ID" -- bash -lc '
  set -e
  if ! command -v blender >/dev/null 2>&1; then
    wget -q https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz -O /tmp/blender.tar.xz
    tar -xf /tmp/blender.tar.xz -C /opt && ln -sf /opt/blender-4.2.3-linux-x64/blender /usr/local/bin/blender
  fi
  blender --background --python /content/scene.py -- --output /content/render_out.png
'

echo "[4/4] Downloading rendered frame -> $OUT_LOCAL..."
colab cp "${SESSION_ID}:/content/render_out.png" "$OUT_LOCAL"
echo "Done! Saved to $OUT_LOCAL (auto-stop will now terminate $SESSION_ID)."
