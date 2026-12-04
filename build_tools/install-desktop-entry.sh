#!/bin/sh
# Add Nyxel to the desktop application menu for the current user, pointing at this folder.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
applications="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
icons="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor/256x256/apps"
mkdir -p "$applications" "$icons"
cp "$here/nyxel.png" "$icons/nyxel-dicom.png"
cat > "$applications/nyxel-dicom.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Nyxel DICOM Viewer
Comment=Offline DICOM and NIfTI viewer (not for diagnostic use)
Exec="$here/Nyxel" %F
Icon=nyxel-dicom
Terminal=false
Categories=Graphics;MedicalSoftware;Science;
DESKTOP
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$applications" || true
echo "Added Nyxel to the application menu ($applications/nyxel-dicom.desktop)."
