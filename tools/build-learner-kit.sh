#!/bin/bash
# สร้างชุดแจกผู้เรียนจากสิ่งที่ commit แล้ว:  ./tools/build-learner-kit.sh
# ผลลัพธ์อยู่ในโฟลเดอร์ dist/ (ไม่ถูก commit)
#   - hr-lab-kit.zip        Lab Kit ที่ไม่มีโฟลเดอร์ instructor/ (อยู่ใน repo ส่วนตัวแยก) และตัด notes/ ออก พร้อม Lab Sheet แบบ PDF ในโฟลเดอร์ handouts/
#   - Lab-0-Before-Class.pdf  คู่มือเตรียมเครื่อง สำหรับส่งล่วงหน้าแยกต่างหาก
#   - Lab-Sheets.pdf          Lab Sheet ของ Lab 1-5 สำหรับพิมพ์แจก
# ต้องมี: git, Python 3 พร้อมแพ็กเกจ markdown, Google Chrome (macOS)
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -n "$(git status --porcelain)" ]; then echo "มีไฟล์ที่ยังไม่ได้ commit: ชุดแจกสร้างจาก commit ล่าสุด จึงจะไม่รวมการแก้ไขเหล่านี้" >&2; fi
REV=$(git rev-parse --short HEAD)
OUT="$PWD/dist"; STAGE=$(mktemp -d); KIT="$STAGE/hr-lab-kit"
rm -rf "$OUT"; mkdir -p "$OUT" "$KIT"
git archive --worktree-attributes HEAD | tar -x -C "$KIT"            # instructor/ ไม่อยู่ใน repo นี้ ส่วน .gitattributes export-ignore ตัด notes/ ออก

for forbidden in instructor notes; do
  if [ -e "$KIT/$forbidden" ] || grep -rqs "$forbidden/" "$KIT/README.md" "$KIT/labs"; then echo "พบ $forbidden ในชุดแจก หยุดการสร้าง" >&2; exit 1; fi
done

mkdir -p "$KIT/handouts"
python3 tools/md_to_pdf.py "$KIT/handouts/Lab-0-Before-Class.pdf" "เตรียมเครื่องก่อนวันอบรม" "$KIT/labs/lab-0-before-class.md"
python3 tools/md_to_pdf.py "$KIT/handouts/Lab-Sheets.pdf" "Lab Sheet — Claude Cowork for HR" \
  "$KIT/labs/README.md" "$KIT/labs/lab-1-setup-and-first-win.md" "$KIT/labs/lab-2-recruitment-workflow.md" \
  "$KIT/labs/lab-3-onboarding-and-development.md" "$KIT/labs/lab-4-people-management.md" "$KIT/labs/lab-5-capstone.md"
cp "$KIT/handouts/"*.pdf "$OUT/"
echo "$REV" > "$KIT/VERSION"
(cd "$STAGE" && zip -qr "$OUT/hr-lab-kit.zip" hr-lab-kit -x '*.DS_Store')
rm -rf "$STAGE"
echo "สร้างชุดแจกจาก commit $REV:"; ls -lh "$OUT" | awk 'NR>1{print "  " $5 "\t" $9}'
