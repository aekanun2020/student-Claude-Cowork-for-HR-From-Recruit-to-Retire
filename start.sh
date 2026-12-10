#!/bin/bash
# เริ่ม Lab ทั้งชุด (Mac / Linux):  ./start.sh
cd "$(dirname "$0")" || exit 1
if ! docker info >/dev/null 2>&1; then echo "กรุณาเปิด Docker Desktop ก่อน แล้วรันใหม่อีกครั้ง"; exit 1; fi
if docker image inspect hr-lab-hr-database hr-lab-hr-documents >/dev/null 2>&1 && docker volume inspect hr-lab_hr_ollama_data >/dev/null 2>&1; then
  echo "กำลังเริ่ม HR Lab..."
else
  echo "กำลังเริ่ม HR Lab ครั้งแรก ใช้เวลา 5-30 นาที เพราะต้องดาวน์โหลดประมาณ 6 GB ห้ามปิดหน้าต่างนี้..."
fi
if ! docker compose up -d --build; then
  echo
  echo "HR Lab เริ่มไม่สำเร็จ ถ่ายภาพหน้าจอของหน้าต่างนี้ส่งวิทยากรหรือผู้ประสานงาน"
  exit 1
fi
echo
docker compose ps --format 'table {{.Name}}\t{{.Status}}'
echo
echo "พร้อมใช้งาน:"
echo "  ข้อมูลพนักงาน (hr-database)  http://localhost:${HR_DATABASE_MCP_PORT:-9000}/mcp"
echo "  เอกสาร HR    (hr-documents) http://localhost:${HR_DOCUMENTS_MCP_PORT:-8000}/mcp"
echo "ต่อ Claude Desktop: ./connect-claude.sh   |   ตรวจสอบทั้งชุด: python3 tools/test_lab.py   |   หยุด: ./stop.sh"
