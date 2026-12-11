import io

import pytest

from app import create_app
from app.extensions import db
from app.models import FileRecord


@pytest.fixture
def client(tmp_path):
    app = create_app()

    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI=(
            "sqlite:///" + str(tmp_path / "test.db")
        ),
        UPLOAD_FOLDER=str(tmp_path / "uploads"),
    )

    import os
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    with app.app_context():
        db.create_all()

        yield app.test_client()

        db.session.remove()
        db.drop_all()


def test_get_files(client):
    response = client.get("/api/files")

    assert response.status_code == 200
    assert "files" in response.json
    assert "count" in response.json


def test_post_file(client):
    response = client.post(
        "/api/files",
        data={
            "file": (
                io.BytesIO(b"Test content"),
                "test.txt",
            )
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 201
    assert response.json["file"]["original_name"] == "test.txt"


def test_put_file(client):
    with client.application.app_context():
        file_record = FileRecord(
            original_name="old.txt",
            storage_name="old.txt",
            file_type="text/plain",
            size=10,
        )
        db.session.add(file_record)
        db.session.commit()
        file_id = file_record.id

    response = client.put(
        f"/api/files/{file_id}",
        json={"original_name": "new.txt"},
    )

    assert response.status_code == 200
    assert response.json["file"]["original_name"] == "new.txt"


def test_delete_file(client):
    with client.application.app_context():
        file_record = FileRecord(
            original_name="delete.txt",
            storage_name="delete.txt",
            file_type="text/plain",
            size=10,
        )
        db.session.add(file_record)
        db.session.commit()
        file_id = file_record.id

    response = client.delete(f"/api/files/{file_id}")

    assert response.status_code == 200
    assert response.json["id"] == file_id

    check_response = client.get("/api/files")
    assert all(
        item["id"] != file_id
        for item in check_response.json["files"]
    )
