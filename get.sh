#!/bin/sh
# Installation / mise a jour depuis GitHub, directement sur la Cardputer :
#   curl -fsSL https://raw.githubusercontent.com/JulienBidouille/cz-python-template/main/get.sh | sh
set -e
REPO="JulienBidouille/cz-python-template"   # <-- ton depot GitHub (public)
BRANCH="main"

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
echo "Telechargement de $REPO ($BRANCH)..."
curl -fsSL "https://github.com/$REPO/archive/refs/heads/$BRANCH.tar.gz" \
  | tar xz -C "$TMP" --strip-components=1
cd "$TMP"
sh build_deb.sh
sudo apt install -y --reinstall ./dist/*_all.deb
systemctl --user restart APPLaunch
echo "Installe. L'icone est dans le lanceur."
