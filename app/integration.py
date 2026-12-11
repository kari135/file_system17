"""Интеграция экспертной системы с моделями Flask-проекта ЛР5."""
from pathlib import Path
from expert_system import run_expert_system

def facts_from_file_record(file_record):
    """Преобразует ORM-объект app.models.FileRecord в факты ЭС.

    Поля подтверждены исходным проектом: original_name и size.
    Поля age_days, is_important и is_duplicate в предоставленной модели
    не подтверждены, поэтому для них используются безопасные значения по умолчанию.
    """
    extension = Path(file_record.original_name).suffix.lower() or ".unknown"
    return {
        "extension": extension,
        "size_mb": round(int(file_record.size or 0) / (1024 * 1024), 4),
        "age_days": 0,
        "is_important": False,
        "is_duplicate": False,
    }

def analyze_file_record(file_record):
    facts = facts_from_file_record(file_record)
    return {
        "id": file_record.id,
        "original_name": file_record.original_name,
        "file_type": file_record.file_type,
        "size": file_record.size,
        "facts": facts,
        "expert_result": run_expert_system(facts),
    }

def analyze_database_files(file_records):
    return [analyze_file_record(item) for item in file_records]
