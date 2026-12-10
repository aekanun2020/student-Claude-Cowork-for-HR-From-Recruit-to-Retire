#!/usr/bin/env python3
"""สร้างข้อมูล HR สมมติสำหรับ HRDB -> database/02_seed.sql และ hr-documents/training-catalog.md

ข้อมูลทั้งหมดสุ่มขึ้น (seed คงที่ จึงได้ผลเหมือนเดิมทุกครั้ง) ไม่ใช่ข้อมูลบุคคลจริง
ใช้: python3 tools/generate_hr_data.py
"""
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(20261129)
ROOT = Path(__file__).resolve().parent.parent
TODAY = date(2026, 11, 29)          # "วันนี้" ของชุดข้อมูล
KPI_AS_OF = date(2026, 10, 31)

# ------------------------------------------------------------------ master data
DEPTS = [  # id, en, th, cost center
    (1, "Executive Office", "สำนักผู้บริหาร", "CC100"),
    (2, "Operations", "ปฏิบัติการ", "CC200"),
    (3, "Sales", "ขาย", "CC300"),
    (4, "Customer Service", "บริการลูกค้า", "CC400"),
    (5, "Information Technology", "เทคโนโลยีสารสนเทศ", "CC500"),
    (6, "Finance & Accounting", "การเงินและบัญชี", "CC600"),
    (7, "Human Resources", "ทรัพยากรบุคคล", "CC700"),
    (8, "Marketing", "การตลาด", "CC800"),
]
GRADES = [  # grade, en, th, min, mid, max
    (1, "Staff", "พนักงาน", 15000, 20000, 25000),
    (2, "Senior Staff", "พนักงานอาวุโส", 22000, 28500, 35000),
    (3, "Supervisor / Specialist", "หัวหน้างาน / ผู้ชำนาญการ", 30000, 40000, 50000),
    (4, "Assistant Manager", "ผู้ช่วยผู้จัดการ", 45000, 57500, 70000),
    (5, "Manager", "ผู้จัดการ", 60000, 80000, 100000),
    (6, "Senior Manager", "ผู้จัดการอาวุโส", 90000, 115000, 140000),
    (7, "Director", "ผู้อำนวยการ", 130000, 165000, 200000),
    (8, "C-Level", "ผู้บริหารระดับสูง", 180000, 265000, 350000),
]
# dept -> [(title, titleTH, grade, active headcount, extra budget, responsibilities)]
POSITIONS = {
    1: [("Chief Executive Officer", "ประธานเจ้าหน้าที่บริหาร", 8, 1, 0, "กำหนดทิศทางและกลยุทธ์องค์กร กำกับดูแลผลประกอบการโดยรวม"),
        ("Chief Operating Officer", "ประธานเจ้าหน้าที่ปฏิบัติการ", 8, 1, 0, "กำกับดูแลการดำเนินงานประจำวันของทุกสายงานให้บรรลุเป้าหมาย"),
        ("Executive Assistant", "เลขานุการผู้บริหาร", 3, 2, 0, "ประสานงานและบริหารตารางงานของผู้บริหาร จัดเตรียมเอกสารประชุม")],
    2: [("Operations Director", "ผู้อำนวยการฝ่ายปฏิบัติการ", 7, 1, 0, "วางแผนและควบคุมงานคลังสินค้า ขนส่ง และคุณภาพบริการ"),
        ("Warehouse Manager", "ผู้จัดการคลังสินค้า", 5, 2, 0, "บริหารคลังสินค้า ควบคุมความถูกต้องของสต็อกและความปลอดภัย"),
        ("Logistics Supervisor", "หัวหน้างานขนส่ง", 3, 4, 1, "จัดเส้นทางขนส่ง ควบคุมรอบส่งสินค้า และดูแลทีมพนักงานขับรถ"),
        ("Inventory Controller", "เจ้าหน้าที่ควบคุมสินค้าคงคลัง", 2, 7, 1, "ตรวจนับและกระทบยอดสต็อก รายงานส่วนต่างและสินค้าเสียหาย"),
        ("Warehouse Operator", "พนักงานคลังสินค้า", 1, 20, 3, "รับ จัดเก็บ หยิบ และแพ็กสินค้าตามใบสั่งงานอย่างถูกต้องปลอดภัย")],
    3: [("Sales Director", "ผู้อำนวยการฝ่ายขาย", 7, 1, 0, "กำหนดเป้าขายและกลยุทธ์ช่องทางขาย บริหารทีมขายทั้งหมด"),
        ("Sales Manager", "ผู้จัดการฝ่ายขาย", 5, 2, 0, "บริหารทีมขายตามเขต ติดตามยอดและดูแลลูกค้ารายสำคัญ"),
        ("Key Account Executive", "ผู้บริหารลูกค้ารายสำคัญ", 3, 5, 1, "ดูแลลูกค้าองค์กรรายใหญ่ เจรจาสัญญาและต่ออายุบริการ"),
        ("Sales Executive", "พนักงานขาย", 2, 12, 2, "หาลูกค้าใหม่ นำเสนอบริการ ปิดการขาย และบันทึกข้อมูลใน CRM")],
    4: [("Customer Service Manager", "ผู้จัดการฝ่ายบริการลูกค้า", 5, 1, 0, "บริหารศูนย์บริการลูกค้า ควบคุม SLA และความพึงพอใจของลูกค้า"),
        ("Customer Service Supervisor", "หัวหน้างานบริการลูกค้า", 3, 2, 0, "ดูแลทีมรับเรื่อง ตรวจคุณภาพการให้บริการ และจัดการข้อร้องเรียนซับซ้อน"),
        ("Customer Service Officer", "เจ้าหน้าที่บริการลูกค้า", 1, 13, 2, "รับเรื่องและตอบคำถามลูกค้าทางโทรศัพท์และแชต ติดตามเคสจนปิดงาน")],
    5: [("IT Director", "ผู้อำนวยการฝ่ายเทคโนโลยีสารสนเทศ", 7, 1, 0, "วางสถาปัตยกรรมระบบและนโยบายความมั่นคงปลอดภัยสารสนเทศ"),
        ("IT Manager", "ผู้จัดการฝ่ายไอที", 5, 1, 0, "บริหารโครงการและทีมพัฒนา ดูแลความพร้อมใช้งานของระบบ"),
        ("Software Engineer", "วิศวกรซอฟต์แวร์", 3, 6, 1, "ออกแบบ พัฒนา และทดสอบระบบงานภายในและระบบเชื่อมต่อลูกค้า"),
        ("Data Analyst", "นักวิเคราะห์ข้อมูล", 3, 2, 1, "จัดทำรายงานและแดชบอร์ด วิเคราะห์ข้อมูลเพื่อสนับสนุนการตัดสินใจ"),
        ("IT Support Officer", "เจ้าหน้าที่สนับสนุนไอที", 2, 4, 0, "ดูแลอุปกรณ์และบัญชีผู้ใช้ แก้ปัญหาการใช้งานระบบของพนักงาน")],
    6: [("Finance Director", "ผู้อำนวยการฝ่ายการเงิน", 7, 1, 0, "กำกับดูแลงบการเงิน งบประมาณ และการบริหารกระแสเงินสด"),
        ("Accounting Manager", "ผู้จัดการฝ่ายบัญชี", 5, 1, 0, "ปิดบัญชีรายเดือน ควบคุมความถูกต้องตามมาตรฐานบัญชีและภาษี"),
        ("Senior Accountant", "นักบัญชีอาวุโส", 3, 3, 0, "บันทึกและกระทบยอดบัญชี จัดทำรายงานภาษีและงบทดลอง"),
        ("Accountant", "นักบัญชี", 2, 5, 1, "บันทึกรายการรับ-จ่าย ตรวจเอกสารเบิกจ่าย และวางบิล")],
    7: [("HR Director", "ผู้อำนวยการฝ่ายทรัพยากรบุคคล", 7, 1, 0, "กำหนดกลยุทธ์ด้านคน โครงสร้างค่าตอบแทน และวัฒนธรรมองค์กร"),
        ("HR Business Partner", "HR Business Partner", 4, 2, 0, "เป็นที่ปรึกษาด้านคนให้หัวหน้างาน ดูแลแรงงานสัมพันธ์และแผนกำลังคน"),
        ("Recruitment Officer", "เจ้าหน้าที่สรรหา", 2, 2, 0, "ลงประกาศ คัดกรอง นัดสัมภาษณ์ และประสานงานการเริ่มงาน"),
        ("HR Officer", "เจ้าหน้าที่ทรัพยากรบุคคล", 2, 3, 1, "ดูแลทะเบียนพนักงาน การลา สวัสดิการ และงานฝึกอบรม")],
    8: [("Marketing Manager", "ผู้จัดการฝ่ายการตลาด", 5, 1, 0, "วางแผนการตลาดและงบโฆษณา ดูแลแบรนด์และแคมเปญ"),
        ("Digital Marketing Specialist", "ผู้ชำนาญการการตลาดดิจิทัล", 3, 3, 1, "บริหารโฆษณาออนไลน์และ SEO วัดผลและปรับแคมเปญ"),
        ("Content Creator", "เจ้าหน้าที่ผลิตคอนเทนต์", 2, 4, 0, "ผลิตบทความ ภาพ และวิดีโอสำหรับช่องทางสื่อสารของบริษัท"),
        ("Marketing Coordinator", "เจ้าหน้าที่ประสานงานการตลาด", 1, 2, 0, "ประสานงานกิจกรรมและอีเวนต์ จัดทำรายงานผลแคมเปญ")],
}
LOCATIONS = {2: ["คลังสินค้าบางนา"] * 6 + ["สาขาชลบุรี"] * 3 + ["สาขาเชียงใหม่"],
             3: ["สำนักงานใหญ่ กรุงเทพฯ"] * 5 + ["สาขาชลบุรี"] * 2 + ["สาขาเชียงใหม่"] * 2}
HQ = "สำนักงานใหญ่ กรุงเทพฯ"

M_NAMES = "สมชาย วิชัย ประเสริฐ ธนากร กิตติพงษ์ ณัฐวุฒิ อนุชา ชัยวัฒน์ พงศกร ศุภชัย วรวุฒิ ธีรพงษ์ อภิชาติ จักรพันธ์ นพดล เอกชัย สุรเชษฐ์ ปิยะพงษ์ ภานุวัฒน์ กฤษณะ ทศพล วีรยุทธ ธนพล ชนินทร์ รัฐพล อดิศักดิ์ ไพโรจน์ สิทธิชัย ปกรณ์ ณรงค์ มานพ บุญเลิศ สมศักดิ์ ธวัชชัย ภูมิพัฒน์".split()
F_NAMES = "สมหญิง สุดารัตน์ พรทิพย์ กนกวรรณ ณัฐธิดา ปิยะนุช วราภรณ์ ศิริพร จิราพร อรอุมา ธนพร ชุติมา นันทนา พิมพ์ชนก รัตนาภรณ์ สุภาวดี อัญชลี เบญจมาศ กัลยา ดวงใจ มณีรัตน์ ปวีณา ศศิธร นภัสสร วิไลวรรณ จันทร์เพ็ญ อารีรัตน์ ขวัญใจ ลัดดาวัลย์ สุนิสา กมลชนก พัชราภรณ์ ธิดารัตน์ อุไรวรรณ ชนิดา".split()
L_NAMES = "ใจดี รักไทย ศรีสุข บุญมา ทองดี แสงทอง วงศ์ใหญ่ สุขเกษม พรหมมา อินทร์แก้ว จันทร์หอม มีสุข เพชรรัตน์ ศรีวงศ์ แก้วมณี บุญเรือง สายทอง นาคประเสริฐ ชัยมงคล วัฒนากุล เจริญผล ทรัพย์สมบูรณ์ ประเสริฐศักดิ์ ธนสาร รุ่งเรืองกิจ พงษ์พานิช สุวรรณรัตน์ กิตติวงศ์ อุดมทรัพย์ ศิริโชค มั่นคง ยิ่งเจริญ พูนสวัสดิ์ เกษมสันต์ ภักดีวงศ์ ดีประเสริฐ หอมจันทร์ ทองสุข แสนสุข บัวทอง คงเจริญ วิเศษศรี นิลวรรณ สมบัติทวี เรืองศรี อ่อนละมัย พลเยี่ยม จิตต์อารี สิงห์ทอง ศักดิ์ดี".split()


def q(v):
    """python value -> T-SQL literal"""
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, (int, float)):
        return repr(round(v, 2)) if isinstance(v, float) else str(v)
    if isinstance(v, date):
        return f"'{v.isoformat()}'"
    return "N'" + str(v).replace("'", "''") + "'"


def insert(table, cols, rows, out, chunk=200):
    out.append(f"\n-- {table}: {len(rows)} rows")
    for i in range(0, len(rows), chunk):
        out.append(f"INSERT INTO dbo.{table} ({', '.join(cols)}) VALUES")
        out.append(",\n".join("(" + ", ".join(q(v) for v in r) + ")" for r in rows[i:i + chunk]) + ";")
    out.append("GO")


def rdate(a, b):
    return a + timedelta(days=random.randint(0, max(0, (b - a).days)))


def workday(d):
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def band(grade):
    g = GRADES[grade - 1]
    return g[3], g[4], g[5]


# ------------------------------------------------------------------ positions
positions = []          # (id, title, titleTH, dept, grade, budget, resp)
pos_active = {}         # pos id -> active headcount to create
pid = 100
for dept, plist in POSITIONS.items():
    for title, th, grade, n, extra, resp in plist:
        pid += 1
        positions.append((pid, title, th, dept, grade, n + extra, resp))
        pos_active[pid] = n

# ------------------------------------------------------------------ employees
employees = {}          # id -> dict
used_names = set()
eid = 1000


def new_person():
    while True:
        g = random.choice(["ชาย", "หญิง"])
        fn = random.choice(M_NAMES if g == "ชาย" else F_NAMES)
        ln = random.choice(L_NAMES)
        if (fn, ln) not in used_names:
            used_names.add((fn, ln))
            return g, fn, ln


def add_employee(pos, hire_from, hire_to, status="Active", contract_p=0.0):
    global eid
    eid += 1
    p_id, _t, _th, dept, grade, _b, _r = pos
    g, fn, ln = new_person()
    hire = workday(rdate(hire_from, hire_to))
    # อายุเริ่มงานขึ้นกับระดับ
    start_age = random.randint(22, 27) + (grade - 1) * random.randint(2, 4)
    birth = date(hire.year - start_age, random.randint(1, 12), random.randint(1, 28))
    lo, mid, hi = band(grade)
    tenure = (TODAY - hire).days / 365.25
    sal = lo + (hi - lo) * min(0.95, max(0.03, random.gauss(0.25 + 0.05 * tenure, 0.15)))
    sal = round(sal / 500) * 500
    loc = random.choice(LOCATIONS.get(dept, [HQ]))
    employees[eid] = dict(
        id=eid, code=f"EMP{eid}", fn=fn, ln=ln, gender=g, birth=birth, hire=hire, dept=dept, pos=p_id,
        grade=grade, mgr=None, etype="Contract" if random.random() < contract_p else "Permanent",
        status=status, salary=float(sal), loc=loc, email=f"emp{eid}@demo-hr.example", term=None)
    return eid


for pos in positions:
    grade = pos[4]
    for _ in range(pos_active[pos[0]]):
        if grade >= 7:
            add_employee(pos, date(2012, 1, 1), date(2019, 12, 31))
        elif grade >= 5:
            add_employee(pos, date(2013, 1, 1), date(2022, 12, 31))
        elif grade >= 3:
            add_employee(pos, date(2015, 1, 1), date(2025, 6, 30))
        else:
            # ระดับปฏิบัติการ: ส่วนหนึ่งเป็นพนักงานใหม่ปี 2026
            if random.random() < 0.20:
                add_employee(pos, date(2026, 1, 5), date(2026, 11, 16), contract_p=0.25)
            else:
                add_employee(pos, date(2016, 1, 1), date(2025, 12, 15), contract_p=0.12)

# ผู้ใกล้เกษียณ (อายุ 58-59) 3 คน สำหรับโจทย์ Workforce Planning
for e in random.sample([e for e in employees.values() if 3 <= e["grade"] <= 5], 3):
    e["birth"] = date(random.choice([1967, 1968]), random.randint(1, 12), random.randint(1, 28))
    e["hire"] = workday(date(random.randint(2012, 2014), random.randint(1, 12), random.randint(1, 28)))

# ทดลองงาน: เริ่มงานไม่เกิน 119 วัน
for e in employees.values():
    if (TODAY - e["hire"]).days <= 119:
        e["status"] = "Probation"

# ------------------------------------------------------------------ separated employees (2025-2026)
SEP_PLAN = {2: 9, 3: 6, 4: 5, 5: 2, 6: 1, 7: 1, 8: 2}     # dept -> จำนวนผู้พ้นสภาพ
RESIGN_REASONS = [  # (category, weight, exit note)
    ("ค่าตอบแทนและสวัสดิการ", 30, ["ได้งานใหม่ที่ให้เงินเดือนสูงกว่าประมาณ 20% รู้สึกว่าการปรับเงินเดือนประจำปีไม่ทันค่าครองชีพ",
                                    "มองว่าค่าล่วงเวลาและเบี้ยขยันไม่คุ้มกับปริมาณงาน แต่ชื่นชมเพื่อนร่วมทีม",
                                    "บริษัทคู่แข่งเสนอค่าตอบแทนและโบนัสที่ดีกว่า แนะนำให้ทบทวนโครงสร้างเงินเดือนระดับปฏิบัติการ"]),
    ("โอกาสก้าวหน้าในสายอาชีพ", 22, ["ไม่เห็นเส้นทางเติบโตที่ชัดเจนในตำแหน่งปัจจุบัน อยากให้มี Career Path และเกณฑ์เลื่อนระดับที่โปร่งใส",
                                       "ทำงานตำแหน่งเดิมมานานโดยไม่ได้รับมอบหมายงานที่ท้าทายขึ้น จึงตัดสินใจรับตำแหน่งที่สูงกว่าที่อื่น"]),
    ("หัวหน้างานและการบริหารทีม", 16, ["รู้สึกว่าไม่ได้รับ Feedback และการสนับสนุนจากหัวหน้าอย่างสม่ำเสมอ การสื่อสารเป้าหมายไม่ชัดเจน",
                                        "ภาระงานกระจายไม่เท่ากันในทีม เคยแจ้งหัวหน้าแล้วแต่ไม่ได้รับการแก้ไข"]),
    ("ภาระงานและสมดุลชีวิต", 14, ["ต้องทำงานล่วงเวลาต่อเนื่องหลายเดือน ส่งผลต่อสุขภาพและเวลาครอบครัว",
                                    "กะทำงานไม่แน่นอน วางแผนชีวิตส่วนตัวได้ยาก อยากให้ประกาศตารางกะล่วงหน้านานขึ้น"]),
    ("เหตุผลส่วนตัวและครอบครัว", 12, ["ย้ายกลับภูมิลำเนาเพื่อดูแลบิดามารดา ประทับใจบริษัทและยินดีกลับมาร่วมงานหากมีสาขาใกล้บ้าน",
                                        "ย้ายที่อยู่ตามคู่สมรสไปต่างจังหวัด"]),
    ("ศึกษาต่อ", 6, ["ลาออกเพื่อศึกษาต่อระดับปริญญาโทเต็มเวลา ขอบคุณบริษัทสำหรับโอกาสเรียนรู้งาน"]),
]


def pick_reason():
    cats = [r[0] for r in RESIGN_REASONS]
    w = [r[1] for r in RESIGN_REASONS]
    c = random.choices(cats, w)[0]
    return c, random.choice(next(r[2] for r in RESIGN_REASONS if r[0] == c))


separations = []
sid = 0
for dept, n in SEP_PLAN.items():
    cand_pos = [p for p in positions if p[3] == dept and p[4] <= 3]
    for i in range(n):
        pos = random.choice(cand_pos)
        e_id = add_employee(pos, date(2017, 1, 1), date(2025, 9, 30), status="Separated", contract_p=0.15)
        e = employees[e_id]
        sep = workday(rdate(max(e["hire"] + timedelta(days=120), date(2025, 1, 15)), date(2026, 11, 20)))
        e["term"] = sep
        sid += 1
        r = random.random()
        if e["etype"] == "Contract" and r < 0.5:
            stype, cat, note, notice, rehire = "End of Contract", "ครบกำหนดสัญญาจ้าง", "ครบสัญญาจ้างและไม่มีอัตราประจำรองรับ ผลงานอยู่ในเกณฑ์ดี", 30, True
        elif r < 0.08:
            stype, cat, note, notice, rehire = "Termination", "ผลการปฏิบัติงานไม่ผ่านเกณฑ์", "ไม่ผ่านแผนพัฒนาผลงาน (PIP) ตามระยะเวลาที่กำหนด", 0, False
        else:
            stype = "Resignation"
            cat, note = pick_reason()
            notice = random.choice([30, 30, 30, 15, 45, 7])
            rehire = cat not in ("หัวหน้างานและการบริหารทีม",) or random.random() < 0.6
        done = stype == "Resignation" and random.random() < 0.85 or stype == "End of Contract" and random.random() < 0.5
        separations.append((sid, e_id, sep, stype, cat, notice, rehire, bool(done), note if done else None))

# เกษียณอายุ 2 คน (ครบ 60 ปี)
for dept, grade_pos in ((2, "Logistics Supervisor"), (6, "Senior Accountant")):
    pos = next(p for p in positions if p[1] == grade_pos)
    e_id = add_employee(pos, date(2012, 1, 1), date(2014, 12, 31), status="Separated")
    e = employees[e_id]
    yr = random.choice([2025, 2026])
    e["birth"] = date(yr - 60, random.randint(1, 9), random.randint(1, 28))
    e["term"] = date(yr, 9, 30)
    sid += 1
    separations.append((sid, e_id, e["term"], "Retirement", "เกษียณอายุ", 90, False, True,
                        "เกษียณอายุตามระเบียบ ได้ถ่ายทอดงานและจัดทำคู่มือปฏิบัติงานให้ผู้รับช่วงเรียบร้อย"))

# ------------------------------------------------------------------ reporting lines
by_dept = {}
for e in employees.values():
    by_dept.setdefault(e["dept"], []).append(e)
ceo = next(e for e in employees.values() if e["pos"] == 101)
coo = next(e for e in employees.values() if e["pos"] == 102)
dept_head = {}
for dept, members in by_dept.items():
    active = [m for m in members if m["status"] != "Separated"]
    head = ceo if dept == 1 else max(active, key=lambda m: (m["grade"], -m["id"]))
    dept_head[dept] = head["id"]
    for m in members:
        if m is head:
            continue
        seniors = [s for s in active if s["grade"] > m["grade"] and s["grade"] >= 3 and s is not m]
        if not seniors:
            m["mgr"] = head["id"]
        else:
            lowest = min(s["grade"] for s in seniors)
            m["mgr"] = random.choice([s for s in seniors if s["grade"] == lowest])["id"]
for dept, hid in dept_head.items():
    h = employees[hid]
    if h is not ceo:
        h["mgr"] = coo["id"] if dept in (2, 4) else ceo["id"]
coo["mgr"] = ceo["id"]
ceo["mgr"] = None

active_emps = [e for e in employees.values() if e["status"] != "Separated"]

# ------------------------------------------------------------------ leave
LEAVE_TYPES = [
    (1, "Sick Leave", "ลาป่วย", 30, True),
    (2, "Annual Leave", "ลาพักร้อน", 10, True),
    (3, "Personal Leave", "ลากิจ", 5, True),
    (4, "Maternity Leave", "ลาคลอด", 120, True),
    (5, "Paternity Leave", "ลาเพื่อดูแลคู่สมรสคลอดบุตร", 15, True),
    (6, "Ordination Leave", "ลาอุปสมบท", 15, True),
    (7, "Leave Without Pay", "ลาไม่รับค่าจ้าง", 30, False),
]
SICK_R = ["ไข้หวัดใหญ่", "ปวดศีรษะไมเกรน", "อาหารเป็นพิษ", "พบแพทย์ตามนัด", "ปวดหลัง", "ไข้เลือดออก", "ทำฟัน", "ภูมิแพ้กำเริบ"]
ANNUAL_R = ["พักผ่อนกับครอบครัว", "ท่องเที่ยวต่างจังหวัด", "เดินทางต่างประเทศ", "พักผ่อนส่วนตัว", "กลับภูมิลำเนาช่วงเทศกาล"]
PERSONAL_R = ["ติดต่อราชการ", "ธุระครอบครัว", "งานบวชญาติ", "พาบุตรไปโรงเรียนวันแรก", "ย้ายที่พัก", "งานศพญาติ"]

leaves = []
lid = 0
heavy_sick = set(random.sample([e["id"] for e in active_emps if e["hire"] < date(2026, 1, 1)], 6))
over_annual = set(random.sample([e["id"] for e in active_emps if e["hire"] < date(2025, 1, 1)], 4))


def add_leave(e, ltype, start, days, status, reason):
    global lid
    lid += 1
    start = workday(start)
    end = start
    left = days - 1
    while left >= 1:
        end = workday(end + timedelta(days=1))
        left -= 1
    leaves.append((lid, e["id"], ltype, start, end, float(days), status, reason, start - timedelta(days=random.randint(0, 14))))


for e in employees.values():
    first = max(e["hire"], date(2026, 1, 2))
    last = e["term"] or date(2026, 12, 30)
    if first >= last:
        continue
    span = (last - first).days / 365.0
    # ลาป่วย
    n = int(round(random.randint(1, 5) * span)) + (8 if e["id"] in heavy_sick else 0)
    for _ in range(n):
        d = rdate(first, min(last, TODAY))
        add_leave(e, 1, d, random.choice([1, 1, 1, 2, 2, 3] if e["id"] not in heavy_sick else [2, 3, 3, 4, 5]), "Approved", random.choice(SICK_R))
    # ลาพักร้อน (มีสิทธิ์หลังผ่านทดลองงาน)
    if e["status"] != "Probation":
        target = random.choice([3, 5, 6, 8, 9, 10]) * span + (5 if e["id"] in over_annual else 0)
        used = 0
        while used < target - 0.4:
            days = min(random.choice([1, 1, 2, 3, 5]), max(1, int(target - used)))
            d = rdate(first, last)
            st = "Approved" if d <= TODAY else random.choice(["Pending", "Pending", "Approved"])
            if d <= TODAY and random.random() < 0.04:
                st = "Rejected"
            add_leave(e, 2, d, days, st, random.choice(ANNUAL_R))
            used += days if st != "Rejected" else 0
    # ลากิจ
    for _ in range(int(round(random.choice([0, 1, 1, 2, 3]) * span))):
        d = rdate(first, last)
        add_leave(e, 3, d, random.choice([0.5, 1, 1, 2]), "Approved" if d <= TODAY else "Pending", random.choice(PERSONAL_R))

# ลาประเภทพิเศษ
for e in random.sample([x for x in active_emps if x["gender"] == "หญิง" and x["hire"] < date(2025, 1, 1) and x["birth"].year >= 1988], 2):
    lid += 1
    s = workday(rdate(date(2026, 2, 1), date(2026, 7, 1)))
    leaves.append((lid, e["id"], 4, s, s + timedelta(days=119), 120.0, "Approved", "ลาคลอดบุตร", s - timedelta(days=30)))
for e in random.sample([x for x in active_emps if x["gender"] == "ชาย" and x["hire"] < date(2025, 1, 1) and x["birth"].year >= 1985], 3):
    add_leave(e, 5, rdate(date(2026, 2, 1), date(2026, 10, 1)), random.choice([5, 10, 15]), "Approved", "ดูแลภรรยาและบุตรแรกเกิด")
for e in random.sample([x for x in active_emps if x["gender"] == "ชาย" and x["hire"] < date(2024, 1, 1) and x["birth"].year >= 1995], 1):
    add_leave(e, 6, date(2026, 7, 6), 15, "Approved", "อุปสมบทช่วงเข้าพรรษา")
for e in random.sample(active_emps, 2):
    add_leave(e, 7, rdate(date(2026, 3, 1), date(2026, 10, 1)), random.choice([3, 5]), "Approved", "ดูแลบิดาป่วยหนัก")
leaves.sort(key=lambda r: (r[3], r[1]))
leaves = [(i + 1,) + r[1:] for i, r in enumerate(leaves)]

# ------------------------------------------------------------------ attendance (monthly, 2026-01..2026-10)
WORKING_DAYS = {"2026-01": 21, "2026-02": 20, "2026-03": 22, "2026-04": 19, "2026-05": 19, "2026-06": 21,
                "2026-07": 21, "2026-08": 20, "2026-09": 22, "2026-10": 20}
late_prone = set(random.sample([e["id"] for e in active_emps], 9))
attendance = []
for e in employees.values():
    for ym, wd in WORKING_DAYS.items():
        y, m = int(ym[:4]), int(ym[5:])
        m_start, m_end = date(y, m, 1), date(y, m, 28)
        if e["hire"] > m_end or (e["term"] and e["term"] < m_start):
            continue
        frac = 1.0
        if e["hire"] > m_start:
            frac = max(0.2, (m_end - e["hire"]).days / 28)
        w = max(1, round(wd * frac))
        leave_days = sum(r[5] for r in leaves if r[1] == e["id"] and r[6] == "Approved" and r[3].strftime("%Y-%m") == ym and r[2] != 4)
        absent = random.choice([0] * 14 + [0.5, 1, 1, 2]) if e["id"] not in late_prone else random.choice([0, 0, 1, 1, 2, 3])
        present = max(0.0, w - min(leave_days, w) - absent)
        late = random.choice([0] * 5 + [1, 1, 2, 3]) if e["id"] not in late_prone else random.randint(3, 9)
        ot = 0.0
        if e["grade"] <= 3:
            base = {2: 14, 4: 8, 3: 3}.get(e["dept"], 2)
            ot = max(0.0, round(random.gauss(base, base * 0.6), 1))
            if e["dept"] == 2 and m in (9, 10):       # ช่วง Peak ปลายปีของฝ่ายปฏิบัติการ
                ot = round(ot * 1.8 + 6, 1)
        attendance.append((e["id"], ym, w, float(present), late, float(absent), float(ot)))

# ------------------------------------------------------------------ KPIs (2026) & performance reviews
KPI_TEMPLATES = {  # dept -> [(name, unit, target lo, target hi, higher is better)]
    2: [("อัตราความถูกต้องของการหยิบสินค้า", "%", 99.0, 99.5, True), ("จำนวนออเดอร์ที่ดำเนินการต่อวัน", "ออเดอร์/วัน", 120, 180, True), ("จำนวนอุบัติเหตุในการทำงาน", "ครั้ง", 0, 1, False)],
    3: [("ยอดขายสะสม", "ล้านบาท", 8, 30, True), ("จำนวนลูกค้าใหม่", "ราย", 10, 30, True), ("อัตราการต่อสัญญาของลูกค้าเดิม", "%", 80, 90, True)],
    4: [("คะแนนความพึงพอใจลูกค้า (CSAT)", "%", 85, 92, True), ("อัตราการปิดเคสในการติดต่อครั้งแรก", "%", 70, 80, True), ("เวลาตอบกลับเฉลี่ย", "นาที", 5, 10, False)],
    5: [("ความพร้อมใช้งานของระบบ (Uptime)", "%", 99.5, 99.9, True), ("จำนวนงานที่ส่งมอบตามกำหนด", "งาน", 20, 40, True), ("จำนวน Incident ระดับรุนแรง", "ครั้ง", 1, 3, False)],
    6: [("ปิดบัญชีรายเดือนภายในกำหนด", "วันทำการ", 5, 7, False), ("ความถูกต้องของการบันทึกรายการ", "%", 99.0, 99.8, True), ("จำนวนข้อสังเกตจากผู้ตรวจสอบ", "ข้อ", 1, 4, False)],
    7: [("ระยะเวลาสรรหาเฉลี่ย (Time to Hire)", "วัน", 30, 45, False), ("อัตราการเข้าอบรมหลักสูตรบังคับครบ", "%", 90, 100, True), ("คะแนนความผูกพันของพนักงาน", "%", 70, 80, True)],
    8: [("จำนวน Lead ที่ส่งต่อฝ่ายขาย", "ราย", 300, 900, True), ("อัตราการมีส่วนร่วมบนโซเชียล", "%", 3, 6, True), ("ต้นทุนต่อ Lead", "บาท", 250, 450, False)],
    1: [("การบรรลุเป้ารายได้ขององค์กร", "%", 95, 100, True), ("อัตราการลาออกของพนักงาน", "%", 10, 14, False), ("คะแนนความพึงพอใจลูกค้าองค์กร", "%", 85, 90, True)],
}
talent = {e["id"]: min(1.25, max(0.55, random.gauss(0.97, 0.12))) for e in employees.values()}   # ศักยภาพแฝง
kpis = []
kid = 0
kpi_score = {}
for e in active_emps:
    if e["hire"] > date(2026, 8, 31):
        continue
    weights = random.choice([(50, 30, 20), (40, 30, 30), (40, 40, 20)])
    score = 0.0
    for (name, unit, lo, hi, hib), w in zip(KPI_TEMPLATES[e["dept"]], weights):
        kid += 1
        target = round(random.uniform(lo, hi), 1 if unit in ("%", "ล้านบาท") else 0)
        t = talent[e["id"]] * random.gauss(1.0, 0.06)
        if unit == "%" and hib:
            actual = round(min(100.0, target * (0.9 + 0.1 * t)), 1)
        elif hib:
            actual = round(target * t, 1 if unit == "ล้านบาท" else 0)
        else:
            actual = round(max(0.0, target * (2 - t) + random.choice([0, 0, 1]) * (unit != "นาที")), 0 if unit != "นาที" else 1)
        ach = (actual / target if hib else (target / actual if actual > 0 else 1.2)) if target > 0 else (1.2 if actual == 0 else 0.6)
        score += min(1.2, ach) * w
        kpis.append((kid, e["id"], 2026, name, unit, float(target), float(actual), w, hib))
    kpi_score[e["id"]] = min(100.0, round(score * 0.9, 1))


def rating(k, c):
    s = k * 0.7 + c * 20 * 0.3
    return "A" if s >= 90 else "B+" if s >= 80 else "B" if s >= 70 else "C" if s >= 60 else "D"


COMMENTS = {
    "A": ["ผลงานโดดเด่นเกินเป้าหมายอย่างต่อเนื่อง เป็นแบบอย่างของทีมและพร้อมรับผิดชอบงานที่ใหญ่ขึ้น",
          "ส่งมอบงานคุณภาพสูง ริเริ่มปรับปรุงกระบวนการจนลดเวลาทำงานของทีมได้ชัดเจน"],
    "B+": ["ผลงานดีกว่าเป้าหมายในหลายตัวชี้วัด ควรพัฒนาทักษะการนำเสนอและการมอบหมายงานเพิ่มเติม",
           "รับผิดชอบสูง ทำงานร่วมกับผู้อื่นได้ดี แนะนำให้รับบทพี่เลี้ยงของพนักงานใหม่"],
    "B": ["ผลงานเป็นไปตามเป้าหมาย ควรตั้งเป้าที่ท้าทายขึ้นและพัฒนาทักษะการวิเคราะห์ข้อมูล",
          "ทำงานได้ตามมาตรฐาน ส่งงานตรงเวลา ควรเพิ่มความคิดริเริ่มในการแก้ปัญหา"],
    "C": ["ผลงานต่ำกว่าเป้าหมายบางตัวชี้วัด ต้องติดตามงานใกล้ชิดและวางแผนพัฒนาร่วมกับหัวหน้า",
          "คุณภาพงานยังไม่สม่ำเสมอ แนะนำให้เข้าอบรมทักษะที่เกี่ยวข้องและทบทวนผลทุกเดือน"],
    "D": ["ผลงานไม่ผ่านเกณฑ์ ต้องเข้าแผนพัฒนาผลการปฏิบัติงาน (PIP) ระยะเวลา 90 วัน"],
}
reviews = []
rid = 0
for e in employees.values():
    for year, period, cutoff, rdt in ((2025, "Annual", date(2025, 9, 30), date(2026, 1, 20)), (2026, "Mid-Year", date(2026, 3, 31), date(2026, 7, 15))):
        if e["hire"] > cutoff or (e["term"] and e["term"] < rdt):
            continue
        if e["id"] == ceo["id"]:
            continue
        base = kpi_score.get(e["id"], 85 * talent[e["id"]])
        k = round(min(100.0, max(40.0, base + random.gauss(0, 4) - (2 if year == 2025 else 0))), 1)
        c = round(min(5.0, max(1.5, 3.6 * talent[e["id"]] + random.gauss(0, 0.3))), 1)
        r = rating(k, c)
        rid += 1
        reviews.append((rid, e["id"], year, period, k, c, r, e["mgr"], workday(rdt + timedelta(days=random.randint(0, 9))),
                        r == "A" and e["grade"] <= 6 and random.random() < 0.6, random.choice(COMMENTS[r])))

# ------------------------------------------------------------------ training
COURSES = [  # code, name, category, hours, provider, cost, mandatory, min grade, description
    ("CMP-101", "ปฐมนิเทศพนักงานใหม่ (New Employee Orientation)", "Compliance", 6, "In-house", 0, True, 1, "รู้จักบริษัท วัฒนธรรมองค์กร สวัสดิการ และระบบงานพื้นฐาน สำหรับพนักงานใหม่ทุกคนภายใน 30 วันแรก"),
    ("CMP-102", "จรรยาบรรณธุรกิจและการต่อต้านคอร์รัปชัน", "Compliance", 3, "In-house", 0, True, 1, "ทำความเข้าใจ Code of Conduct การรับของขวัญ ผลประโยชน์ทับซ้อน และช่องทางแจ้งเบาะแส ต้องทบทวนทุกปี"),
    ("CMP-103", "PDPA Awareness สำหรับพนักงาน", "Compliance", 3, "In-house", 0, True, 1, "หลักการคุ้มครองข้อมูลส่วนบุคคลและแนวปฏิบัติในการจัดการข้อมูลลูกค้าและพนักงาน ต้องทบทวนทุกปี"),
    ("SAF-101", "ความปลอดภัยในการทำงานและการยกเคลื่อนย้าย", "Safety", 6, "In-house", 0, True, 1, "บังคับสำหรับพนักงานฝ่ายปฏิบัติการทุกคน ครอบคลุมการใช้อุปกรณ์ป้องกันและการยกของอย่างถูกวิธี"),
    ("SAF-201", "การขับรถยกอย่างปลอดภัย (Forklift)", "Safety", 12, "สถาบันฝึกอบรมความปลอดภัยเดโม", 3500, False, 1, "ภาคทฤษฎีและปฏิบัติพร้อมทดสอบ สำหรับพนักงานคลังสินค้าที่ต้องขับรถยก"),
    ("SFT-101", "การสื่อสารอย่างมีประสิทธิภาพ", "Soft Skills", 6, "In-house", 0, False, 1, "ฝึกการฟัง การให้ข้อมูล และการเขียนอีเมลงานให้กระชับชัดเจน"),
    ("SFT-102", "การบริการลูกค้าเชิงรุก (Service Mind)", "Soft Skills", 6, "In-house", 0, False, 1, "เทคนิครับมือลูกค้าและการเปลี่ยนข้อร้องเรียนเป็นโอกาส เหมาะกับฝ่ายบริการลูกค้าและฝ่ายขาย"),
    ("SFT-201", "ทักษะการนำเสนอและ Storytelling ด้วยข้อมูล", "Soft Skills", 12, "เดโม อะคาเดมี", 6500, False, 2, "ออกแบบสไลด์และเล่าเรื่องด้วยข้อมูลเพื่อโน้มน้าวผู้บริหาร"),
    ("TEC-101", "Excel สำหรับงานวิเคราะห์ข้อมูล", "Technical", 12, "In-house", 0, False, 1, "PivotTable, XLOOKUP และการทำแดชบอร์ดเบื้องต้น"),
    ("TEC-201", "การใช้ AI Assistant ในงานประจำวัน", "Technical", 6, "In-house", 0, False, 1, "การเขียน Prompt การตรวจสอบผลลัพธ์ และข้อควรระวังด้านข้อมูลลับเมื่อใช้ AI"),
    ("TEC-202", "เทคนิคการขายเชิงที่ปรึกษา (Consultative Selling)", "Technical", 12, "เดโม อะคาเดมี", 8000, False, 2, "วิเคราะห์ความต้องการลูกค้าและออกแบบข้อเสนอที่สร้างคุณค่า สำหรับทีมขาย"),
    ("TEC-301", "การบริหารโครงการเบื้องต้น (Project Management)", "Technical", 18, "เดโม อะคาเดมี", 12000, False, 3, "วางแผน ติดตาม และบริหารความเสี่ยงของโครงการ"),
    ("LDR-101", "หัวหน้างานมือใหม่ (First-time Supervisor)", "Leadership", 12, "In-house", 0, False, 3, "บทบาทหัวหน้างาน การมอบหมายงาน และการให้ Feedback สำหรับผู้ที่เพิ่งรับตำแหน่งหัวหน้า"),
    ("LDR-201", "การโค้ชและพัฒนาทีม (Coaching for Performance)", "Leadership", 12, "เดโม อะคาเดมี", 9500, False, 4, "ทักษะการโค้ช การตั้งเป้าหมาย และการสนทนาเพื่อพัฒนาผลงาน"),
    ("LDR-301", "ภาวะผู้นำเชิงกลยุทธ์ (Strategic Leadership)", "Leadership", 24, "สถาบันผู้นำเดโม", 35000, False, 6, "การคิดเชิงกลยุทธ์ การนำการเปลี่ยนแปลง และการบริหารผู้มีส่วนได้ส่วนเสีย สำหรับผู้บริหาร"),
    ("LDR-302", "การสัมภาษณ์และคัดเลือกบุคลากรแบบ Structured Interview", "Leadership", 6, "In-house", 0, False, 3, "ออกแบบคำถามตาม Competency และให้คะแนนอย่างเป็นระบบ สำหรับ Hiring Manager"),
]
courses = [(i + 1,) + c[:8] for i, c in enumerate(COURSES)]
cid_of = {c[1]: c[0] for c in courses}
trainings = []
tid = 0


def add_training(e, code, d, status=None):
    global tid
    if e["term"] and d > e["term"]:
        return
    tid += 1
    st = status or ("Enrolled" if d > TODAY else random.choices(["Completed", "No-show"], [94, 6])[0])
    trainings.append((tid, e["id"], cid_of[code], workday(d), st, round(random.uniform(62, 98), 1) if st == "Completed" else None))


skip_mandatory = set(random.sample([e["id"] for e in active_emps if e["hire"] < date(2026, 6, 1)], 14))
for e in employees.values():
    add_training(e, "CMP-101", e["hire"] + timedelta(days=random.randint(3, 25)), "Completed" if e["hire"] + timedelta(days=25) <= TODAY else None)
    for code in ("CMP-102", "CMP-103"):
        if e["hire"] < date(2026, 7, 1) and not (e["id"] in skip_mandatory and code == random.choice(["CMP-102", "CMP-103"])):
            add_training(e, code, rdate(max(e["hire"] + timedelta(days=20), date(2026, 1, 15)), date(2026, 9, 30)))
    if e["dept"] == 2 and e["grade"] <= 3 and e["id"] not in skip_mandatory:
        add_training(e, "SAF-101", e["hire"] + timedelta(days=random.randint(5, 40)) if e["hire"] > date(2025, 1, 1) else rdate(date(2025, 2, 1), date(2025, 11, 30)))
    pool = [c for c in COURSES if not c[6] and c[7] <= e["grade"]]
    if e["dept"] not in (2,):
        pool = [c for c in pool if c[0] != "SAF-201"]
    if e["dept"] not in (3, 8):
        pool = [c for c in pool if c[0] != "TEC-202"]
    for c in random.sample(pool, min(len(pool), random.choice([0, 1, 1, 2, 2, 3]))):
        add_training(e, c[0], rdate(max(e["hire"] + timedelta(days=45), date(2025, 2, 1)), date(2026, 12, 18)))
trainings.sort(key=lambda r: (r[3], r[1]))
trainings = [(i + 1,) + r[1:] for i, r in enumerate(trainings)]

# ------------------------------------------------------------------ recruitment
pos_by_title = {p[1]: p for p in positions}
REQS = [  # title, open date, target start, headcount, status, reason
    ("Warehouse Operator", date(2026, 10, 5), date(2026, 12, 1), 3, "Open", "Replacement"),
    ("Sales Executive", date(2026, 9, 21), date(2026, 12, 1), 2, "Open", "Replacement"),
    ("Customer Service Officer", date(2026, 10, 19), date(2026, 12, 15), 2, "Open", "Replacement"),
    ("Data Analyst", date(2026, 9, 7), date(2026, 12, 1), 1, "Open", "New Headcount"),
    ("Software Engineer", date(2026, 8, 17), date(2026, 11, 2), 1, "Open", "New Headcount"),
    ("Digital Marketing Specialist", date(2026, 10, 26), date(2027, 1, 4), 1, "Open", "New Headcount"),
    ("Inventory Controller", date(2026, 6, 8), date(2026, 8, 3), 1, "Filled", "Replacement"),
    ("Accountant", date(2026, 5, 11), date(2026, 7, 1), 1, "Filled", "Replacement"),
    ("HR Officer", date(2026, 9, 14), date(2027, 1, 4), 1, "On Hold", "New Headcount"),
]
reqs, candidates = [], []
cand_id = 0
SOURCES = ["JobsDB", "JobsDB", "LinkedIn", "LinkedIn", "Referral", "Walk-in", "Agency", "เว็บไซต์บริษัท"]
EDU = ["ปวส.", "ปริญญาตรี", "ปริญญาตรี", "ปริญญาตรี", "ปริญญาโท"]
for i, (title, od, ts, hc, st, why) in enumerate(REQS, start=1):
    p = pos_by_title[title]
    dept = p[3]
    seniors = [e for e in by_dept[dept] if e["status"] != "Separated" and e["grade"] > p[4] and e["grade"] >= 3]
    # The hiring manager is a manager (grade 5+) when the department has one.
    managers = [e for e in seniors if e["grade"] >= 5]
    hm = min(managers or seniors, key=lambda e: e["grade"])["id"]
    reqs.append((i, f"REQ-2026-{i:03d}", p[0], dept, hm, od, ts, hc, st, why))
    lo, mid, hi = band(p[4])
    n = {"Open": random.randint(6, 9), "Filled": 5, "On Hold": 3}[st]
    for j in range(n):
        cand_id += 1
        g, fn, ln = new_person()
        applied = rdate(od + timedelta(days=1), min(TODAY - timedelta(days=2), od + timedelta(days=40)))
        if st == "Filled":
            stage = "Hired" if j == 0 else random.choice(["Rejected", "Rejected", "Interview"])
        elif st == "On Hold":
            stage = random.choice(["Applied", "Screening"])
        else:
            stage = random.choices(["Applied", "Screening", "Interview", "Offer", "Rejected"], [20, 25, 30, 8, 17])[0]
        score = round(random.uniform(58, 93), 1) if stage in ("Interview", "Offer", "Hired") or (stage == "Rejected" and random.random() < 0.5) else None
        exp = max(0, int(random.gauss(2 + (p[4] - 1) * 2.5, 2)))
        candidates.append((cand_id, i, f"{fn} {ln}", random.choice(SOURCES), exp, random.choice(EDU),
                           float(round(random.uniform(lo * 0.95, mid * 1.12) / 500) * 500), stage, score, applied))

# ------------------------------------------------------------------ headcount plan
plan = []
for d in DEPTS:
    act = [e for e in by_dept[d[0]] if e["status"] != "Separated"]
    budget26 = sum(p[5] for p in positions if p[3] == d[0])
    payroll = sum(e["salary"] for e in act) * 12
    avg = payroll / len(act) / 12
    plan.append((d[0], 2026, budget26, float(round((payroll + (budget26 - len(act)) * avg * 12) * 1.03, -3))))
    growth = {2: 4, 3: 2, 4: 1, 5: 2}.get(d[0], 0)
    plan.append((d[0], 2027, budget26 + growth, float(round((payroll + (budget26 + growth - len(act)) * avg * 12) * 1.08, -3))))

# ------------------------------------------------------------------ write SQL
out = ["/* สร้างโดย tools/generate_hr_data.py — ข้อมูลสมมติทั้งหมด ห้ามแก้ไฟล์นี้ด้วยมือ */", "USE HRDB;", "GO", "SET NOCOUNT ON;", "GO"]
insert("Departments", ["DepartmentID", "DepartmentName", "DepartmentNameTH", "CostCenter"], DEPTS, out)
insert("JobGrades", ["Grade", "GradeName", "GradeNameTH", "MinSalary", "MidSalary", "MaxSalary"], GRADES, out)
insert("Positions", ["PositionID", "PositionTitle", "PositionTitleTH", "DepartmentID", "Grade", "HeadcountBudget", "KeyResponsibilities"], positions, out)
emp_rows = [(e["id"], e["code"], e["fn"], e["ln"], e["gender"], e["birth"], e["hire"], e["dept"], e["pos"], e["grade"], None,
             e["etype"], e["status"], e["salary"], e["loc"], e["email"], e["term"]) for e in sorted(employees.values(), key=lambda x: x["id"])]
insert("Employees", ["EmployeeID", "EmployeeCode", "FirstNameTH", "LastNameTH", "Gender", "BirthDate", "HireDate", "DepartmentID", "PositionID",
                     "Grade", "ManagerID", "EmploymentType", "EmploymentStatus", "BaseSalary", "WorkLocation", "Email", "TerminationDate"], emp_rows, out)
out.append("\n-- สายการบังคับบัญชา")
for e in sorted(employees.values(), key=lambda x: x["id"]):
    if e["mgr"]:
        out.append(f"UPDATE dbo.Employees SET ManagerID = {e['mgr']} WHERE EmployeeID = {e['id']};")
for d, h in dept_head.items():
    out.append(f"UPDATE dbo.Departments SET HeadEmployeeID = {h} WHERE DepartmentID = {d};")
out.append("GO")
insert("LeaveTypes", ["LeaveTypeID", "LeaveTypeName", "LeaveTypeNameTH", "AnnualEntitlementDays", "IsPaid"], LEAVE_TYPES, out)
insert("LeaveRequests", ["LeaveRequestID", "EmployeeID", "LeaveTypeID", "StartDate", "EndDate", "LeaveDays", "Status", "Reason", "RequestedDate"], leaves, out)
insert("AttendanceMonthly", ["EmployeeID", "YearMonth", "WorkingDays", "PresentDays", "LateCount", "AbsentDays", "OvertimeHours"], attendance, out)
insert("EmployeeKPIs", ["KPIID", "EmployeeID", "KPIYear", "KPIName", "Unit", "TargetValue", "ActualValue", "WeightPercent", "HigherIsBetter"], kpis, out)
insert("PerformanceReviews", ["ReviewID", "EmployeeID", "ReviewYear", "ReviewPeriod", "KPIScore", "CompetencyScore", "OverallRating", "ReviewerID",
                              "ReviewDate", "PromotionRecommended", "ReviewerComment"], reviews, out)
insert("TrainingCourses", ["CourseID", "CourseCode", "CourseName", "Category", "DurationHours", "Provider", "CostPerPerson", "IsMandatory", "MinGrade"],
       [tuple(float(v) if i == 6 else v for i, v in enumerate(c)) for c in courses], out)
insert("TrainingRecords", ["TrainingRecordID", "EmployeeID", "CourseID", "TrainingDate", "Status", "Score"], trainings, out)
insert("JobRequisitions", ["RequisitionID", "RequisitionCode", "PositionID", "DepartmentID", "HiringManagerID", "OpenDate", "TargetStartDate",
                           "Headcount", "Status", "RequisitionReason"], reqs, out)
insert("Candidates", ["CandidateID", "RequisitionID", "CandidateName", "Source", "YearsExperience", "HighestEducation", "ExpectedSalary", "Stage",
                      "InterviewScore", "AppliedDate"], candidates, out)
insert("Separations", ["SeparationID", "EmployeeID", "SeparationDate", "SeparationType", "ReasonCategory", "NoticeDays", "RehireEligible",
                       "ExitInterviewDone", "ExitInterviewNote"], sorted(separations, key=lambda r: r[2]), out)
insert("HeadcountPlan", ["DepartmentID", "PlanYear", "BudgetHeadcount", "BudgetSalaryAnnual"], plan, out)
(ROOT / "database" / "02_seed.sql").write_text("\n".join(out) + "\n", encoding="utf-8")

# ------------------------------------------------------------------ training catalog document (ตรงกับตาราง TrainingCourses)
cat_th = {"Compliance": "หลักสูตรบังคับด้านกฎระเบียบ (Compliance)", "Safety": "ความปลอดภัย (Safety)", "Soft Skills": "ทักษะการทำงาน (Soft Skills)",
          "Technical": "ทักษะเฉพาะทาง (Technical)", "Leadership": "ภาวะผู้นำ (Leadership)"}
doc = ["# แคตตาล็อกหลักสูตรฝึกอบรม ประจำปี 2569 (Training Catalog 2026)", "",
       "> เอกสารตัวอย่างของ บริษัท เดโม จำกัด (บริษัทสมมติ) ใช้ประกอบการอบรมเท่านั้น", "",
       "ฝ่ายทรัพยากรบุคคลจัดทำแคตตาล็อกนี้เพื่อให้พนักงานและหัวหน้างานใช้วางแผนพัฒนารายบุคคล (IDP) "
       "พนักงานแต่ละคนควรมีชั่วโมงอบรมไม่น้อยกว่า 18 ชั่วโมงต่อปี หลักสูตรที่ระบุว่า **บังคับ** ต้องเข้าเรียนให้ครบตามกำหนด", ""]
for cat in ["Compliance", "Safety", "Soft Skills", "Technical", "Leadership"]:
    doc += [f"## {cat_th[cat]}", ""]
    for c in COURSES:
        if c[2] != cat:
            continue
        grade_th = GRADES[c[7] - 1][2]
        doc += [f"### {c[0]} {c[1]}", "",
                f"- ระยะเวลา: {c[3]} ชั่วโมง",
                f"- ผู้จัด: {c[4]}",
                f"- ค่าใช้จ่ายต่อคน: {'ไม่มีค่าใช้จ่าย' if c[5] == 0 else format(c[5], ',') + ' บาท'}",
                f"- ประเภท: {'บังคับ' if c[6] else 'เลือกเรียน'}",
                f"- กลุ่มเป้าหมาย: ระดับ {c[7]} ({grade_th}) ขึ้นไป",
                f"- รายละเอียด: {c[8]}", ""]
doc += ["## เส้นทางการเรียนรู้ที่แนะนำ (Learning Path)", "",
        "- **พนักงานใหม่ (30 วันแรก):** CMP-101 → CMP-102 → CMP-103 และ SAF-101 สำหรับฝ่ายปฏิบัติการ",
        "- **พนักงานระดับ 1-2 ที่ต้องการเติบโต:** SFT-101 → TEC-101 → TEC-201 → SFT-201",
        "- **ผู้ที่เพิ่งเป็นหัวหน้างาน (ระดับ 3):** LDR-101 → LDR-302 → TEC-301",
        "- **ผู้จัดการ (ระดับ 4-5):** LDR-201 → SFT-201 → TEC-301",
        "- **ผู้บริหาร (ระดับ 6 ขึ้นไป):** LDR-301", "",
        "## การลงทะเบียน", "",
        "แจ้งความประสงค์ผ่านหัวหน้างานและส่งแบบฟอร์มขออบรมถึงฝ่ายทรัพยากรบุคคลล่วงหน้าอย่างน้อย 10 วันทำการ "
        "หลักสูตรภายนอกที่มีค่าใช้จ่ายเกิน 10,000 บาทต่อคน ต้องได้รับอนุมัติจากผู้อำนวยการฝ่าย "
        "ผู้ที่ลงทะเบียนแล้วไม่เข้าเรียนโดยไม่แจ้งล่วงหน้า (No-show) จะถูกบันทึกในประวัติการอบรม", ""]
(ROOT / "hr-documents" / "training-catalog.md").write_text("\n".join(doc), encoding="utf-8")

act = len(active_emps)
print(f"employees={len(employees)} (active+probation={act}, separated={len(employees) - act}) positions={len(positions)}")
print(f"leaves={len(leaves)} attendance={len(attendance)} kpis={len(kpis)} reviews={len(reviews)} trainings={len(trainings)}")
print(f"reqs={len(reqs)} candidates={len(candidates)} separations={len(separations)} plan={len(plan)}")
print("probation:", sum(1 for e in active_emps if e["status"] == "Probation"), "| by dept:",
      {d[1]: sum(1 for e in active_emps if e["dept"] == d[0]) for d in DEPTS})
from collections import Counter
print("ratings 2026:", Counter(r[6] for r in reviews if r[2] == 2026))
print("sep types:", Counter(s[3] for s in separations), "| reasons:", Counter(s[4] for s in separations))
