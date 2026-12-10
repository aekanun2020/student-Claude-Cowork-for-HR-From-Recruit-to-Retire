#!/bin/bash
# หยุด Lab โดยเก็บข้อมูลไว้ (เริ่มใหม่ด้วย ./start.sh)
cd "$(dirname "$0")" || exit 1
docker compose stop
