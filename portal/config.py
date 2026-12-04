import os
from pathlib import Path


DEMO_MODE = os.getenv("PORTAL_DEMO") == "1"
ACADEMIC_API_URL = os.getenv("ACADEMIC_API_URL", "http://127.0.0.1:5001")
FINANCE_API_URL = (
    "http://127.0.0.1:5003" if DEMO_MODE
    else os.getenv("FINANCE_API_URL", "http://127.0.0.1:5002")
)
API_TIMEOUT = 3
STUDENT_MAPPING_FILE = Path(__file__).with_name("student_mapping.json")
