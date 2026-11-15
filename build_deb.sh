#!/bin/sh
# Construit dist/<APP_ID>_<VERSION>_all.deb a partir de src/, assets/, app.env et VERSION.
# A lancer sur la Cardputer (ou tout Linux avec dpkg-deb).
set -e
cd "$(dirname "$0")"
eval "$(tr -d '\r' < app.env)"          # tolere les fins de ligne Windows
V=$(tr -d ' \r\n' < VERSION)
ROOT=build/$APP_ID
SHARE=/usr/share/APPLaunch/share/$APP_ID

rm -rf build && mkdir -p "$ROOT/DEBIAN" dist

# Code + ressources de l'appli
mkdir -p "$ROOT$SHARE"
cp -r src/. "$ROOT$SHARE/"
cp -r assets "$ROOT$SHARE/assets"
find "$ROOT$SHARE" -name '__pycache__' -prune -exec rm -rf {} +

# Lanceur executable (Exec du .desktop)
mkdir -p "$ROOT/usr/share/APPLaunch/bin"
cat > "$ROOT/usr/share/APPLaunch/bin/$APP_ID" <<LAUNCH
#!/bin/sh
cd $SHARE
exec /usr/bin/python3 $SHARE/main.py "\$@"
LAUNCH
chmod 755 "$ROOT/usr/share/APPLaunch/bin/$APP_ID"

# Icone + fiche pour le lanceur APPLaunch
install -D -m 644 assets/icon.png "$ROOT/usr/share/APPLaunch/share/images/$APP_ID.png"
mkdir -p "$ROOT/usr/share/APPLaunch/applications"
cat > "$ROOT/usr/share/APPLaunch/applications/$APP_ID.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=$APP_NAME
Comment=$APP_DESC
Exec=/usr/share/APPLaunch/bin/$APP_ID
Terminal=false
Sysplause=true
Icon=share/images/$APP_ID.png
Categories=Utility;
StartupNotify=false
DESK

# Metadonnees Debian
cat > "$ROOT/DEBIAN/control" <<CTRL
Package: $APP_ID
Version: $V
Architecture: all
Maintainer: $MAINTAINER
Depends: python3, python3-numpy, python3-pil
Section: misc
Priority: optional
Description: $APP_DESC
CTRL

dpkg-deb --root-owner-group --build "$ROOT" "dist/${APP_ID}_${V}_all.deb" >/dev/null
rm -rf build
echo "OK : dist/${APP_ID}_${V}_all.deb"
echo "Installer : sudo apt install ./dist/${APP_ID}_${V}_all.deb && systemctl --user restart APPLaunch"
