from datetime import datetime, timezone

from app.extensions import db

file_tags = db.Table(
    "file_tags",
    db.Column(
        "file_id",
        db.Integer,
        db.ForeignKey("files.id"),
        primary_key=True,
    ),
    db.Column(
        "tag_id",
        db.Integer,
        db.ForeignKey("tags.id"),
        primary_key=True,
    ),
)


class Folder(db.Model):
    __tablename__ = "folders"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(300))

    files = db.relationship(
        "FileRecord",
        back_populates="folder",
    )

    def __repr__(self):
        return f"<Folder {self.name}>"


class FileRecord(db.Model):
    __tablename__ = "files"

    id = db.Column(db.Integer, primary_key=True)
    original_name = db.Column(db.String(255), nullable=False)
    storage_name = db.Column(db.String(255), nullable=False, unique=True)
    file_type = db.Column(db.String(100))
    size = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    folder_id = db.Column(
        db.Integer,
        db.ForeignKey("folders.id"),
        nullable=True,
    )

    folder = db.relationship(
        "Folder",
        back_populates="files",
    )

    tags = db.relationship(
        "Tag",
        secondary=file_tags,
        back_populates="files",
    )

    def __repr__(self):
        return f"<FileRecord {self.original_name}>"


class Tag(db.Model):
    __tablename__ = "tags"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)

    files = db.relationship(
        "FileRecord",
        secondary=file_tags,
        back_populates="tags",
    )

    def __repr__(self):
        return f"<Tag {self.name}>"
