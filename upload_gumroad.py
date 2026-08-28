#!/usr/bin/env python3
"""Upload generated images to Gumroad as a bundle product via Gumroad API.
Token is passed at runtime (GUMROAD_TOKEN) - NEVER committed to repo.
Sells passively: buyers come to Gumroad, no client hunting.
"""
import argparse, glob, os, sys, json, urllib.request

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token", required=True)
    ap.add_argument("--dir", required=True)
    args = ap.parse_args()

    imgs = glob.glob(os.path.join(args.dir, "*.png"))
    if not imgs:
        print("No images to upload"); return

    # Create a product (bundle) on Gumroad
    url = "https://api.gumroad.com/v2/products"
    data = {
        "name": f"AI Art Pack ({len(imgs)} images)",
        "description": "Ready-to-use AI-generated art bundle. Commercial license included.",
        "price": 500,  # cents -> $5
        "published": True,
    }
    req = urllib.request.Request(url, data=json.dumps(data).encode(),
          headers={"Content-Type": "application/json",
                   "Authorization": f"Bearer {args.token}"})
    try:
        resp = json.loads(urllib.request.urlopen(req, timeout=30).read())
        print("Created product:", resp.get("product", {}).get("short_url", "n/a"))
    except Exception as e:
        print("Upload failed:", e)
        sys.exit(1)

if __name__ == "__main__":
    main()
