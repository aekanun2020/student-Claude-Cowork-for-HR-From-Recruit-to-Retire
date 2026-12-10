#!/bin/bash
# ตรวจความพร้อมของเครื่องก่อนวันอบรม (Mac):  ./check-ready.sh
# ไม่แก้ไขอะไรในเครื่อง ตรวจอย่างเดียว
cd "$(dirname "$0")" || exit 1
PASS=0; WARN=0; FAIL=0
ok()   { echo "  [ผ่าน]    $1"; PASS=$((PASS+1)); }
warn() { echo "  [ควรแก้]  $1"; echo "            -> $2"; WARN=$((WARN+1)); }
fail() { echo "  [ไม่ผ่าน] $1"; echo "            -> $2"; FAIL=$((FAIL+1)); }

echo "== เครื่อง =="
RAM=$(( $(sysctl -n hw.memsize) / 1073741824 ))
if [ "$RAM" -ge 16 ]; then ok "RAM $RAM GB"
elif [ "$RAM" -ge 8 ]; then warn "RAM $RAM GB (ใช้ได้ แต่ควรปิดโปรแกรมอื่นระหว่างทำ Lab)" "ปิดเบราว์เซอร์และโปรแกรมที่ไม่ใช้ก่อนเริ่ม Lab"
else fail "RAM $RAM GB น้อยกว่า 8 GB" "แจ้งผู้ประสานงานเพื่อขอใช้เครื่องอื่น"; fi
DISK=$(df -g . | awk 'NR==2{print $4}')
if [ "$DISK" -ge 15 ]; then ok "พื้นที่ว่าง $DISK GB"
else fail "พื้นที่ว่าง $DISK GB น้อยกว่า 15 GB" "ลบไฟล์ที่ไม่ใช้ให้มีพื้นที่ว่างอย่างน้อย 15 GB"; fi

echo "== Docker Desktop =="
if ! command -v docker >/dev/null 2>&1; then
  fail "ยังไม่ได้ติดตั้ง Docker Desktop" "ติดตั้งจาก https://www.docker.com/products/docker-desktop/"
elif ! docker info >/dev/null 2>&1; then
  fail "ติดตั้ง Docker แล้ว แต่ยังไม่ได้เปิด" "เปิดแอป Docker Desktop รอจนไอคอนวาฬหยุดขยับ แล้วรันสคริปต์นี้ใหม่"
else
  ok "Docker ทำงานอยู่ ($(docker --version | cut -d, -f1))"
  if docker compose version >/dev/null 2>&1; then ok "Docker Compose พร้อม"
  else fail "ไม่พบ docker compose" "อัปเดต Docker Desktop เป็นรุ่นล่าสุด"; fi
  DMEM=$(( $(docker info --format '{{.MemTotal}}') / 1073741824 ))
  if [ "$DMEM" -ge 4 ]; then ok "Docker ได้รับหน่วยความจำ $DMEM GB"
  else warn "Docker ได้รับหน่วยความจำ $DMEM GB น้อยกว่า 4 GB" "Docker Desktop > Settings > Resources > Memory ตั้งเป็น 4 GB ขึ้นไป"; fi
fi

echo "== Node.js =="
if command -v node >/dev/null 2>&1; then
  NV=$(node --version | sed 's/^v//' | cut -d. -f1)
  if [ "$NV" -ge 18 ]; then ok "Node.js $(node --version)"
  else fail "Node.js $(node --version) เก่ากว่ารุ่น 18" "ติดตั้งรุ่น LTS จาก https://nodejs.org/"; fi
  command -v npx >/dev/null 2>&1 && ok "npx พร้อม" || fail "ไม่พบ npx" "ติดตั้ง Node.js ใหม่จาก https://nodejs.org/"
else
  fail "ยังไม่ได้ติดตั้ง Node.js" "ติดตั้งรุ่น LTS จาก https://nodejs.org/"
fi

echo "== Claude Desktop =="
if [ -d "/Applications/Claude.app" ] || [ -d "$HOME/Applications/Claude.app" ]; then ok "ติดตั้ง Claude Desktop แล้ว"
else fail "ไม่พบ Claude Desktop" "ติดตั้งจาก https://claude.ai/download แล้วล็อกอินด้วยบัญชี Pro หรือ Team"; fi
CFG="$HOME/Library/Application Support/Claude/claude_desktop_config.json"
if [ -f "$CFG" ] && grep -q '"hr-database"' "$CFG" && grep -q '"hr-documents"' "$CFG"; then ok "ตั้งค่า hr-database และ hr-documents ใน Claude Desktop แล้ว"
else echo "  [ข้อมูล]  ยังไม่ได้ต่อ Claude Desktop กับ Lab (รัน ./connect-claude.sh ตามขั้นตอนที่ 5 ของคู่มือเตรียมเครื่อง)"; fi

echo "== Port =="
OURS=$(docker ps --filter name=hr-lab- --format '{{.Names}}' 2>/dev/null | wc -l | tr -d ' ')
for P in 1433 9000 8000; do
  if lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null 2>&1; then
    if [ "$OURS" -gt 0 ]; then ok "port $P ใช้โดยชุด Lab ที่กำลังรันอยู่"
    else warn "port $P ถูกโปรแกรมอื่นใช้อยู่" "ปิดโปรแกรมนั้น หรือแจ้งวิทยากรเพื่อเปลี่ยน port ในไฟล์ .env"; fi
  else ok "port $P ว่าง"; fi
done

echo "== อินเทอร์เน็ต =="
for U in https://registry-1.docker.io/v2/ https://mcr.microsoft.com/v2/ https://registry.ollama.ai/ https://registry.npmjs.org/mcp-remote; do
  H=$(echo "$U" | cut -d/ -f3)
  C=$(curl -s -o /dev/null -m 10 -w '%{http_code}' "$U")
  if [ "$C" != "000" ]; then ok "เข้าถึง $H ได้"
  else warn "เข้าถึง $H ไม่ได้" "ตรวจอินเทอร์เน็ต หรือแจ้งฝ่ายไอทีว่าเครือข่ายบล็อกเว็บนี้"; fi
done

echo "== ชุด Lab =="
if [ "$OURS" -gt 0 ]; then
  for P in 9000 8000; do
    if curl -s -m 5 "http://localhost:$P/health" | grep -q healthy; then ok "บริการที่ port $P ตอบ healthy"
    else warn "บริการที่ port $P ยังไม่พร้อม" "รอ 1-2 นาทีแล้วลองใหม่ หรือดู docker compose logs"; fi
  done
elif docker image inspect hr-lab-hr-database hr-lab-hr-documents >/dev/null 2>&1; then
  ok "ดาวน์โหลดและเตรียมชุด Lab ไว้แล้ว (ตอนนี้หยุดอยู่ เริ่มด้วย ./start.sh)"
else
  warn "ยังไม่เคยรันชุด Lab บนเครื่องนี้" "รัน ./start.sh หนึ่งครั้งก่อนวันอบรม เพื่อดาวน์โหลดล่วงหน้าประมาณ 6 GB"
fi

echo
echo "สรุป: ผ่าน $PASS  ควรแก้ $WARN  ไม่ผ่าน $FAIL"
if [ "$FAIL" -gt 0 ]; then echo "ยังไม่พร้อม: แก้รายการ [ไม่ผ่าน] แล้วรันสคริปต์นี้อีกครั้ง"; exit 1
elif [ "$WARN" -gt 0 ]; then echo "ใช้งานได้ แต่ควรแก้รายการ [ควรแก้] ก่อนวันอบรม"; exit 0
else echo "เครื่องพร้อมสำหรับวันอบรม"; exit 0; fi
