"""Экспертная система для рекомендаций по работе с файлами."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from datetime import datetime, timezone

DEFAULT_RULES_PATH = Path(__file__).with_name("rules.json")
ALLOWED_OPERATORS = {"eq", "in", "gt", "gte", "lt", "lte"}

def load_rules(path: str | Path = DEFAULT_RULES_PATH) -> list[dict[str, Any]]:
    """Загружает и проверяет базу продукционных правил из JSON."""
    with open(path, "r", encoding="utf-8") as file:
        rules = json.load(file)
    if not isinstance(rules, list):
        raise ValueError("Корень rules.json должен содержать список правил.")
    required = {"id", "name", "priority", "conditions", "recommendation", "explanation"}
    for rule in rules:
        if not required.issubset(rule):
            raise ValueError(f"В правиле отсутствуют поля: {required - set(rule)}")
        if not isinstance(rule["conditions"], list) or not rule["conditions"]:
            raise ValueError(f"У правила {rule['id']} должен быть непустой список условий.")
        for condition in rule["conditions"]:
            if condition.get("op") not in ALLOWED_OPERATORS:
                raise ValueError(f"Недопустимый оператор в правиле {rule['id']}.")
    return sorted(rules, key=lambda item: item["priority"], reverse=True)

def condition_matches(condition: dict[str, Any], facts: dict[str, Any]) -> bool:
    """Проверяет одно условие правила по фактам рабочей памяти."""
    field = condition["field"]
    if field not in facts:
        return False
    actual, expected, op = facts[field], condition["value"], condition["op"]
    if op == "eq": return actual == expected
    if op == "in": return actual in expected
    if op == "gt": return actual > expected
    if op == "gte": return actual >= expected
    if op == "lt": return actual < expected
    if op == "lte": return actual <= expected
    return False

def run_expert_system(facts: dict[str, Any], rules_path: str | Path = DEFAULT_RULES_PATH):
    """
    Прямой вывод: правила сортируются по приоритету, затем проверяются
    относительно рабочей памяти. Выбирается первое совпавшее правило.
    Возвращаются рекомендация и объяснение сработавшего правила.
    """
    rules = load_rules(rules_path)
    for rule in rules:
        if all(condition_matches(condition, facts) for condition in rule["conditions"]):
            return {
                "recommendation": rule["recommendation"],
                "applied_rules": [{
                    "id": rule["id"], "name": rule["name"],
                    "explanation": rule["explanation"]
                }]
            }
    return {
        "recommendation": (
            "Специальное правило не найдено. Проверьте назначение файла вручную; "
            "не удаляйте его без резервной копии."
        ),
        "applied_rules": []
    }

def add_rule_interactive(rules_path: str | Path = DEFAULT_RULES_PATH) -> None:
    """Добавляет новое простое правило через консоль без изменения кода."""
    rules = load_rules(rules_path)
    print("\nДобавление правила. Условия: поле, оператор (eq/in/gt/gte/lt/lte), значение.")
    rule_id = input("Идентификатор (например R9): ").strip()
    name = input("Название правила: ").strip()
    field = input("Поле (extension, size_mb, age_days, is_important, is_duplicate): ").strip()
    op = input("Оператор (eq/in/gt/gte/lt/lte): ").strip()
    raw = input("Значение (для in перечислите через запятую): ").strip()
    if op == "in":
        value = [item.strip() for item in raw.split(",") if item.strip()]
    elif raw.lower() in ("true", "false"):
        value = raw.lower() == "true"
    else:
        try: value = float(raw) if "." in raw else int(raw)
        except ValueError: value = raw
    recommendation = input("Рекомендация: ").strip()
    explanation = input("Объяснение: ").strip()
    if not all([rule_id, name, field, recommendation, explanation]) or op not in ALLOWED_OPERATORS:
        print("Ошибка: заполните поля и выберите допустимый оператор.")
        return
    if any(item["id"] == rule_id for item in rules):
        print("Ошибка: правило с таким идентификатором уже существует.")
        return
    rules.append({
        "id": rule_id, "name": name, "priority": max([r["priority"] for r in rules], default=0) + 1,
        "conditions": [{"field": field, "op": op, "value": value}],
        "recommendation": recommendation, "explanation": explanation
    })
    with open(rules_path, "w", encoding="utf-8") as file:
        json.dump(rules, file, ensure_ascii=False, indent=4)
    print(f"Правило {rule_id} добавлено в {rules_path}.")

def collect_facts() -> dict[str, Any]:
    """Запрашивает факты у пользователя и формирует рабочую память."""
    extension = input("Расширение файла (например .pdf): ").strip().lower()
    if extension and not extension.startswith("."):
        extension = "." + extension
    size_mb = float(input("Размер файла в МБ: "))
    age_days = int(input("Возраст файла в днях: "))
    is_important = input("Файл важный? (д/н): ").strip().lower() in ("д", "да", "y", "yes")
    is_duplicate = input("Файл является подтверждённым дубликатом? (д/н): ").strip().lower() in ("д", "да", "y", "yes")
    if size_mb < 0 or age_days < 0:
        raise ValueError("Размер и возраст не могут быть отрицательными.")
    return {"extension": extension, "size_mb": size_mb, "age_days": age_days,
            "is_important": is_important, "is_duplicate": is_duplicate}

def main():
    while True:
        print("\n=== ЭКСПЕРТНАЯ СИСТЕМА «ФАЙЛОВЫЙ МЕНЕДЖЕР» ===")
        print("1 — Получить рекомендацию")
        print("2 — Добавить правило в базу знаний")
        print("0 — Выход")
        choice = input("Выберите пункт: ").strip()
        if choice == "1":
            try:
                facts = collect_facts()
                result = run_expert_system(facts)
                print("\n--- РЕЗУЛЬТАТ ---")
                print(result["recommendation"])
                print("\n--- ОБЪЯСНЕНИЕ ВЫВОДА ---")
                if result["applied_rules"]:
                    for item in result["applied_rules"]:
                        print(f'{item["id"]}: {item["name"]} — {item["explanation"]}')
                else:
                    print("Ни одно правило не сработало.")
            except (ValueError, OSError, json.JSONDecodeError) as error:
                print(f"Ошибка ввода или базы правил: {error}")
        elif choice == "2":
            try: add_rule_interactive()
            except (ValueError, OSError, json.JSONDecodeError) as error: print(f"Ошибка: {error}")
        elif choice == "0":
            print("Работа завершена.")
            break
        else:
            print("Неизвестный пункт меню. Повторите ввод.")


def recommend_file_record(file_record):
    """
    Преобразует запись FileRecord в факты
    и передаёт их экспертной системе.
    """

    # Получаем расширение файла
    extension = Path(file_record.original_name).suffix.lower()

    # Переводим размер из байтов в мегабайты
    size_mb = max(file_record.size or 0, 0) / (1024 * 1024)

    # Вычисляем возраст записи в днях
    created_at = file_record.created_at

    if created_at is None:
        age_days = 0
    else:
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)

        age_days = max(
            (datetime.now(timezone.utc) - created_at).days,
            0
        )

    # В модели пока нет признаков важности и дубликата.
    # Не считаем файл дубликатом без подтверждения.
    # Неизвестную важность трактуем консервативно.
    facts = {
        "extension": extension,
        "size_mb": size_mb,
        "age_days": age_days,
        "is_important": True,
        "is_duplicate": False,
    }

    # Выполняем продукционный вывод
    return run_expert_system(facts)
def show_documentation():
    from pathlib import Path

    path = Path("docs/expert_system.md")

    if not path.exists():
        print("Документ expert_system.md не найден!")
        return

    print("\n" + "=" * 70)
    print("ДОКУМЕНТАЦИЯ ЭКСПЕРТНОЙ СИСТЕМЫ")
    print("=" * 70)

    print(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    from pathlib import Path

    path = Path(__file__).parent / "docs" / "expert_system.md"

    print("\n" + "=" * 80)
    print("ЭКСПЕРТНАЯ СИСТЕМА «ФАЙЛОВЫЙ МЕНЕДЖЕР»")
    print("ВАРИАНТ 17 — УРОВЕНЬ 3")
    print("=" * 80)

    if path.exists():
        print(path.read_text(encoding="utf-8"))
    else:
        print("Файл docs/expert_system.md не найден!")
    
