import sys
from copy import deepcopy
from pathlib import Path
from config.supported_format import JOBS_DETAILS
from main import app

import pytest
from fastapi.testclient import TestClient

# main.py sits in the project root and imports its packages (api, services, ...) from src/
PROJECT_ROOT = Path(__file__).resolve().parent.parent
for path in (PROJECT_ROOT, PROJECT_ROOT / "src"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))


def make_job(job_id, file_name, source, target, status, created_at):
    return {
        "job_id": job_id,
        "file_name": file_name,
        "source_format": source,
        "target_format": target,
        "status": status,
        "created_at": created_at,
        "updated_at": created_at,
        "error_message": None,
    }


# Deliberately not in created_at order, so the sorting tests mean something
SEED_JOBS = [
    make_job("J002", "photo.png", "png", "jpg", "processing", "2026-01-02T00:00:00+00:00"),
    make_job("J001", "Report.docx", "docx", "pdf", "pending", "2026-01-01T00:00:00+00:00"),
    make_job("J003", "report_final.docx", "docx", "txt", "completed", "2026-01-03T00:00:00+00:00"),
]


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def jobs():
    """Give each test a fresh job store, and restore the original afterwards.

    The list is changed in place because the service holds a reference to it.
    """
    original = deepcopy(JOBS_DETAILS)
    JOBS_DETAILS[:] = deepcopy(SEED_JOBS)
    yield JOBS_DETAILS
    JOBS_DETAILS[:] = original
