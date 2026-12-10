#!/bin/bash
# ต่อ Claude Desktop กับชุด Lab (Mac):  ./connect-claude.sh
# เอาออก:  ./connect-claude.sh --remove
cd "$(dirname "$0")" || exit 1
if ! command -v node >/dev/null 2>&1; then
  echo "ไม่พบ Node.js กรุณาติดตั้งรุ่น LTS จาก https://nodejs.org/ แล้วรันใหม่"; exit 1
fi
node tools/connect-claude.js "$@"
