#!/bin/sh
set -e

# Simple Python-based wait-for-postgres loop (uses DATABASE_URL)
echo "Waiting for Postgres..."

python - <<'PY'
import time, os, sys
from urllib.parse import urlparse
import psycopg2

DATABASE_URL = os.environ.get("DATABASE_URL")
if not DATABASE_URL:
    print("DATABASE_URL not set; exiting", file=sys.stderr)
    sys.exit(1)

parsed = urlparse(DATABASE_URL)
host = parsed.hostname or "db"
port = parsed.port or 5432
user = parsed.username or "postgres"
password = parsed.password or ""
dbname = parsed.path.lstrip("/") or "taskdb"

for i in range(60):
    try:
        conn = psycopg2.connect(host=host, port=port, user=user, password=password, dbname=dbname)
        conn.close()
        print("Postgres is up")
        sys.exit(0)
    except Exception as e:
        print(f"Waiting for Postgres ({i+1}/60): {e}")
        time.sleep(1)

print("Postgres did not become available in time", file=sys.stderr)
sys.exit(1)
PY

echo "Starting uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
