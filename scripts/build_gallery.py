#!/usr/bin/env python3
"""
Builds or refreshes wallpapers_data.js for index.html gallery.
"""
import os
import json

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_FILE = os.path.join(REPO_DIR, "wallpapers_data.js")
SKIP_DIRS = {'.git', 'thumbnails', 'scripts', '.system_generated', '__pycache__'}

def build_data():
    items = []
    for entry in sorted(os.listdir(REPO_DIR)):
        cat_dir = os.path.join(REPO_DIR, entry)
        if entry.startswith('.') or not os.path.isdir(cat_dir) or entry in SKIP_DIRS:
            continue
        
        for f in sorted(os.listdir(cat_dir)):
            if f.startswith('.'):
                continue
            rel_path = f"{entry}/{f}"
            thumb_path = f"thumbnails/{entry}/{f}"
            items.append({
                "name": f,
                "cat": entry,
                "path": rel_path,
                "thumb": thumb_path
            })

    items.sort(key=lambda x: (x['cat'], x['name']))

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as out:
        out.write('// Auto-generated wallpaper metadata for index.html gallery\n')
        out.write('const WALLPAPERS_DATA = ' + json.dumps(items, ensure_ascii=False) + ';\n')

    print(f"✓ Built {OUTPUT_FILE} with {len(items)} wallpapers.")

if __name__ == "__main__":
    build_data()
