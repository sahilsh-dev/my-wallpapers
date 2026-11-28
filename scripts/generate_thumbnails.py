#!/usr/bin/env python3
"""
Thumbnail Generator for Wallpapers Repository.

Generates optimized preview thumbnails for all wallpapers across all categories,
preserving the folder structure and handling various image formats (PNG, JPG, GIF, WebP).
Uses multiprocessing for ultra-fast parallel generation.
"""

import os
import sys
import argparse
import time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
from PIL import Image, ImageFile

# Handle slightly truncated or large images safely
ImageFile.LOAD_TRUNCATED_IMAGES = True
Image.MAX_IMAGE_PIXELS = None  # Allow processing huge 4K/8K images without DecompressionBombWarning

VALID_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp', '.gif'}
SKIP_DIRS = {'.git', 'thumbnails', 'scripts', '.system_generated', '__pycache__'}

def process_image(rel_path, src_path, dest_path, max_size, quality, force):
    """Generates a thumbnail for a single image."""
    try:
        # Skip if already exists and newer than source
        if not force and os.path.exists(dest_path):
            if os.path.getmtime(dest_path) >= os.path.getmtime(src_path):
                return (rel_path, "skipped", None)

        os.makedirs(os.path.dirname(dest_path), exist_ok=True)

        with Image.open(src_path) as img:
            # For animated GIFs or multi-frame images, take the first frame
            if getattr(img, "is_animated", False):
                img.seek(0)

            # Preserve aspect ratio while scaling to fit within max_size x max_size
            img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)

            ext = os.path.splitext(dest_path)[1].lower()

            if ext in ('.jpg', '.jpeg'):
                # JPEG doesn't support alpha channel; composite on white or convert
                if img.mode in ('RGBA', 'LA', 'P'):
                    bg = Image.new("RGB", img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert("RGBA")
                    if img.mode in ('RGBA', 'LA'):
                        bg.paste(img, mask=img.split()[-1])
                        img = bg
                    else:
                        img = img.convert("RGB")
                img.save(dest_path, "JPEG", quality=quality, optimize=True)
            elif ext == '.webp':
                img.save(dest_path, "WEBP", quality=quality, method=4)
            elif ext == '.png':
                img.save(dest_path, "PNG", optimize=True)
            elif ext == '.gif':
                img.save(dest_path, "GIF", optimize=True)
            else:
                # Fallback format for extensionless files (e.g. quote, robo)
                if img.mode in ('RGBA', 'LA', 'P'):
                    img = img.convert("RGB")
                img.save(dest_path, "JPEG", quality=quality, optimize=True)

        return (rel_path, "success", None)
    except Exception as e:
        return (rel_path, "error", str(e))

def find_wallpaper_files(input_dir):
    """Discovers all image files across category folders."""
    wallpaper_files = []
    input_path = Path(input_dir).resolve()

    for root, dirs, files in os.walk(input_path):
        # Exclude ignored directories
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith('.')]
        
        rel_root = os.path.relpath(root, input_path)
        if rel_root == '.':
            # Skip root files unless they are images (e.g. README is skipped)
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in VALID_EXTENSIONS:
                    wallpaper_files.append(f)
        else:
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in VALID_EXTENSIONS or f in ('quote', 'robo'):
                    wallpaper_files.append(os.path.join(rel_root, f))

    return sorted(wallpaper_files)

def main():
    parser = argparse.ArgumentParser(description="Generate thumbnails for wallpapers in parallel.")
    parser.add_argument("--input-dir", "-i", default=".", help="Base repository directory (default: current directory)")
    parser.add_argument("--output-dir", "-o", default="thumbnails", help="Directory to save thumbnails (default: thumbnails/)")
    parser.add_argument("--max-size", "-s", type=int, default=400, help="Maximum width/height in pixels (default: 400)")
    parser.add_argument("--quality", "-q", type=int, default=85, help="JPEG/WebP quality (default: 85)")
    parser.add_argument("--workers", "-w", type=int, default=os.cpu_count() or 4, help="Number of worker processes (default: CPU cores)")
    parser.add_argument("--force", "-f", action="store_true", help="Force regenerate existing thumbnails")
    parser.add_argument("--dry-run", action="store_true", help="List files to process without generating")
    args = parser.parse_args()

    input_dir = os.path.abspath(args.input_dir)
    output_dir = os.path.abspath(args.output_dir)

    print("=== Wallpaper Thumbnail Generator ===")
    print(f"Input directory:  {input_dir}")
    print(f"Output directory: {output_dir}")
    print(f"Thumbnail size:   max {args.max_size}x{args.max_size} px")
    print(f"Quality:          {args.quality}%")
    print(f"Workers:          {args.workers} parallel processes")
    print(f"Force overwrite:  {args.force}\n")

    files = find_wallpaper_files(input_dir)
    total_files = len(files)
    print(f"Found {total_files} wallpaper files to process.")

    if args.dry_run:
        print("\n[Dry Run] Sample files that would be processed:")
        for f in files[:20]:
            print(f"  {f} -> {os.path.join(args.output_dir, f)}")
        return

    if total_files == 0:
        print("No image files found.")
        return

    tasks = []
    for rel_path in files:
        src = os.path.join(input_dir, rel_path)
        dest = os.path.join(output_dir, rel_path)
        tasks.append((rel_path, src, dest))

    start_time = time.time()
    processed = 0
    skipped = 0
    errors = 0

    print(f"\nProcessing {total_files} images with {args.workers} workers...")

    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(process_image, rel, src, dest, args.max_size, args.quality, args.force): rel
            for rel, src, dest in tasks
        }

        for future in as_completed(futures):
            rel_path, status, err_msg = future.result()
            processed += 1

            if status == "skipped":
                skipped += 1
            elif status == "error":
                errors += 1
                print(f"\n[Error] {rel_path}: {err_msg}")

            # Print progress every 50 files or on the last file
            if processed % 50 == 0 or processed == total_files:
                pct = (processed / total_files) * 100
                elapsed = time.time() - start_time
                speed = processed / elapsed if elapsed > 0 else 0
                sys.stdout.write(f"\rProgress: [{processed}/{total_files}] ({pct:.1f}%) | Speed: {speed:.1f} img/s")
                sys.stdout.flush()

    total_time = round(time.time() - start_time, 2)
    new_generated = processed - skipped - errors

    print("\n\n=== Thumbnail Generation Complete ===")
    print(f"Total processed:  {processed}")
    print(f"Newly generated:  {new_generated}")
    print(f"Skipped (cached): {skipped}")
    print(f"Errors:           {errors}")
    print(f"Total time:       {total_time}s")
    if processed > 0:
        print(f"Average speed:    {processed / total_time:.1f} images/second")

if __name__ == "__main__":
    main()
