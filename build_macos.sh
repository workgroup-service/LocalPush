#!/usr/bin/env bash
# @author Cursor
set -euo pipefail

APP_NAME="LocalPushHost"
ICON_PNG="icons/icon-1024.png"
ICONSET_DIR=".build/${APP_NAME}.iconset"
ICON_ICNS=".build/${APP_NAME}.icns"

mkdir -p .build
rm -rf "${ICONSET_DIR}"
mkdir -p "${ICONSET_DIR}"

sips -z 16 16 "${ICON_PNG}" --out "${ICONSET_DIR}/icon_16x16.png" >/dev/null
sips -z 32 32 "${ICON_PNG}" --out "${ICONSET_DIR}/icon_16x16@2x.png" >/dev/null
sips -z 32 32 "${ICON_PNG}" --out "${ICONSET_DIR}/icon_32x32.png" >/dev/null
sips -z 64 64 "${ICON_PNG}" --out "${ICONSET_DIR}/icon_32x32@2x.png" >/dev/null
sips -z 128 128 "${ICON_PNG}" --out "${ICONSET_DIR}/icon_128x128.png" >/dev/null
sips -z 256 256 "${ICON_PNG}" --out "${ICONSET_DIR}/icon_128x128@2x.png" >/dev/null
sips -z 256 256 "${ICON_PNG}" --out "${ICONSET_DIR}/icon_256x256.png" >/dev/null
sips -z 512 512 "${ICON_PNG}" --out "${ICONSET_DIR}/icon_256x256@2x.png" >/dev/null
sips -z 512 512 "${ICON_PNG}" --out "${ICONSET_DIR}/icon_512x512.png" >/dev/null
sips -z 1024 1024 "${ICON_PNG}" --out "${ICONSET_DIR}/icon_512x512@2x.png" >/dev/null

iconutil -c icns "${ICONSET_DIR}" -o "${ICON_ICNS}"

python3 -m pip install -r requirements.txt

python3 -m PyInstaller \
  --noconfirm \
  --windowed \
  --icon "${ICON_ICNS}" \
  --name "${APP_NAME}" \
  --add-data "index.html:." \
  --add-data "icons:icons" \
  --add-data "manifest.webmanifest:." \
  --add-data "service-worker.js:." \
  main.py

echo "Build complete: dist/${APP_NAME}.app"
