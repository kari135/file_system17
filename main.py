import argparse
from pathlib import Path

from exchange import load
from reader import read_source
from processor import process
from writer import write_result


def run(source, output, needle, replacement, workdir):
    """Запускает полный цикл обработки файла."""

    source_path = Path(source).resolve()
    output_path = Path(output).resolve()
    work_path = Path(workdir).resolve()

    if source_path == output_path:
        raise ValueError(
            "Исходный и выходной файлы должны различаться."
        )

    if needle == "":
        raise ValueError("Строка для поиска не должна быть пустой.")

    source_message = read_source(
        source_path,
        work_path / "source.json"
    )

    process(
        source_message,
        work_path / "result.json",
        needle,
        replacement
    )

    result_message = load(
        work_path / "result.json",
        "result"
    )

    write_result(
        work_path / "result.json",
        output_path
    )

    return result_message


def main():
    parser = argparse.ArgumentParser(
        description="Программа поиска и замены текста в файлах."
    )

    parser.add_argument("source", help="Путь к исходному файлу")
    parser.add_argument("output", help="Путь к выходному файлу")
    parser.add_argument("needle", help="Строка для поиска")
    parser.add_argument("replacement", help="Строка замены")

    parser.add_argument(
        "--workdir",
        default="exchange",
        help="Папка для промежуточных JSON-файлов"
    )

    args = parser.parse_args()

    try:
        result = run(
            args.source,
            args.output,
            args.needle,
            args.replacement,
            args.workdir
        )

        print("Обработка завершена успешно.")
        print(f"Количество замен: {result['replacements']}")
        print(f"Позиции замен: {result['positions']}")
        print(f"Результат сохранён в: {args.output}")

    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
