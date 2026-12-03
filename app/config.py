import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "lab5-development-key")

    SQLALCHEMY_DATABASE_URI = "sqlite:///file_system17.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "storage",
        "uploads",
    )

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
