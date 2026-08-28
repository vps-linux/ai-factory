# AI-FACTORY

Persistent bootstrap for **Server 2 (GCP, NVIDIA T4)** — an AI product factory.

## Why this repo exists
Server 2's disk **fully resets every 12 hours**. Nothing installed survives.
This repo is the durable source of truth: on every boot, Server 2 pulls
`setup.sh` from here and rebuilds itself.

## How it works (per 12h cycle)
1. User turns on Server 2
2. Run: `bash <(curl -sL https://raw.githubusercontent.com/vps-linux/ai-factory/main/setup.sh)`
   (or SSH in and run `./setup.sh`)
3. setup.sh:
   - pulls latest config from this repo
   - installs NVIDIA driver + CUDA + ComfyUI + SDXL
   - generates ~200 images from `prompts.txt` (no manual input needed)
   - uploads to Gumroad (token from env `GUMROAD_TOKEN`)
   - backs up originals to Server 3 via WebSocket (`S3_WS`)
4. Products live on Gumroad -> passive sales
5. 12h later VM resets; repo survives, ready for next cycle

## Secrets (NEVER commit)
- `GUMROAD_TOKEN` - runtime env var only
- `S3_WS` - Server 3 websocket URL (inbound only, no outbound net)

## Files
- `setup.sh` - full bootstrap
- `prompts.txt` - pre-written product prompts
- `generate.py` - ComfyUI image generation
- `upload_gumroad.py` - Gumroad uploader
- `backup_s3.py` - push originals to Server 3
