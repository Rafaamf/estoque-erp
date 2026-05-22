import json
import os
import sys
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
project_dir = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_dir))

from app.main import app


output_path = project_dir / "openapi.json"
output_path.write_text(
    json.dumps(app.openapi(), ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)
