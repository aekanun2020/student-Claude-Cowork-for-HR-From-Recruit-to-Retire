#!/usr/bin/env python3
"""ทดสอบ Lab Kit ทั้งชุดผ่าน MCP (Streamable HTTP) — ใช้: python3 tools/test_lab.py
ไม่ต้องติดตั้งอะไรเพิ่ม ใช้ไลบรารีมาตรฐานของ Python เท่านั้น"""
import json, sys, urllib.request

DB = "http://localhost:9000/mcp"
RAG = "http://localhost:8000/mcp"
_id = 0
fails = []


def rpc(url, method, params=None, timeout=300):
    global _id
    _id += 1
    body = {"jsonrpc": "2.0", "id": _id, "method": method}
    if params is not None:
        body["params"] = params
    req = urllib.request.Request(url, json.dumps(body).encode(), {
        "Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    raw = urllib.request.urlopen(req, timeout=timeout).read().decode()
    if raw.lstrip().startswith("{"):
        return json.loads(raw)
    for line in raw.splitlines():            # SSE
        if line.startswith("data:"):
            return json.loads(line[5:])
    raise RuntimeError("no response: " + raw[:200])


def call(url, tool, args=None):
    r = rpc(url, "tools/call", {"name": tool, "arguments": args or {}})
    if "error" in r:
        return "RPC-ERROR: " + json.dumps(r["error"], ensure_ascii=False)
    return "\n".join(c.get("text", "") for c in r["result"].get("content", []))


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (("  -> " + detail) if detail else ""))
    if not ok:
        fails.append(name)


def init(url):
    rpc(url, "initialize", {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "lab-test", "version": "1"}})
    return [t["name"] for t in rpc(url, "tools/list")["result"]["tools"]]


print("== HR Database MCP ==")
tools = init(DB)
check("tools/list", {"get_database_context", "execute_query_tool"} <= set(tools), ", ".join(tools))
ctx = call(DB, "get_database_context")
check("get_database_context เห็นตาราง Employees และ Separations", "Employees" in ctx and "Separations" in ctx, f"{len(ctx):,} ตัวอักษร")
out = call(DB, "execute_query_tool", {"query": "SELECT COUNT(*) AS Headcount FROM Employees e JOIN Departments d ON d.DepartmentID = e.DepartmentID "
                                               "WHERE d.DepartmentName = 'Operations' AND e.EmploymentStatus <> 'Separated'"})
check("นับพนักงานแผนก Operations = 34", "34" in out, out.strip()[:120])
out = call(DB, "execute_query_tool", {"query": "SELECT TOP 2 FirstNameTH, LastNameTH, WorkLocation FROM Employees WHERE WorkLocation LIKE N'%บางนา%' ORDER BY EmployeeID"})
check("ข้อมูลภาษาไทยอ่านได้ถูกต้อง", "คลังสินค้าบางนา" in out, out.strip()[:160].replace("\n", " | "))
out = call(DB, "execute_query_tool", {"query": "DELETE FROM Candidates WHERE CandidateID = -1"})
denied = "denied" in out.lower() or "permission" in out.lower()
check("บัญชี hr_reader แก้ไขข้อมูลไม่ได้ (DELETE ถูกปฏิเสธ)", denied, "ฐานข้อมูลปฏิเสธคำสั่งลบตามที่ตั้งใจ" if denied else out.strip()[:140])
out = call(DB, "execute_query_tool", {"query": "SELECT COUNT(*) AS n FROM Candidates"})
check("ข้อมูลยังอยู่ครบหลังลอง DELETE", "65" in out, out.strip()[:80])

print("\n== HR Documents MCP (RAG) ==")
tools = init(RAG)
check("tools/list", {"search_documentation", "add_directory"} <= set(tools), ", ".join(tools))
if "--skip-ingest" not in sys.argv:
    # add_directory ข้ามไฟล์ที่อยู่ในคลังแล้ว จึงรันซ้ำได้โดยไม่ทำให้เนื้อหาซ้ำ
    out = call(RAG, "add_directory", {"path": "/home/mcpuser/documents"})
    check("add_directory นำเอกสาร HR เข้าคลัง (ไฟล์ที่มีแล้วถูกข้าม)", "rror" not in out[:40],
          " ".join(l for l in out.splitlines() if l.startswith(("Processed", "Skipped", "Added")))[:200])
out = call(RAG, "list_sources")
check("list_sources เห็น leave-policy.md", "leave-policy" in out, " ".join(out.split())[:200])
for question, expect in [("ลาป่วยได้กี่วันต่อปี", "30 วัน"), ("Dress Code ของบริษัทคืออะไร", "Business Casual"),
                         ("ทดลองงานกี่วัน", "119"), ("รับของขวัญจากคู่ค้าได้มูลค่าเท่าไร", "3,000")]:
    out = call(RAG, "search_documentation", {"query": question, "limit": 5})
    check(f"ค้น \"{question}\" พบ \"{expect}\"", expect in out, f"{len(out):,} ตัวอักษร")

print("\nผลรวม:", "ผ่านทั้งหมด" if not fails else f"ไม่ผ่าน {len(fails)} ข้อ: {fails}")
sys.exit(1 if fails else 0)
