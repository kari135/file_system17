from pathlib import Path

from exchange import save


def read_source(source, exchange_file):
    """Читает исходный текст и передаёт его через JSON."""
    source_path = Path(source)

    try:
        text = source_path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise ValueError(
            f"Исходный файл не найден: {source_path}"
        ) from error
    except UnicodeDecodeError as error:
        raise ValueError(
            f"Не удалось прочитать файл в кодировке UTF-8: {source_path}"
        ) from error
    except OSError as error:
        raise ValueError(
            f"Ошибка чтения файла: {source_path}"
        ) from error

    message = {
        "version": 1,
        "type": "source",
        "text": text,
        "source_name": source_path.name
    }

    save(exchange_file, message)

    return message
