from sqlalchemy import func

from app.extensions import db
from app.models import FileRecord


def get_file_statistics():
    """Возвращает общую статистику файлов."""

    total_files = db.session.query(
        func.count(FileRecord.id)
    ).scalar() or 0

    total_size = db.session.query(
        func.sum(FileRecord.size)
    ).scalar() or 0

    files_by_type = (
        db.session.query(
            FileRecord.file_type,
            func.count(FileRecord.id),
        )
        .group_by(FileRecord.file_type)
        .all()
    )

    largest_files = (
        FileRecord.query
        .order_by(FileRecord.size.desc())
        .limit(5)
        .all()
    )

    return {
        "total_files": total_files,
        "total_size": total_size,
        "files_by_type": [
            {
                "file_type": file_type or "Не указан",
                "count": count,
            }
            for file_type, count in files_by_type
        ],
        "largest_files": [
            {
                "name": file.original_name,
                "size": file.size,
            }
            for file in largest_files
        ],
    }
