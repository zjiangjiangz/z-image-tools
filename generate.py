"""
Z-Image-Turbo text-to-image via ComfyUI + GPU.
Starts ComfyUI server, sends workflow, saves result.

Usage:
  python generate.py -p "a cute cat" [-o output.png] [--steps 8]
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
import urllib.parse

COMFYUI_DIR = os.environ.get("COMFYUI_DIR", "./ComfyUI")
PORT = int(os.environ.get("COMFYUI_PORT", "8188"))
OUTPUT_DIR = os.environ.get("IMAGE_OUTPUT_DIR", "./图片输出")


def wait_for_server(timeout=120):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/system_stats", timeout=2)
            return True
        except Exception:
            time.sleep(1)
    return False


def ensure_server():
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{PORT}/system_stats", timeout=2)
        return
    except Exception:
        pass
    print("Starting ComfyUI server...")
    subprocess.Popen(
        [sys.executable, "main.py", "--listen", "127.0.0.1", "--port", str(PORT)],
        cwd=COMFYUI_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    if not wait_for_server(120):
        print("ERROR: ComfyUI failed to start", file=sys.stderr)
        sys.exit(1)
    print("ComfyUI ready")


def build_workflow(prompt, width=1024, height=1024, steps=8, seed=42):
    return {
        "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "z-image-turbo-Q4_K_S.gguf"}},
        "2": {"class_type": "CLIPLoaderGGUF", "inputs": {"clip_name": "Qwen3-4B-Instruct-2507-Q4_K_M.gguf", "type": "qwen_image"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "5": {"class_type": "EmptyLatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}},
        "6": {"class_type": "KSampler", "inputs": {
            "model": ["1", 0], "positive": ["4", 0], "negative": ["9", 0],
            "latent_image": ["5", 0], "seed": seed, "steps": steps, "cfg": 1.0,
            "sampler_name": "euler", "scheduler": "normal", "denoise": 1.0}},
        "7": {"class_type": "VAEDecode", "inputs": {"samples": ["6", 0], "vae": ["3", 0]}},
        "8": {"class_type": "SaveImage", "inputs": {"images": ["7", 0], "filename_prefix": "z_image"}},
        "9": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
    }


def generate(prompt, output, steps=8, width=1024, height=1024, seed=None):
    ensure_server()
    if seed is None:
        seed = int(time.time() * 1000) % (2**32)

    workflow = build_workflow(prompt, width, height, steps, seed)
    print(f"Prompt: {prompt}")
    print(f"Size: {width}x{height}, Steps: {steps}, Seed: {seed}")

    data = json.dumps({"prompt": workflow}).encode()
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/prompt",
        data=data, headers={"Content-Type": "application/json"})
    resp = urllib.request.urlopen(req)
    prompt_id = json.loads(resp.read())["prompt_id"]

    t0 = time.time()
    timeout = steps * 30 + 60  # generous timeout
    while time.time() - t0 < timeout:
        time.sleep(0.5)
        hist = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/history/{prompt_id}").read())
        if prompt_id in hist:
            for nid, out in hist[prompt_id]["outputs"].items():
                if "images" in out:
                    img = out["images"][0]
                    params = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img["subfolder"], "type": "output"})
                    img_data = urllib.request.urlopen(f"http://127.0.0.1:{PORT}/view?{params}").read()

                    os.makedirs(os.path.dirname(output) if os.path.dirname(output) else OUTPUT_DIR, exist_ok=True)
                    with open(output, "wb") as f:
                        f.write(img_data)

                    elapsed = time.time() - t0
                    print(f"Done in {elapsed:.1f}s -> {output} ({len(img_data)/1024:.0f}KB)")
                    return
    print("ERROR: generation timed out", file=sys.stderr)
    sys.exit(1)


def main():
    p = argparse.ArgumentParser(description="Z-Image-Turbo via ComfyUI (GPU)")
    p.add_argument("--prompt", "-p", required=True, help="Text prompt")
    p.add_argument("--output", "-o", default=None, help="Output path")
    p.add_argument("--steps", "-s", type=int, default=8)
    p.add_argument("--size", type=int, default=1024)
    p.add_argument("--width", type=int, default=None, help="Width (overrides --size)")
    p.add_argument("--height", type=int, default=None, help="Height (overrides --size)")
    p.add_argument("--seed", type=int, default=None)
    args = p.parse_args()

    w = args.width or args.size
    h = args.height or args.size

    output = args.output
    if output is None:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        ts = time.strftime("%Y%m%d_%H%M%S")
        # Use ASCII-safe tag to avoid encoding issues on Windows
        tag = "output"
        output = os.path.join(OUTPUT_DIR, f"{tag}_{ts}.png")

    generate(args.prompt, output, args.steps, w, h, args.seed)


if __name__ == "__main__":
    main()
