#!/bin/bash
# สร้างและเติมข้อมูล HRDB ครั้งแรก (รันอัตโนมัติโดย service "db-init" ใน docker-compose.yml)
# ตั้ง RESET_DB=1 เพื่อลบแล้วสร้างฐานข้อมูลใหม่จากศูนย์
set -euo pipefail
SQLCMD="/opt/mssql-tools18/bin/sqlcmd -S sqlserver -U sa -C -b -f 65001"
export SQLCMDPASSWORD="$MSSQL_SA_PASSWORD"

echo "[db-init] รอ SQL Server..."
for i in $(seq 1 60); do
  $SQLCMD -Q "SELECT 1" >/dev/null 2>&1 && break
  sleep 2
done

if [ "${RESET_DB:-0}" = "1" ]; then
  echo "[db-init] RESET_DB=1 -> ลบฐานข้อมูล HRDB เดิม"
  $SQLCMD -Q "IF DB_ID('HRDB') IS NOT NULL BEGIN ALTER DATABASE HRDB SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE HRDB; END"
fi

HAS_DATA=$($SQLCMD -h -1 -W -Q "SET NOCOUNT ON; SELECT CASE WHEN DB_ID('HRDB') IS NOT NULL AND OBJECT_ID('HRDB.dbo.HeadcountPlan') IS NOT NULL THEN 1 ELSE 0 END" | tr -d '[:space:]')
if [ "$HAS_DATA" = "1" ]; then
  echo "[db-init] พบ HRDB อยู่แล้ว ข้ามการสร้างข้อมูล"
else
  echo "[db-init] สร้าง HRDB และเติมข้อมูลตัวอย่าง..."
  $SQLCMD -Q "IF DB_ID('HRDB') IS NOT NULL DROP DATABASE HRDB"
  $SQLCMD -i /init/00_create_database.sql
  $SQLCMD -i /init/01_schema.sql
  $SQLCMD -i /init/02_seed.sql
fi

$SQLCMD -v HR_READER_PASSWORD="$HR_READER_PASSWORD" -i /init/03_readonly_login.sql
$SQLCMD -d HRDB -h -1 -W -Q "SET NOCOUNT ON; SELECT CONCAT('[db-init] พร้อมใช้งาน: พนักงาน ', COUNT(*), ' คน') FROM dbo.Employees"
