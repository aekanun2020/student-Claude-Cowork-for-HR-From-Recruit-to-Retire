# Claude Cowork for HR — Lab Kit

ชุด Lab สำหรับหลักสูตร **"Claude Cowork for HR: From Recruit to Retire"** รันทั้งชุดด้วยคำสั่งเดียว แล้วต่อ Claude เข้ากับ

- **ข้อมูลพนักงาน** — ฐานข้อมูล SQL Server `HRDB` ของบริษัทสมมติ (พนักงาน 144 คน 15 ตาราง)
- **เอกสาร HR** — คลังเอกสารค้นหาได้ (RAG) พร้อมเอกสารนโยบายตัวอย่าง 8 ฉบับ

> ข้อมูลและเอกสารทั้งหมดเป็นของ "บริษัท เดโม จำกัด" ซึ่งเป็นบริษัทสมมติ สร้างด้วยสคริปต์ ไม่ใช่ข้อมูลบุคคลจริง และไม่ใช่เอกสารอ้างอิงทางกฎหมาย

## สิ่งที่ต้องมีในเครื่อง

| โปรแกรม | ใช้ทำอะไร |
|---|---|
| Docker Desktop (เปิดไว้) | รันฐานข้อมูลและ MCP Server |
| Node.js 18 ขึ้นไป | ให้ Claude Desktop ต่อ MCP ผ่าน `npx mcp-remote` |
| Claude Desktop + แผน Pro หรือ Team | ใช้งาน Claude และสร้างไฟล์ Word / Excel / PowerPoint |

เครื่องควรมี RAM 8 GB ขึ้นไป ชุด Lab ใช้ประมาณ 3 GB และครั้งแรกต้องดาวน์โหลดประมาณ 6 GB

## เริ่มใช้งาน

**Mac**

```bash
./start.sh
```

**Windows** — double-click ไฟล์ `start.bat`

ครั้งแรกใช้เวลา 5-30 นาทีตามความเร็วอินเทอร์เน็ต ครั้งต่อไปไม่ถึง 1 นาที เมื่อเสร็จจะได้

| บริการ | ที่อยู่ | ใช้กับ |
|---|---|---|
| `hr-database` | http://localhost:9000/mcp | ถามข้อมูลพนักงาน |
| `hr-documents` | http://localhost:8000/mcp | ค้นเอกสาร HR |

ตรวจว่าทุกอย่างทำงานครบ (ต้องมี Python 3):

```bash
python3 tools/test_lab.py
```

## ต่อ Claude Desktop

**Mac**

```bash
./connect-claude.sh
```

**Windows** — double-click ไฟล์ `connect-claude.bat`

สคริปต์จะเพิ่ม `hr-database` และ `hr-documents` ลงในไฟล์ตั้งค่าของ Claude Desktop ให้ โดยสำรองไฟล์เดิมไว้ก่อนและไม่แตะรายการอื่น จากนั้นปิด Claude Desktop ให้สนิทแล้วเปิดใหม่ จะเห็นเครื่องมือทั้งสองตัว

ถ้าต้องการเอาออกภายหลัง ให้รัน `./connect-claude.sh --remove`

<details>
<summary>แก้ไฟล์ตั้งค่าด้วยมือ (กรณีสคริปต์ใช้ไม่ได้)</summary>

1. เปิด Claude Desktop → Settings → Developer → Edit Config
2. คัดลอกเนื้อหาจาก `claude_desktop_config.example.json` ไปใส่ในไฟล์ `claude_desktop_config.json` ถ้ามี `mcpServers` อยู่แล้ว ให้เพิ่มเฉพาะ `hr-database` และ `hr-documents` เข้าไป
3. ปิด Claude Desktop ให้สนิทแล้วเปิดใหม่

</details>

## นำเอกสาร HR เข้าคลัง

วางไฟล์ PDF, `.md` หรือ `.txt` ของ HR ในโฟลเดอร์ `hr-documents/` (มีเอกสารตัวอย่างให้แล้ว 8 ฉบับ) แล้วพิมพ์บอก Claude ว่า

```text
ใช้เครื่องมือ hr-documents นำเอกสารเข้าคลัง ด้วย add_directory ที่ path /home/mcpuser/documents
```

สั่งซ้ำได้โดยไม่ทำให้เนื้อหาซ้ำ ไฟล์ที่อยู่ในคลังแล้วจะถูกข้าม และไฟล์ที่เพิ่มเข้ามาใหม่จะถูกนำเข้า

ถ้า**แก้เนื้อหา**ของไฟล์ที่เคยนำเข้าแล้ว ต้องล้างคลังก่อนแล้วนำเข้าใหม่ เพราะไฟล์เดิมจะถูกข้าม

```bash
./tools/reset-documents.sh
```

**ตั้งค่าเสร็จแล้ว** เมื่อทำสามหัวข้อข้างบนครบ (เริ่มใช้งาน, ต่อ Claude Desktop, นำเอกสาร HR เข้าคลัง) ให้ไปต่อที่ [Lab 1 ขั้นที่ 3](labs/lab-1-setup-and-first-win.md#3-เปรียบเทียบ-claude-ที่ไม่รู้ข้อมูลกับ-claude-ที่รู้ข้อมูล) ซึ่งเป็นขั้นแรกที่ได้ถามข้อมูลพนักงานจริง

## Lab Sheet สำหรับผู้เรียน

ขั้นตอนละเอียด คำสั่งที่ใช้ และจุดตรวจสอบคำตอบของทั้ง 5 Lab อยู่ในโฟลเดอร์ [labs/](labs/README.md)

ผู้เรียนควรทำตาม [คู่มือเตรียมเครื่องก่อนวันอบรม](labs/lab-0-before-class.md) และรัน `check-ready.sh` (Mac) หรือ `check-ready.bat` (Windows) ให้ผ่านล่วงหน้า
## ตัวอย่างคำสั่งตาม Lab

| Lab | ลองพิมพ์ |
|---|---|
| 1 Setup & First Win | มีพนักงานกี่คนในแผนก Operations? แล้วสร้างไฟล์ Excel สรุปจำนวนพนักงานแยกตามแผนกและระดับงาน |
| 2 Recruit & Select | ดูใบขออัตรากำลังที่ยังเปิดอยู่ แล้วเขียน JD ตำแหน่ง Data Analyst ตามรูปแบบในนโยบายสรรหา เป็นไฟล์ Word |
| 2 Recruit & Select | ร่าง Offer Letter ให้ผู้สมัครที่คะแนนสัมภาษณ์สูงสุดของตำแหน่ง Sales Executive โดยเสนอเงินเดือนตามหลักเกณฑ์ Salary Band |
| 3 Onboard & Develop | ลาป่วยได้กี่วันต่อปี? Dress Code ของบริษัทคืออะไร? |
| 3 Onboard & Develop | ทำ Onboarding Checklist 30-60-100 วัน สำหรับพนักงานคลังสินค้าที่เพิ่งเริ่มงาน เป็นไฟล์ Word |
| 4 Retain & Manage | ใครลาป่วยสะสมเกินเกณฑ์แจ้งเตือนในนโยบายบ้าง และใครใช้ลาพักร้อนเกินสิทธิ์ ทำเป็นรายงาน Excel |
| 4 Retain & Manage | สรุป Performance รายบุคคลของทีม Sales ปี 2026 พร้อมข้อเสนอการพัฒนา เป็นไฟล์ Word |
| 5 Capstone | วิเคราะห์อัตราการลาออกปี 2025-2026 แยกตามแผนกและเหตุผล เทียบกับเป้าหมายในนโยบาย แล้วทำ PowerPoint เสนอผู้บริหาร |
| 5 Capstone | ทำ Exit Package ของพนักงานที่ลาออกล่าสุดในฝ่ายปฏิบัติการ ตาม Exit Checklist ในนโยบาย |
| 5 Capstone | เทียบจำนวนพนักงานจริงกับแผนอัตรากำลังปี 2026-2027 และคนที่จะเกษียณใน 2 ปี ทำ Workforce Plan เป็น Excel และ PowerPoint |

## ข้อมูลใน HRDB

| กลุ่ม | ตาราง |
|---|---|
| โครงสร้างองค์กร | `Departments`, `JobGrades` (Salary Band), `Positions` |
| พนักงาน | `Employees` (Active 109, Probation 7, Separated 28) |
| การลาและการมาทำงาน | `LeaveTypes`, `LeaveRequests`, `AttendanceMonthly` |
| ผลการปฏิบัติงาน | `EmployeeKPIs`, `PerformanceReviews` |
| การฝึกอบรม | `TrainingCourses`, `TrainingRecords` |
| การสรรหา | `JobRequisitions`, `Candidates` |
| การพ้นสภาพ | `Separations` |
| แผนอัตรากำลัง | `HeadcountPlan` |

"วันนี้" ของชุดข้อมูลคือ 29 พฤศจิกายน 2569 (2026) ตัวเลขในเอกสารนโยบายตรงกับข้อมูลในตาราง เช่น สิทธิ์การลา กระบอกเงินเดือน เกณฑ์เกรด และรหัสหลักสูตร

Claude ต่อฐานข้อมูลด้วยบัญชี `hr_reader` ซึ่ง**อ่านได้อย่างเดียว** จึงแก้ไขหรือลบข้อมูลไม่ได้

ต่อฐานข้อมูลของบริษัทตัวเองแทน: แก้ `DB_SERVER`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` ของ service `hr-database` ใน `docker-compose.yml` แล้วรัน `./start.sh` ใหม่ ควรใช้บัญชีอ่านอย่างเดียวเช่นกัน

## คำสั่งที่ใช้บ่อย

| ต้องการ | คำสั่ง |
|---|---|
| หยุด (เก็บข้อมูลไว้) | `./stop.sh` หรือ `stop.bat` |
| ดูสถานะ | `docker compose ps` |
| ดู log | `docker compose logs -f hr-database` หรือ `hr-documents` |
| ล้างคลังเอกสาร | `./tools/reset-documents.sh` |
| สร้างฐานข้อมูลใหม่จากศูนย์ | `RESET_DB=1 docker compose up -d db-init` แล้ว `docker compose restart hr-database` |
| สร้างข้อมูลสมมติชุดใหม่ | แก้ `tools/generate_hr_data.py` แล้วรัน `python3 tools/generate_hr_data.py` |

## ถ้ามีปัญหา

- **port ชน** — คัดลอก `.env.example` เป็น `.env` แล้วเปลี่ยนเลข port จากนั้นรัน `start` และ `connect-claude` อีกครั้ง สคริปต์จะอัปเดตเลข port ใน Claude Desktop ให้
- **`hr-documents` ยังไม่ขึ้น** — ครั้งแรกต้องรอดาวน์โหลดโมเดล `bge-m3` (1.2 GB) ดูความคืบหน้าด้วย `docker compose logs -f ollama`
- **Claude Desktop ไม่เห็นเครื่องมือ** — รัน `connect-claude` อีกครั้งเพื่อดูสถานะ แล้วปิด Claude Desktop ให้สนิทและเปิดใหม่
- **แก้ไฟล์เอกสารแล้วคำตอบยังเป็นของเก่า** — ไฟล์ที่เคยนำเข้าแล้วจะถูกข้าม ให้รัน `./tools/reset-documents.sh` แล้วนำเข้าใหม่
- **หน้าจอ Docker Desktop แสดง `db-init` เป็นวงกลมว่าง หรือมีป้าย AMD64** — เป็นเรื่องปกติ `db-init` สร้างฐานข้อมูลครั้งแรกแล้วหยุดเอง ส่วนป้าย AMD64 บอกว่า SQL Server รันผ่านการจำลองบนเครื่องชิป Apple

## ที่มาของโค้ด

`mcp-servers/` คัดลอกจาก [aekanun2020/2026-2025-Best-MCP](https://github.com/aekanun2020/2026-2025-Best-MCP) (commit `96fb8df`) โฟลเดอร์ `mssql-mcp-server-streamablehttp` และ `rag-mcp-server-streamablehttp` โดยแก้ไขดังนี้

- ล็อก `mcp<2` ใน `requirements.txt` เพราะ `mcp` 2.x เปลี่ยนชื่อ `FastMCP` ทำให้ server start ไม่ขึ้น
- ลบค่าตั้งต้นที่เป็น IP สาธารณะและรหัสผ่านใน `app/database.py`
- RAG: รวมเศษข้อความท้ายเอกสารที่สั้นมากเข้ากับ chunk ก่อนหน้า (`pyragdoc/core/processors/base.py`)
- RAG: รองรับโมเดล `bge-m3` และเลือกโมเดลผ่านตัวแปร `EMBEDDING_MODEL`
- ลบเอกสารตัวอย่างที่ไม่เกี่ยวกับ HR และไฟล์ compose/start แยกรายตัว (ใช้ `docker-compose.yml` ที่ root แทน)
