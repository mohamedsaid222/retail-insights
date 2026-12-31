"""Generate the JS data asset used by the static dashboard."""
from pathlib import Path
import json
src=Path("data/processed/dashboard_data.json"); dst=Path("dashboard_data.js")
if not src.exists(): raise SystemExit("Run python clean_data.py first.")
dst.write_text("window.RETAIL_DATA = "+json.dumps(json.loads(src.read_text(encoding="utf-8")),ensure_ascii=False,separators=(",",":"))+";\n",encoding="utf-8")
print(f"Created {dst}")
