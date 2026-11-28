#!/usr/bin/env bash
# Installs a git pre-commit hook that automatically runs sync.py before committing.

HOOK_FILE=".git/hooks/pre-commit"

cat << 'EOF' > "$HOOK_FILE"
#!/usr/bin/env bash
echo "⚡ Running wallpaper sync pre-commit hook..."
python3 scripts/sync.py

# Stage any newly generated thumbnails or updated gallery data
git add thumbnails/ wallpapers_data.js
EOF

chmod +x "$HOOK_FILE"
echo "✓ Pre-commit hook installed successfully! Thumbnails and metadata will now be auto-generated whenever you commit."
