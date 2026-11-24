import json
from pathlib import Path


class IntegrationError(ValueError):
    """Ошибка при обмене данными между модулями."""


def load(path, expected):
    """Загружает JSON и проверяет его структуру."""
    file_path = Path(path)

    try:
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError as error:
        raise IntegrationError(
            f"Файл не найден: {file_path}"
        ) from error
    except json.JSONDecodeError as error:
        raise IntegrationError(
            f"Некорректный JSON в файле: {file_path}"
        ) from error
    except OSError as error:
        raise IntegrationError(
            f"Не удалось прочитать файл: {file_path}"
        ) from error

    if not isinstance(data, dict):
        raise IntegrationError("Корневой элемент JSON должен быть объектом.")

    if data.get("version") != 1:
        raise IntegrationError("Неподдерживаемая версия данных.")

    if data.get("type") != expected:
        raise IntegrationError(
            f"Ожидался тип данных '{expected}'."
        )

    if not isinstance(data.get("text"), str):
        raise IntegrationError("Поле 'text' должно содержать строку.")

    return data


def save(path, data):
    """Сохраняет данные в JSON в кодировке UTF-8."""
    file_path = Path(path)

    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)

        with file_path.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )
    except OSError as error:
        raise IntegrationError(
            f"Не удалось сохранить файл: {file_path}"
        ) from error
