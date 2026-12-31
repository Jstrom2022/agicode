#!/bin/bash
set -euo pipefail

# 增量同步 agicode-desktop 的前端渲染资源与服务端脚本到 AgiCode.app/Contents/Resources/
# 保持单数据源（agicode-desktop/app/dist/renderer 与 agicode-desktop/resources），并排除 Windows 专有二进制。

DESKTOP_ROOT="$(cd "${PROJECT_DIR}/.." && pwd)"
RENDERER_SRC="${DESKTOP_ROOT}/app/dist/renderer/"
RESOURCES_SRC="${DESKTOP_ROOT}/resources/"
APP_RES_DST="${TARGET_BUILD_DIR}/${UNLOCALIZED_RESOURCES_FOLDER_PATH}"

if [ ! -d "${RENDERER_SRC}" ]; then
  echo "error: AgiCode renderer directory not found at ${RENDERER_SRC}" >&2
  exit 1
fi

if [ ! -d "${RESOURCES_SRC}" ]; then
  echo "error: AgiCode resources directory not found at ${RESOURCES_SRC}" >&2
  exit 1
fi

mkdir -p "${APP_RES_DST}/renderer" "${APP_RES_DST}/server"

rsync -a --delete \
  --exclude '.DS_Store' \
  "${RENDERER_SRC}" "${APP_RES_DST}/renderer/"

rsync -a --delete \
  --exclude '.DS_Store' \
  --exclude '*.exe' \
  --exclude '*.ico' \
  --exclude 'native/win32-*' \
  --exclude 'native/node-pty/prebuilds/win32-*' \
  "${RESOURCES_SRC}" "${APP_RES_DST}/server/"

# 如果打包者预先放置了 macOS node 二进制到 agicode-desktop/macos/Vendor/node，则一并打入 Bundle，支持无系统 Node 环境运行
VENDOR_NODE="${PROJECT_DIR}/Vendor/node"
if [ -x "${VENDOR_NODE}" ]; then
  mkdir -p "${APP_RES_DST}/bin"
  cp -f "${VENDOR_NODE}" "${APP_RES_DST}/bin/node"
  chmod +x "${APP_RES_DST}/bin/node"
fi

cat > "${APP_RES_DST}/agicode-xcode-build.json" <<EOF
{
  "product": "AgiCode",
  "shell": "native-macos-wkwebview",
  "version": "${MARKETING_VERSION:-1.0.1}",
  "build": "${CURRENT_PROJECT_VERSION:-1000001}",
  "configuration": "${CONFIGURATION:-Debug}"
}
EOF
