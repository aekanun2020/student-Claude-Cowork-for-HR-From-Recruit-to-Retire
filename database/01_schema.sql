/* ============================================================
   HRDB — ฐานข้อมูล HR ตัวอย่างสำหรับหลักสูตร
   "Claude Cowork for HR: From Recruit to Retire"

   ข้อมูลทั้งหมดเป็นข้อมูลสมมติ (บริษัท เดโม จำกัด) สร้างด้วยสคริปต์
   tools/generate_hr_data.py ไม่ใช่ข้อมูลบุคคลจริง
   ============================================================ */
USE HRDB;
GO

/* ---------- โครงสร้างองค์กร ---------- */
CREATE TABLE dbo.Departments (
    DepartmentID      INT           NOT NULL PRIMARY KEY,
    DepartmentName    NVARCHAR(60)  NOT NULL,   -- ชื่อแผนก (อังกฤษ) เช่น Operations
    DepartmentNameTH  NVARCHAR(60)  NOT NULL,   -- ชื่อแผนก (ไทย)
    CostCenter        VARCHAR(10)   NOT NULL,
    HeadEmployeeID    INT           NULL        -- หัวหน้าแผนก (FK เพิ่มหลังสร้าง Employees)
);

CREATE TABLE dbo.JobGrades (
    Grade        INT            NOT NULL PRIMARY KEY,  -- 1 (Staff) ถึง 8 (C-Level)
    GradeName    NVARCHAR(40)   NOT NULL,
    GradeNameTH  NVARCHAR(40)   NOT NULL,
    MinSalary    DECIMAL(12,2)  NOT NULL,              -- Salary Band: ขั้นต่ำ (บาท/เดือน)
    MidSalary    DECIMAL(12,2)  NOT NULL,
    MaxSalary    DECIMAL(12,2)  NOT NULL
);

CREATE TABLE dbo.Positions (
    PositionID       INT            NOT NULL PRIMARY KEY,
    PositionTitle    NVARCHAR(80)   NOT NULL,
    PositionTitleTH  NVARCHAR(80)   NOT NULL,
    DepartmentID     INT            NOT NULL REFERENCES dbo.Departments(DepartmentID),
    Grade            INT            NOT NULL REFERENCES dbo.JobGrades(Grade),
    HeadcountBudget  INT            NOT NULL,          -- อัตรากำลังที่อนุมัติของตำแหน่งนี้
    KeyResponsibilities NVARCHAR(400) NULL             -- หน้าที่หลักโดยย่อ (ใช้ร่าง JD)
);

/* ---------- พนักงาน ---------- */
CREATE TABLE dbo.Employees (
    EmployeeID       INT            NOT NULL PRIMARY KEY,
    EmployeeCode     VARCHAR(10)    NOT NULL UNIQUE,   -- เช่น EMP1001
    FirstNameTH      NVARCHAR(50)   NOT NULL,
    LastNameTH       NVARCHAR(50)   NOT NULL,
    Gender           NVARCHAR(10)   NOT NULL,          -- ชาย / หญิง
    BirthDate        DATE           NOT NULL,
    HireDate         DATE           NOT NULL,
    DepartmentID     INT            NOT NULL REFERENCES dbo.Departments(DepartmentID),
    PositionID       INT            NOT NULL REFERENCES dbo.Positions(PositionID),
    Grade            INT            NOT NULL REFERENCES dbo.JobGrades(Grade),
    ManagerID        INT            NULL REFERENCES dbo.Employees(EmployeeID),
    EmploymentType   NVARCHAR(20)   NOT NULL,          -- Permanent / Contract
    EmploymentStatus NVARCHAR(20)   NOT NULL,          -- Active / Probation / Separated
    BaseSalary       DECIMAL(12,2)  NOT NULL,          -- บาท/เดือน
    WorkLocation     NVARCHAR(60)   NOT NULL,
    Email            VARCHAR(80)    NOT NULL,
    TerminationDate  DATE           NULL               -- วันสิ้นสุดการเป็นพนักงาน (ถ้ามี)
);

ALTER TABLE dbo.Departments
    ADD CONSTRAINT FK_Departments_Head FOREIGN KEY (HeadEmployeeID) REFERENCES dbo.Employees(EmployeeID);

/* ---------- การลาและการมาทำงาน ---------- */
CREATE TABLE dbo.LeaveTypes (
    LeaveTypeID            INT           NOT NULL PRIMARY KEY,
    LeaveTypeName          NVARCHAR(40)  NOT NULL,
    LeaveTypeNameTH        NVARCHAR(40)  NOT NULL,
    AnnualEntitlementDays  INT           NOT NULL,     -- สิทธิ์ต่อปีตามนโยบายบริษัท (ลาป่วย: จำนวนวันสูงสุดที่ได้รับค่าจ้าง ไม่ใช่เพดานการลา)
    IsPaid                 BIT           NOT NULL
);

CREATE TABLE dbo.LeaveRequests (
    LeaveRequestID  INT            NOT NULL PRIMARY KEY,
    EmployeeID      INT            NOT NULL REFERENCES dbo.Employees(EmployeeID),
    LeaveTypeID     INT            NOT NULL REFERENCES dbo.LeaveTypes(LeaveTypeID),
    StartDate       DATE           NOT NULL,
    EndDate         DATE           NOT NULL,
    LeaveDays       DECIMAL(4,1)   NOT NULL,           -- จำนวนวันลา (0.5 = ครึ่งวัน)
    Status          NVARCHAR(20)   NOT NULL,           -- Approved / Pending / Rejected
    Reason          NVARCHAR(200)  NULL,
    RequestedDate   DATE           NOT NULL
);

CREATE TABLE dbo.AttendanceMonthly (
    EmployeeID     INT           NOT NULL REFERENCES dbo.Employees(EmployeeID),
    YearMonth      CHAR(7)       NOT NULL,             -- 'YYYY-MM'
    WorkingDays    INT           NOT NULL,             -- วันทำงานของเดือน
    PresentDays    DECIMAL(4,1)  NOT NULL,
    LateCount      INT           NOT NULL,             -- จำนวนครั้งที่มาสาย
    AbsentDays     DECIMAL(4,1)  NOT NULL,             -- ขาดงานโดยไม่ลา
    OvertimeHours  DECIMAL(5,1)  NOT NULL,
    CONSTRAINT PK_AttendanceMonthly PRIMARY KEY (EmployeeID, YearMonth)
);

/* ---------- ผลการปฏิบัติงาน ---------- */
CREATE TABLE dbo.EmployeeKPIs (
    KPIID         INT            NOT NULL PRIMARY KEY,
    EmployeeID    INT            NOT NULL REFERENCES dbo.Employees(EmployeeID),
    KPIYear       INT            NOT NULL,
    KPIName       NVARCHAR(120)  NOT NULL,
    Unit          NVARCHAR(30)   NOT NULL,
    TargetValue   DECIMAL(14,2)  NOT NULL,
    ActualValue   DECIMAL(14,2)  NOT NULL,             -- ผลสะสม ณ สิ้นเดือน ต.ค. 2026
    WeightPercent INT            NOT NULL,             -- น้ำหนัก (รวม 100 ต่อคน)
    HigherIsBetter BIT           NOT NULL              -- 1 = ยิ่งมากยิ่งดี, 0 = ยิ่งน้อยยิ่งดี
);

CREATE TABLE dbo.PerformanceReviews (
    ReviewID             INT            NOT NULL PRIMARY KEY,
    EmployeeID           INT            NOT NULL REFERENCES dbo.Employees(EmployeeID),
    ReviewYear           INT            NOT NULL,
    ReviewPeriod         NVARCHAR(20)   NOT NULL,      -- Annual / Mid-Year
    KPIScore             DECIMAL(5,1)   NOT NULL,      -- 0-100
    CompetencyScore      DECIMAL(3,1)   NOT NULL,      -- 1.0-5.0
    OverallRating        NVARCHAR(2)    NOT NULL,      -- A / B+ / B / C / D
    ReviewerID           INT            NULL REFERENCES dbo.Employees(EmployeeID),
    ReviewDate           DATE           NOT NULL,
    PromotionRecommended BIT            NOT NULL,
    ReviewerComment      NVARCHAR(400)  NULL
);

/* ---------- การฝึกอบรม ---------- */
CREATE TABLE dbo.TrainingCourses (
    CourseID       INT            NOT NULL PRIMARY KEY,
    CourseCode     VARCHAR(10)    NOT NULL UNIQUE,
    CourseName     NVARCHAR(120)  NOT NULL,
    Category       NVARCHAR(40)   NOT NULL,            -- Compliance / Leadership / Technical / Soft Skills / Safety
    DurationHours  INT            NOT NULL,
    Provider       NVARCHAR(60)   NOT NULL,            -- In-house / ชื่อสถาบันภายนอก (สมมติ)
    CostPerPerson  DECIMAL(10,2)  NOT NULL,
    IsMandatory    BIT            NOT NULL,            -- 1 = หลักสูตรบังคับ
    MinGrade       INT            NOT NULL             -- ระดับงานต่ำสุดที่เป็นกลุ่มเป้าหมาย
);

CREATE TABLE dbo.TrainingRecords (
    TrainingRecordID INT           NOT NULL PRIMARY KEY,
    EmployeeID       INT           NOT NULL REFERENCES dbo.Employees(EmployeeID),
    CourseID         INT           NOT NULL REFERENCES dbo.TrainingCourses(CourseID),
    TrainingDate     DATE          NOT NULL,
    Status           NVARCHAR(20)  NOT NULL,           -- Completed / Enrolled / No-show
    Score            DECIMAL(5,1)  NULL                -- คะแนนหลังเรียน (ถ้ามี)
);

/* ---------- การสรรหา ---------- */
CREATE TABLE dbo.JobRequisitions (
    RequisitionID    INT            NOT NULL PRIMARY KEY,
    RequisitionCode  VARCHAR(12)    NOT NULL UNIQUE,
    PositionID       INT            NOT NULL REFERENCES dbo.Positions(PositionID),
    DepartmentID     INT            NOT NULL REFERENCES dbo.Departments(DepartmentID),
    HiringManagerID  INT            NOT NULL REFERENCES dbo.Employees(EmployeeID),
    OpenDate         DATE           NOT NULL,
    TargetStartDate  DATE           NOT NULL,
    Headcount        INT            NOT NULL,
    Status           NVARCHAR(20)   NOT NULL,          -- Open / Filled / On Hold
    RequisitionReason NVARCHAR(100) NOT NULL           -- Replacement / New Headcount
);

CREATE TABLE dbo.Candidates (
    CandidateID      INT            NOT NULL PRIMARY KEY,
    RequisitionID    INT            NOT NULL REFERENCES dbo.JobRequisitions(RequisitionID),
    CandidateName    NVARCHAR(100)  NOT NULL,
    Source           NVARCHAR(40)   NOT NULL,          -- JobsDB / LinkedIn / Referral / Walk-in / Agency
    YearsExperience  INT            NOT NULL,
    HighestEducation NVARCHAR(40)   NOT NULL,
    ExpectedSalary   DECIMAL(12,2)  NOT NULL,
    Stage            NVARCHAR(30)   NOT NULL,          -- Applied / Screening / Interview / Offer / Hired / Rejected
    InterviewScore   DECIMAL(4,1)   NULL,              -- 0-100 (เฉพาะผู้ที่สัมภาษณ์แล้ว)
    AppliedDate      DATE           NOT NULL
);

/* ---------- การพ้นสภาพ ---------- */
CREATE TABLE dbo.Separations (
    SeparationID       INT            NOT NULL PRIMARY KEY,
    EmployeeID         INT            NOT NULL REFERENCES dbo.Employees(EmployeeID),
    SeparationDate     DATE           NOT NULL,
    SeparationType     NVARCHAR(30)   NOT NULL,        -- Resignation / Retirement / Termination / End of Contract
    ReasonCategory     NVARCHAR(60)   NOT NULL,        -- หมวดเหตุผลหลัก
    NoticeDays         INT            NOT NULL,
    RehireEligible     BIT            NOT NULL,
    ExitInterviewDone  BIT            NOT NULL,
    ExitInterviewNote  NVARCHAR(500)  NULL
);

/* ---------- แผนอัตรากำลัง ---------- */
CREATE TABLE dbo.HeadcountPlan (
    DepartmentID       INT            NOT NULL REFERENCES dbo.Departments(DepartmentID),
    PlanYear           INT            NOT NULL,
    BudgetHeadcount    INT            NOT NULL,
    BudgetSalaryAnnual DECIMAL(14,2)  NOT NULL,        -- งบเงินเดือนทั้งปี (บาท)
    CONSTRAINT PK_HeadcountPlan PRIMARY KEY (DepartmentID, PlanYear)
);
GO
