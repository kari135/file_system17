from pathlib import Path

DATABASES = {
    "Реляционные СУБД": {
        "model": "Таблицы, строки, столбцы, PK и FK",
        "scaling": "SQLite проста в настройке; PostgreSQL и MySQL подходят для крупных систем",
        "flexibility": "Структура таблиц изменяется через миграции",
        "transactions": "Поддержка ACID-транзакций",
        "usage": "Файловые каталоги, учётные системы, интернет-магазины",
    },
    "Документные СУБД": {
        "model": "Документы JSON/BSON",
        "scaling": "Подходят для распределённых приложений",
        "flexibility": "Гибкая структура документов",
        "transactions": "Поддержка транзакций зависит от СУБД",
        "usage": "CMS, IoT, каталоги с меняющейся структурой",
    },
    "Ключ-значение": {
        "model": "Наборы пар ключ — значение",
        "scaling": "Быстрое чтение и запись",
        "flexibility": "Структура определяется приложением",
        "transactions": "Возможности транзакций ограничены",
        "usage": "Кэширование, очереди, пользовательские сессии",
    },
}

CRITERIA = {
    "Модель данных": "model",
    "Простота и масштабируемость": "scaling",
    "Гибкость и миграции": "flexibility",
    "Транзакции и надёжность": "transactions",
    "Типичные сценарии": "usage",
}

def generate_table():
    headers = [
        "Критерий",
        "Реляционные СУБД (SQLite, PostgreSQL, MySQL)",
        "Документные СУБД (MongoDB, CouchDB)",
        "Хранилища ключ-значение (Redis, Memcached)",
    ]

    rows = []
    for criterion, field in CRITERIA.items():
        rows.append([
            criterion,
            DATABASES["Реляционные СУБД"][field],
            DATABASES["Документные СУБД"][field],
            DATABASES["Ключ-значение"][field],
        ])

    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]

    for row in rows:
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)

def main():
    table = generate_table()

    output_path = Path("docs/dbms_comparison.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(table, encoding="utf-8")

    print("Сравнение СУБД успешно сформировано!")
    print(table)
    print(f"\nФайл сохранён: {output_path}")

if __name__ == "__main__":
    main()