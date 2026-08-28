#!/usr/bin/env python3
"""Push generated originals to Server 3 via its WebSocket terminal (inbound only).
Server 3 has no outbound net, so we open the WS and `cat > file` the bytes.
Minimal base64 transfer to survive the terminal channel.
"""
import argparse, glob, os, base64, time, websocket, ssl

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ws", required=True)
    ap.add_argument("--dir", required=True)
    args = ap.parse_args()

    imgs = glob.glob(os.path.join(args.dir, "*.png"))[:50]  # cap backup size
    ws = websocket.create_connection(args.ws, sslopt={"cert_reqs": ssl.CERT_NONE}, timeout=20)
    time.sleep(1)
    for img in imgs:
        name = os.path.basename(img)
        data = base64.b64encode(open(img, "rb").read()).decode()
        ws.send(f"mkdir -p /root/backup && base64 -d > /root/backup/{name} <<'EOF'\n{data}\nEOF\n")
        time.sleep(1)
    ws.close()
    print(f"Backed up {len(imgs)} images to Server 3")

if __name__ == "__main__":
    main()
