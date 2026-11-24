from exchange import IntegrationError, save


def process(source_message, result_message, needle, replacement):
    """Заменяет все вхождения подстроки в исходном тексте."""

    if not isinstance(needle, str) or needle == "":
        raise ValueError("Строка для поиска не должна быть пустой.")

    if not isinstance(replacement, str):
        raise ValueError("Строка замены должна быть текстом.")

    if not isinstance(source_message, dict):
        raise IntegrationError("Некорректное исходное сообщение.")

    if source_message.get("version") != 1:
        raise IntegrationError("Неподдерживаемая версия исходных данных.")

    if source_message.get("type") != "source":
        raise IntegrationError("Ожидалось исходное сообщение.")

    text = source_message.get("text")

    if not isinstance(text, str):
        raise IntegrationError("Исходный текст должен быть строкой.")

    positions = []
    start = 0

    while True:
        position = text.find(needle, start)

        if position == -1:
            break

        positions.append(position)
        start = position + len(needle)

    result_text = text.replace(needle, replacement)

    result = {
        "version": 1,
        "type": "result",
        "text": result_text,
        "source_name": source_message.get("source_name", ""),
        "replacements": len(positions),
        "positions": positions
    }

    save(result_message, result)

    return result
