#!/usr/bin/env bash
# 1-Command Installer & Launcher for Tela Studio Pro on Linux / Ubuntu / RunPod / Vast.ai
# Usage: curl -fsSL https://raw.githubusercontent.com/pong159/Tela-Studio-Pro-Portable/main/install_linux.sh | bash
set -euo pipefail

TARGET_DIR="${TELA_INSTALL_DIR:-$PWD/Tela_studio_pro_portable}"
PKG_URL="https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest/download/Tela_studio_pro_linux.tar.gz"

echo "============================================================"
echo "  Installing Tela Studio Pro (Linux / Cloud GPU Edition)"
echo "  Target folder: $TARGET_DIR"
echo "============================================================"

TMP_ARCHIVE="/tmp/Tela_studio_pro_linux_$$.tar.gz"
if command -v curl >/dev/null 2>&1; then
  curl -fL --progress-bar -o "$TMP_ARCHIVE" "$PKG_URL"
else
  wget --show-progress -O "$TMP_ARCHIVE" "$PKG_URL"
fi

PARENT_DIR="$(dirname "$TARGET_DIR")"
mkdir -p "$PARENT_DIR"
tar -xzf "$TMP_ARCHIVE" -C "$PARENT_DIR"
rm -f "$TMP_ARCHIVE"

cd "$PARENT_DIR/Tela_studio_pro_portable"
chmod +x Start_Tela_Studio_Pro.sh Setup_and_Check_System.sh Stop_Tela_Studio_Pro.sh
echo "[OK] Installed into: $(pwd)"
exec ./Start_Tela_Studio_Pro.sh
