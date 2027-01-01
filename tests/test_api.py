
import pytest
from pathlib import Path

from scripts import app as app_module


@pytest.fixture
def client(tmp_path, monkeypatch):

    incoming = tmp_path / "incoming"
    processed = tmp_path / "processed"
    rejected = tmp_path / "rejected"
    manual_review = tmp_path / "manual_review"

    for folder in [
        incoming,
        processed,
        rejected,
        manual_review
    ]:
        folder.mkdir()

    monkeypatch.setattr(
        app_module,
        "INVOICE_DIR",
        incoming
    )

    monkeypatch.setattr(
        app_module,
        "DESTINATIONS",
        {
            "APPROVED": processed,
            "DUPLICATE": rejected,
            "MANUAL_REVIEW": manual_review
        }
    )

    app_module.app.config["TESTING"] = True

    return app_module.app.test_client(), {
        "incoming": incoming,
        "processed": processed,
        "rejected": rejected,
        "manual_review": manual_review
    }


def test_health_endpoint(client):

    api, folders = client

    response = api.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_invalid_filename_rejected(client):

    api, folders = client

    response = api.post(
        "/process",
        json={"file_name": "../secret.pdf"}
    )

    assert response.status_code == 400
    assert response.json["status"] == "error"


def test_missing_invoice_returns_404(client):

    api, folders = client

    response = api.post(
        "/process",
        json={"file_name": "missing.pdf"}
    )

    assert response.status_code == 404
    assert response.json["message"] == "Invoice PDF not found"


def test_already_processed_invoice(client):

    api, folders = client

    file_name = "previous.pdf"

    (folders["manual_review"] / file_name).write_bytes(
        b"synthetic test PDF"
    )

    response = api.post(
        "/process",
        json={"file_name": file_name}
    )

    assert response.status_code == 200
    assert response.json["already_processed"] is True
    assert response.json["validation_status"] == "MANUAL_REVIEW"


def test_successful_file_movement(client):

    api, folders = client

    file_name = "approved.pdf"

    source = folders["incoming"] / file_name
    source.write_bytes(b"synthetic test PDF")

    response = api.post(
        "/finalize",
        json={
            "file_name": file_name,
            "validation_status": "APPROVED"
        }
    )

    destination = folders["processed"] / file_name

    assert response.status_code == 200
    assert response.json["status"] == "success"
    assert destination.exists()
    assert not source.exists()


def test_repeated_file_movement(client):

    api, folders = client

    file_name = "already_moved.pdf"

    destination = folders["rejected"] / file_name
    destination.write_bytes(b"synthetic test PDF")

    response = api.post(
        "/finalize",
        json={
            "file_name": file_name,
            "validation_status": "DUPLICATE"
        }
    )

    assert response.status_code == 200
    assert response.json["already_moved"] is True
    assert destination.exists()


def test_invalid_validation_status(client):

    api, folders = client

    response = api.post(
        "/finalize",
        json={
            "file_name": "test.pdf",
            "validation_status": "UNKNOWN"
        }
    )

    assert response.status_code == 400
    assert response.json["status"] == "error"


def test_missing_request_body(client):

    api, folders = client

    response = api.post(
        "/process",
        data="",
        content_type="application/json"
    )

    assert response.status_code == 400
    assert response.json["status"] == "error"


def test_unsupported_file_extension(client):

    api, folders = client

    response = api.post(
        "/finalize",
        json={
            "file_name": "invoice.txt",
            "validation_status": "APPROVED"
        }
    )

    assert response.status_code == 400
    assert response.json["status"] == "error"


def test_path_traversal_rejected(client):

    api, folders = client

    response = api.post(
        "/finalize",
        json={
            "file_name": "../outside.pdf",
            "validation_status": "APPROVED"
        }
    )

    assert response.status_code == 400
    assert response.json["status"] == "error"
