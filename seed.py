from run import app
from app.extensions import db
from app.models import Folder, FileRecord, Tag

def get_or_create_folder(name, description):
    folder = Folder.query.filter_by(name=name).first()

    if folder is None:
        folder = Folder(name=name, description=description)
        db.session.add(folder)

    return folder

def get_or_create_tag(name):
    tag = Tag.query.filter_by(name=name).first()

    if tag is None:
        tag = Tag(name=name)
        db.session.add(tag)

    return tag

with app.app_context():
    folder = get_or_create_folder(
        "Документы",
        "Тестовая папка для документов",
    )

    tag_document = get_or_create_tag("документ")
    tag_important = get_or_create_tag("важное")
    tag_image = get_or_create_tag("изображение")

    db.session.flush()

    if not FileRecord.query.filter_by(
        storage_name="demo_report.pdf"
    ).first():
        file_record = FileRecord(
            original_name="Отчет.pdf",
            storage_name="demo_report.pdf",
            file_type="application/pdf",
            size=2048,
            folder=folder,
            tags=[tag_document, tag_important],
        )
        db.session.add(file_record)

    if not FileRecord.query.filter_by(
        storage_name="demo_photo.jpg"
    ).first():
        file_record = FileRecord(
            original_name="Фото.jpg",
            storage_name="demo_photo.jpg",
            file_type="image/jpeg",
            size=4096,
            folder=folder,
            tags=[tag_image],
        )
        db.session.add(file_record)

    db.session.commit()

    print("Тестовые данные добавлены успешно")