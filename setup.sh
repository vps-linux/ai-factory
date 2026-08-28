#!/usr/bin/env bash
# ============================================================
#  AI-FACTORY bootstrap for Server 2 (GCP, NVIDIA T4)
#  Runs EVERY boot because the VM disk resets every 12h.
#  Pulls this script fresh from GitHub, installs deps,
#  generates AI images, uploads to Gumroad, backs up to S3.
# ============================================================
set -euo pipefail

export DEBIAN_FRONTEND=noninteractive
cd /root
WORKDIR="/root/ai-factory"

echo "[$(date)] === AI-FACTORY BOOT START ==="

# ----------------------------------------------------------
# 1. PULL LATEST CONFIG (self-healing across resets)
#    NOTE: never cd into WORKDIR before potentially removing it.
# ----------------------------------------------------------
if [ ! -d "$WORKDIR/.git" ]; then
  rm -rf "$WORKDIR"
  git clone "https://github.com/vps-linux/ai-factory.git" "$WORKDIR"
fi
cd "$WORKDIR"
git pull --ff-only || true

# ----------------------------------------------------------
# 2. INSTALL SYSTEM DEPS + NVIDIA DRIVER + CUDA
# ----------------------------------------------------------
echo "[$(date)] installing system deps..."
sudo apt-get update -y
sudo apt-get install -y python3 python3-venv python3-pip git curl wget tmux

# NVIDIA driver + CUDA (idempotent: skips if already present)
if ! command -v nvidia-smi >/dev/null 2>&1; then
  echo "[$(date)] installing nvidia driver + cuda..."
  sudo apt-get install -y nvidia-driver-535 cuda-toolkit || true
fi
nvidia-smi || echo "WARN: nvidia-smi not ready yet"

# ----------------------------------------------------------
# 3. PYTHON ENV + COMFYUI + MODEL
# ----------------------------------------------------------
echo "[$(date)] setting up python venv..."
python3 -m venv venv
# shellcheck disable=SC1091
source venv/bin/activate
pip install --upgrade pip

if [ ! -d "$WORKDIR/ComfyUI" ]; then
  git clone https://github.com/comfyanonymous/ComfyUI.git
  pip install -r ComfyUI/requirements.txt
fi

MODEL_DIR="$WORKDIR/ComfyUI/models/checkpoints"
mkdir -p "$MODEL_DIR"
if [ ! -f "$MODEL_DIR/sd_xl_base_1.0.safetensors" ]; then
  echo "[$(date)] downloading SDXL base model (~6.9GB, may take a while)..."
  wget -O "$MODEL_DIR/sd_xl_base_1.0.safetensors" \
    https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/resolve/main/sd_xl_base_1.0.safetensors || \
  echo "WARN: model download failed (check network)"
fi

# ----------------------------------------------------------
# 4. GENERATE IMAGES (prompts from prompts.txt)
# ----------------------------------------------------------
echo "[$(date)] generating products..."
mkdir -p "$WORKDIR/output"
python generate.py --out "$WORKDIR/output" --count "${COUNT:-200}"

# ----------------------------------------------------------
# 5. UPLOAD TO GUMROAD  (token read from env, never committed)
# ----------------------------------------------------------
if [ -n "${GUMROAD_TOKEN:-}" ]; then
  echo "[$(date)] uploading to Gumroad..."
  python upload_gumroad.py --token "$GUMROAD_TOKEN" --dir "$WORKDIR/output"
else
  echo "WARN: GUMROAD_TOKEN not set -> skipping upload (local only)"
fi

# ----------------------------------------------------------
# 6. BACKUP ORIGINALS TO SERVER 3 (always-on, inbound WS)
#    Server 3 has no outbound net, so we PUSH via its WS terminal.
# ----------------------------------------------------------
if [ -n "${S3_WS:-}" ]; then
  echo "[$(date)] backing up to Server 3..."
  python backup_s3.py --ws "$S3_WS" --dir "$WORKDIR/output" || true
fi

echo "[$(date)] === AI-FACTORY BOOT DONE ==="
