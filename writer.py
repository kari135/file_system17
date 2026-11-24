from pathlib import Path

from exchange import load


def write_result(result_message, output):
    """Записывает обработанный текст в выходной файл."""

    data = load(result_message, "result")
    output_path = Path(output)

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(data["text"], encoding="utf-8")
    except OSError as error:
        raise ValueError(
            f"Не удалось записать результат в файл: {output_path}"
        ) from error

    return output_path
