"""Add sample records through the REST API, for demonstration only."""

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "frontend"))

import api_client as api  # noqa: E402

SAMPLES = [
    ("National Merit Scholarship", "Ministry of Education", "2026-07-14", "Selected"),
    ("Post-Matric Scholarship", "Government of Karnataka", "2026-08-03", "Applied"),
    ("Engineering Excellence Award", "Tata Trusts", "2026-08-21", "Rejected"),
    ("Women in Technology Grant", "Tata Trusts", "2026-09-05", "Applied"),
    ("Undergraduate Support Scholarship", "Reliance Foundation", "2026-09-18", "Selected"),
    ("Need-Based Education Grant", "Tata Trusts", "2026-10-02", "Selected"),
    ("Digital Skills Scholarship", "Infosys Foundation", "2026-10-27", "Rejected"),
    ("Future Engineers Scholarship", "Reliance Foundation", "2026-11-11", "Applied"),
]

for name, provider, applied_date, status in SAMPLES:
    try:
        record = api.add_application(name, provider, date.fromisoformat(applied_date), status)
        print(f"added {record['application_id']}: {name}")
    except api.ApiError as error:
        print(f"skipped {name}: {error}")
