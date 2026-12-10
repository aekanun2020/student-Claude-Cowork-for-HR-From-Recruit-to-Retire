#!/bin/bash
# ล้างเอกสารทั้งหมดออกจากคลังความรู้ (RAG) เพื่อเริ่มนำเข้าใหม่ — ไฟล์ในโฟลเดอร์ hr-documents ไม่ถูกลบ
cd "$(dirname "$0")/.." || exit 1
docker exec hr-lab-documents-mcp curl -s -X DELETE http://qdrant:6333/collections/documentation >/dev/null
docker compose restart hr-documents
echo "ล้างคลังเอกสารแล้ว สั่ง Claude ให้นำเข้าเอกสารใหม่ได้เลย"
