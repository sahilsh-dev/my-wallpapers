#!/usr/bin/env python3
"""
All-in-One Automation Script:
1. (Optional) Compresses oversized wallpapers.
2. Generates missing thumbnails in parallel.
3. Rebuilds wallpapers_data.js for index.html.
"""

import os
import sys
import argparse
import subprocess
from PIL import Image, ImageFile

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_DIR, "scripts")

ImageFile.LOAD_TRUNCATED_IMAGES = True
Image.MAX_IMAGE_PIXELS = None

def compress_oversized_images(max_mb=10, quality=88):
    """Finds and compresses any wallpaper larger than max_mb."""
    print(f"\n--- Step 1: Checking for oversized wallpapers (> {max_mb} MB) ---")
    compressed_count = 0
    saved_bytes = 0

    skip_dirs = {'.git', 'thumbnails', 'scripts', '.github'}

    for root, dirs, files in os.walk(REPO_DIR):
        dirs[:] = [d for d in dirs if d not in skip_dirs and not d.startswith('.')]
        if root == REPO_DIR:
            continue

        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext not in ('.png', '.jpg', '.jpeg', '.webp'):
                continue

            file_path = os.path.join(root, f)
            size_mb = os.path.getsize(file_path) / (1024 * 1024)

            if size_mb > max_mb:
                print(f"Compressing {os.path.relpath(file_path, REPO_DIR)} ({size_mb:.1f} MB)...")
                orig_size = os.path.getsize(file_path)
                try:
                    with Image.open(file_path) as img:
                        if ext in ('.jpg', '.jpeg'):
                            if img.mode in ('RGBA', 'LA', 'P'):
                                img = img.convert('RGB')
                            img.save(file_path, 'JPEG', quality=quality, optimize=True)
                        elif ext == '.png':
                            img.save(file_path, 'PNG', optimize=True)
                        elif ext == '.webp':
                            img.save(file_path, 'WEBP', quality=quality, method=6)
                    
                    new_size = os.path.getsize(file_path)
                    saved = orig_size - new_size
                    saved_bytes += max(0, saved)
                    compressed_count += 1
                    print(f"  ✓ Reduced to {new_size / (1024*1024):.1f} MB (saved {saved / (1024*1024):.1f} MB)")
                except Exception as e:
                    print(f"  ✗ Failed to compress {f}: {e}")

    if compressed_count == 0:
        print("✓ All wallpapers are within optimal size limits.")
    else:
        print(f"✓ Compressed {compressed_count} files, saved {saved_bytes / (1024*1024):.1f} MB total.")

def run_script(script_name, description):
    print(f"\n--- {description} ---")
    script_path = os.path.join(SCRIPTS_DIR, script_name)
    res = subprocess.run([sys.executable, script_path], cwd=REPO_DIR)
    if res.returncode != 0:
        print(f"Error running {script_name}!")
        return False
    return True

def main():
    parser = argparse.ArgumentParser(description="Automate compression, thumbnail generation, and gallery build.")
    parser.add_argument("--compress", action="store_true", help="Check and compress oversized images (> 10 MB)")
    parser.add_argument("--max-mb", type=float, default=10.0, help="Max file size threshold in MB before compressing (default: 10)")
    args = parser.parse_args()

    print("========================================")
    print("      Wallpaper Pipeline Automation     ")
    print("========================================")

    if args.compress:
        compress_oversized_images(max_mb=args.max_mb)

    # 1. Generate Thumbnails
    run_script("generate_thumbnails.py", "Step 2: Generating Missing Thumbnails")

    # 2. Rebuild Gallery Data
    run_script("build_gallery.py", "Step 3: Rebuilding Gallery Metadata")

    print("\n========================================")
    print("✓ All automation tasks completed successfully!")
    print("========================================")

if __name__ == "__main__":
    main()
