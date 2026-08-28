#!/usr/bin/env python3
"""Generate AI images using ComfyUI API (runs on localhost after ComfyUI start).
Minimal: starts ComfyUI headless, queues prompts from prompts.txt, saves PNGs.
"""
import argparse, json, os, time, urllib.request, subprocess, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--count", type=int, default=200)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    # start ComfyUI headless
    proc = subprocess.Popen(["python", "ComfyUI/main.py", "--listen", "127.0.0.1", "--port", "8188"])
    time.sleep(25)  # warmup

    with open("prompts.txt") as f:
        prompts = [l.strip() for l in f if l.strip() and not l.startswith("#")]

    api = "http://127.0.0.1:8188/prompt"
    made = 0
    i = 0
    while made < args.count:
        p = prompts[i % len(prompts)]
        i += 1
        payload = {
            "prompt": {
                "3": {"class_type": "KSampler", "inputs": {
                    "seed": i*1000, "steps": 20, "cfg": 7.0,
                    "sampler_name": "euler", "scheduler": "normal", "denoise": 1.0,
                    "model": ["4", 0], "positive": ["6", 0], "negative": ["7", 0],
                    "latent_image": ["5", 0]}},
                "4": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"}},
                "5": {"class_type": "EmptyLatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
                "6": {"class_type": "CLIPTextEncode", "inputs": {"text": p, "clip": ["4", 1]}},
                "7": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry, low quality, watermark", "clip": ["4", 1]}},
                "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["4", 2]}},
                "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": f"art_{i:04d}"}},
            }
        }
        try:
            req = urllib.request.Request(api, data=json.dumps(payload).encode(),
                                          headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=30)
            made += 1
            time.sleep(3)
        except Exception as e:
            print("WARN", e)
            time.sleep(5)
    proc.terminate()
    print(f"Generated {made} images in {args.out}")

if __name__ == "__main__":
    main()
