#!/usr/bin/env python3
"""วัดคุณภาพการค้นเอกสาร HR ตัวอย่าง: คำถาม 12 ข้อ × 3 โหมดค้นหา (ดูว่าคำตอบอยู่ใน 5 อันดับแรกหรือไม่)
ใช้: python3 tools/eval_rag.py"""
import importlib.util, io, contextlib, sys, pathlib
sys.argv = [sys.argv[0], "--skip-ingest"]
spec = importlib.util.spec_from_file_location("t", pathlib.Path(__file__).with_name("test_lab.py"))
t = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    try:
        spec.loader.exec_module(t)
    except SystemExit:
        pass
QA = [("ลาป่วยได้กี่วันต่อปี", "30 วันทำงาน"), ("Dress Code ของบริษัทคืออะไร", "Business Casual"), ("ทดลองงานกี่วัน", "119 วัน"),
      ("รับของขวัญจากคู่ค้าได้มูลค่าเท่าไร", "3,000 บาท"), ("ลาพักร้อนได้กี่วัน", "10 วันทำงาน"), ("เงินเดือนออกวันไหน", "วันที่ 28"),
      ("ต้องแจ้งลาออกล่วงหน้ากี่วัน", "30 วัน"), ("ได้เกรด A ต้องได้คะแนนเท่าไร", "90 ขึ้นไป"), ("กระบอกเงินเดือนระดับผู้จัดการ", "80,000"),
      ("ทำงานที่บ้านได้กี่วันต่อสัปดาห์", "2 วันต่อสัปดาห์"), ("หลักสูตรสำหรับหัวหน้างานมือใหม่", "LDR-101"), ("เกษียณอายุเท่าไร", "60 ปี")]
tot = {}
for q, exp in QA:
    row = []
    for mode in ("hybrid", "bm25", "semantic"):
        ok = exp in t.call(t.RAG, "search_documentation", {"query": q, "limit": 5, "search_mode": mode})
        tot[mode] = tot.get(mode, 0) + ok
        row.append(f"{mode}={'Y' if ok else '-'}")
    print("  ".join(row), " ", q)
print("รวม:", {m: f"{v}/{len(QA)}" for m, v in tot.items()})
