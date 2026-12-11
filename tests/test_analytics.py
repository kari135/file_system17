from app import create_app
from app.extensions import db
from app.models import FileRecord
from app.analytics import get_file_statistics


def test_file_statistics(tmp_path):
    app = create_app()

    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite:///" + str(tmp_path / "analytics.db"),
        UPLOAD_FOLDER=str(tmp_path / "uploads"),
    )

    import os
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    with app.app_context():
        db.create_all()

        file1 = FileRecord(
            original_name="report.pdf",
            storage_name="report.pdf",
            file_type="application/pdf",
            size=2048,
        )

        file2 = FileRecord(
            original_name="photo.jpg",
            storage_name="photo.jpg",
            file_type="image/jpeg",
            size=4096,
        )

        db.session.add_all([file1, file2])
        db.session.commit()

        stats = get_file_statistics()

        assert stats["total_files"] == 2
        assert stats["total_size"] == 6144
        assert len(stats["files_by_type"]) == 2
        assert len(stats["largest_files"]) == 2

        db.session.remove()
        db.drop_all()
