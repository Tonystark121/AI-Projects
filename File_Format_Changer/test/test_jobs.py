"""Tests for /api/v1/jobs. The seeded jobs (J001, J002, J003) are in conftest.py.

Tests marked with known_bug assert the intended behaviour of code that is
currently broken. They are strict: once the bug is fixed the test is reported as
a failure (XPASS) until its known_bug marker is removed.
"""

import pytest

JOBS_URL = "/api/v1/jobs"


def known_bug(reason, raises):
    return pytest.mark.xfail(reason=reason, raises=raises, strict=True)


def job_ids(response):
    return [job["job_id"] for job in response.json()["items"]]


# ---------- GET /jobs/ ----------

def test_list_jobs_defaults(client):
    response = client.get(f"{JOBS_URL}/")

    assert response.status_code == 200
    assert job_ids(response) == ["J003", "J002", "J001"]  # newest first
    body = response.json()
    assert (body["total"], body["limit"], body["offset"]) == (3, 10, 0)


def test_list_jobs_sorted_oldest_first(client):
    response = client.get(f"{JOBS_URL}/", params={"sort": "created_at_asc"})

    assert job_ids(response) == ["J001", "J002", "J003"]


@pytest.mark.parametrize(
    "params, expected",
    [
        ({"status": "pending"}, ["J001"]),
        ({"status": "PENDING"}, ["J001"]),
        ({"source_format": "docx"}, ["J003", "J001"]),
        ({"source_format": "DOCX"}, ["J003", "J001"]),
        ({"search": "report"}, ["J003", "J001"]),
        ({"source_format": "docx", "status": "completed"}, ["J003"]),
        ({"search": "missing"}, []),
    ],
)
def test_list_jobs_filters(client, params, expected):
    response = client.get(f"{JOBS_URL}/", params=params)

    assert response.status_code == 200
    assert job_ids(response) == expected
    assert response.json()["total"] == len(expected)


@pytest.mark.parametrize(
    "limit, offset, expected",
    [(2, 0, ["J003", "J002"]), (2, 2, ["J001"]), (2, 10, [])],
)
def test_list_jobs_pagination(client, limit, offset, expected):
    response = client.get(f"{JOBS_URL}/", params={"limit": limit, "offset": offset})

    assert job_ids(response) == expected
    assert response.json()["total"] == 3  # counted before pagination


@pytest.mark.parametrize("params", [{"limit": 0}, {"limit": 101}, {"offset": -1}])
def test_list_jobs_rejects_out_of_range_pagination(client, params):
    assert client.get(f"{JOBS_URL}/", params=params).status_code == 422


def test_list_jobs_rejects_unknown_sort(client):
    response = client.get(f"{JOBS_URL}/", params={"sort": "file_name"})

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported sorting option"


# ---------- POST /jobs/ ----------

@known_bug("create_job_handler passes target_format as source_format", AssertionError)
@pytest.mark.parametrize("source, target", [("docx", "pdf"), (" .DOCX ", ".Pdf")])
def test_create_job(client, jobs, source, target):
    response = client.post(
        f"{JOBS_URL}/",
        json={"file_name": "cv.docx", "source_format": source, "target_format": target},
    )

    assert response.status_code == 201
    job = response.json()["job"]
    assert job["job_id"]
    assert job["file_name"] == "cv.docx"
    assert job["source_format"] == "docx"
    assert job["target_format"] == "pdf"
    assert job["status"] == "pending"
    assert job["error_message"] is None
    assert jobs[-1]["job_id"] == job["job_id"]


@pytest.mark.parametrize(
    "source, target, detail",
    [
        ("pdf", "pdf", "Source and target formats cannot be identical."),
        ("pdf", "jpg", "Conversion not allowed"),
        pytest.param(
            "csv", "xlsx", "Conversion not allowed",
            marks=known_bug("formats missing from CONVERSION_MAP crash the lookup", TypeError),
        ),
    ],
)
def test_create_job_rejects_conversion(client, jobs, source, target, detail):
    response = client.post(
        f"{JOBS_URL}/",
        json={"file_name": "file", "source_format": source, "target_format": target},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == detail
    assert len(jobs) == 3


@pytest.mark.parametrize(
    "payload",
    [
        {"file_name": "a.exe", "source_format": "exe", "target_format": "pdf"},
        {"file_name": "a.pdf", "source_format": "pdf", "target_format": "exe"},
        {"source_format": "pdf", "target_format": "txt"},
        {"file_name": "a.pdf", "target_format": "txt"},
        {"file_name": "a.pdf", "source_format": "pdf"},
    ],
)
def test_create_job_rejects_invalid_body(client, jobs, payload):
    assert client.post(f"{JOBS_URL}/", json=payload).status_code == 422
    assert len(jobs) == 3


# ---------- GET /jobs/{job_id} ----------

def test_get_job(client, jobs):
    response = client.get(f"{JOBS_URL}/J002")

    assert response.status_code == 200
    assert response.json() == jobs[0]


# ---------- PATCH /jobs/{job_id}/status ----------

@pytest.mark.parametrize("new_status", ["processing", "cancelled"])
def test_update_status_of_pending_job(client, new_status):
    response = client.patch(f"{JOBS_URL}/J001/status", json={"status": new_status})

    assert response.status_code == 200
    job = response.json()["job"]
    assert job["status"] == new_status
    assert job["updated_at"] > job["created_at"]
    assert client.get(f"{JOBS_URL}/J001").json()["status"] == new_status


@known_bug("the PENDING-only check blocks PROCESSING transitions", AssertionError)
@pytest.mark.parametrize("new_status", ["completed", "failed"])
def test_update_status_of_processing_job(client, new_status):
    response = client.patch(f"{JOBS_URL}/J002/status", json={"status": new_status})

    assert response.status_code == 200
    assert response.json()["job"]["status"] == new_status


@known_bug("error_message is accepted but never saved", AssertionError)
def test_update_status_saves_error_message(client):
    response = client.patch(
        f"{JOBS_URL}/J001/status",
        json={"status": "cancelled", "error_message": "cancelled by user"},
    )

    assert response.status_code == 200
    assert response.json()["job"]["error_message"] == "cancelled by user"


@pytest.mark.parametrize(
    "job_id, new_status",
    [
        ("J001", "completed"),  # pending jobs must be processed first
        ("J001", "pending"),
        ("J003", "processing"),  # completed is final
    ],
)
def test_update_status_rejects_transition(client, job_id, new_status):
    before = client.get(f"{JOBS_URL}/{job_id}").json()

    response = client.patch(f"{JOBS_URL}/{job_id}/status", json={"status": new_status})

    assert response.status_code == 409
    assert client.get(f"{JOBS_URL}/{job_id}").json() == before


@pytest.mark.parametrize("payload", [{"status": "unknown"}, {}])
def test_update_status_rejects_invalid_body(client, payload):
    assert client.patch(f"{JOBS_URL}/J001/status", json=payload).status_code == 422


# ---------- PATCH /jobs/{job_id} ----------

# Two bugs in a row: the route passes the FileUpdateFormat class instead of
# input_file (AttributeError), then the handler loops over a dict without
# .items() (ValueError).
update_bug = known_bug(
    "route passes the FileUpdateFormat class; handler loop lacks .items()",
    (AttributeError, ValueError),
)


@update_bug
@pytest.mark.parametrize(
    "changes",
    [{"file_name": "renamed.docx"}, {"target_format": "txt"}],
)
def test_update_job_changes_only_given_fields(client, changes):
    before = client.get(f"{JOBS_URL}/J001").json()

    response = client.patch(f"{JOBS_URL}/J001", json=changes)

    assert response.status_code == 200
    job = response.json()["job"]
    assert job["updated_at"] > before["updated_at"]
    assert job == {**before, **changes, "updated_at": job["updated_at"]}


@update_bug
@pytest.mark.parametrize("changes", [{"target_format": "docx"}, {"source_format": "pdf"}])
def test_update_job_rejects_identical_formats(client, changes):
    assert client.patch(f"{JOBS_URL}/J001", json=changes).status_code == 400


def test_update_job_rejects_unsupported_format(client):
    response = client.patch(f"{JOBS_URL}/J001", json={"target_format": "exe"})

    assert response.status_code == 422


# ---------- DELETE /jobs/{job_id} ----------

def test_delete_job(client):
    response = client.delete(f"{JOBS_URL}/J001")

    assert response.status_code == 200
    assert [job["job_id"] for job in response.json()["jobs"]] == ["J002", "J003"]
    assert client.get(f"{JOBS_URL}/J001").status_code == 404


# ---------- Unknown job ID ----------

@pytest.mark.parametrize(
    "method, path, body",
    [
        ("GET", "/nope", None),
        ("PATCH", "/nope", {"file_name": "x.pdf"}),
        ("PATCH", "/nope/status", {"status": "processing"}),
        ("DELETE", "/nope", None),
    ],
)
def test_unknown_job_returns_404(client, method, path, body):
    response = client.request(method, f"{JOBS_URL}{path}", json=body)

    assert response.status_code == 404
    assert response.json()["detail"] == "Invalid job ID"


# ---------- GET /jobs/{source_format} ----------

@known_bug(
    "unreachable: GET /{job_id} matches first. The route needs its own path, "
    "so update this URL when fixing it",
    AssertionError,
)
def test_get_formats_for_source(client):
    response = client.get(f"{JOBS_URL}/docx")

    assert response.status_code == 200
    assert sorted(response.json()) == ["pdf", "txt"]
