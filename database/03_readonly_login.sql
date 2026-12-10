/* บัญชีอ่านอย่างเดียวสำหรับ MCP Server
   Claude ต่อฐานข้อมูลด้วยบัญชีนี้ จึง SELECT ได้อย่างเดียว แก้ไขหรือลบข้อมูลไม่ได้ */
IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name = 'hr_reader')
    CREATE LOGIN hr_reader WITH PASSWORD = '$(HR_READER_PASSWORD)', CHECK_POLICY = OFF, DEFAULT_DATABASE = HRDB;
ELSE
    ALTER LOGIN hr_reader WITH PASSWORD = '$(HR_READER_PASSWORD)', CHECK_POLICY = OFF;
GO
USE HRDB;
GO
IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = 'hr_reader')
    CREATE USER hr_reader FOR LOGIN hr_reader;
ALTER ROLE db_datareader ADD MEMBER hr_reader;
GRANT VIEW DEFINITION TO hr_reader;
GO
