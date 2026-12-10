/* สร้างฐานข้อมูล HRDB (collation ภาษาไทย) — รันครั้งแรกครั้งเดียว */
IF DB_ID('HRDB') IS NULL
    CREATE DATABASE HRDB COLLATE Thai_100_CI_AS;
GO
