# 🖼️ My Wallpapers

A curated collection of **1,285 high-resolution wallpapers** categorized by style, series, and visual theme.

---

## 📁 Repository Structure

| Folder | Description | Count |
| :--- | :--- | :---: |
| [`numbered/`](./numbered) | Numeric wallpaper collection (`01.png` - `814.jpg`) | 252 |
| [`b-series/`](./b-series) | Curated background series (`b-001.jpg` - `b-212.jpg`) | 212 |
| [`wallhaven/`](./wallhaven) | Wallhaven high-definition collection | 205 |
| [`nature-landscape/`](./nature-landscape) | Mountains, oceans, sunsets, forests, gardens, and nature | 130 |
| [`anime/`](./anime) | Anime characters, Pixiv artwork, and Manga aesthetics | 109 |
| [`art-abstract/`](./art-abstract) | Abstract art, illustrations, vector art, and aesthetic graphics | 108 |
| [`city-architecture/`](./city-architecture) | Urban skylines, streets, cabins, bridges, and architecture | 68 |
| [`minimal-linux/`](./minimal-linux) | Linux, Catppuccin, Gruvbox, TokyoNight, and tech themes | 51 |
| [`bspwm-wm/`](./bspwm-wm) | Window Manager / BSPWM desktop setups | 42 |
| [`scifi-cyberpunk/`](./scifi-cyberpunk) | Cyberpunk, astronauts, space, mecha, and futuristic worlds | 41 |
| [`blurred/`](./blurred) | Soft-blurred desktop background variants | 25 |
| [`dominik-mayer/`](./dominik-mayer) | Artwork collection by artist Dominik Mayer | 23 |
| [`wallpaper-series/`](./wallpaper-series) | Series packs and Wallpaperflare desktop collections | 19 |
| **Total** | | **1,285** |

---

## 🌐 Web Gallery (`index.html`)

An interactive gallery web app is included in [`index.html`](./index.html):
- **Fast Thumbnail Grid:** Loads lightweight 400px previews with lazy loading.
- **Search & Category Filtering:** Instant search bar and category filter pills with live counts.
- **Direct Full-Res Download:** Click the ⬇️ Download button on any card or in the full-screen preview lightbox to fetch the original resolution image directly via GitHub's CDN (`raw.githubusercontent.com`).
- **Offline / Local Ready:** Works directly by opening `index.html` in your browser or deploying to GitHub Pages!

To refresh the gallery data after adding new wallpapers:
```bash
python3 scripts/build_gallery.py
```

---

## 🤖 Full Automation Pipeline

The repository provides end-to-end automation both locally and in the cloud:

### 1. Cloud Automation (GitHub Actions)
A workflow is configured in [`.github/workflows/process-wallpapers.yml`](./.github/workflows/process-wallpapers.yml):
- **On every Push / PR:** Automatically detects newly added wallpapers.
- **Auto-generates thumbnails:** Runs thumbnail generator for any missing previews.
- **Rebuilds gallery:** Re-indexes `wallpapers_data.js` and commits the changes back automatically (`[skip ci]`).
- **Deploys to GitHub Pages:** Automatically deploys `index.html` as a live web gallery!

### 2. Local Git Pre-Commit Hook
Install the pre-commit hook so you never have to think about generating thumbnails or running scripts manually:
```bash
bash scripts/install_hook.sh
```
Whenever you run `git commit`, the hook automatically generates thumbnails for new wallpapers, refreshes `wallpapers_data.js`, and stages them into your commit.

### 3. All-in-One Sync Command
```bash
# Sync thumbnails and gallery metadata
python3 scripts/sync.py

# Also check and compress oversized raw images (> 10 MB)
python3 scripts/sync.py --compress --max-mb 10
```

---

The repository includes a multithreaded script [`scripts/generate_thumbnails.py`](./scripts/generate_thumbnails.py) that generates lightweight preview thumbnails (under 400px, ~62 MB total) while preserving folder structure.

### Usage
```bash
# Generate thumbnails using all CPU cores
python3 scripts/generate_thumbnails.py

# Custom options (e.g. 300px max, 80% quality, custom output directory)
python3 scripts/generate_thumbnails.py --max-size 300 --quality 80 --output-dir previews/
```

- **Parallel Processing:** Uses multi-core processing to generate all 1,285 thumbnails in under 20 seconds.
- **Smart Caching:** Automatically skips existing thumbnails unless `--force` is specified.

---

## 🤝 How to Contribute

Contributions are welcome! If you have high-quality wallpapers you'd like to share:

1. **Fork the repository** on GitHub.
2. **Create a new branch**:
   ```bash
   git checkout -b add/my-wallpapers
   ```
3. **Add your wallpapers** to the appropriate category folder:
   - Ensure the image is high resolution (at least 1080p, preferably 1440p / 4K).
   - Use clean, descriptive filenames in kebab-case (e.g. `cyberpunk-alleyway.png`).
4. **Commit and push**:
   ```bash
   git add <category-folder>/<your-wallpaper.png>
   git commit -m "Add <name> wallpaper to <category>"
   git push origin add/my-wallpapers
   ```
5. **Open a Pull Request** against `main`.
