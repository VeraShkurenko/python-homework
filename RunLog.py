# Д.З. Створити програму, яка зберігає інформацію про свої попередні запуски:
# при кожному запуску здійснюється зчитування файлу-логера, оновлення даних у ньому,
# та запис оновлених даних. Після запуску видається інформація про журнал
# попередніх запусків з приблизним виглядом:
#   1 2026-11-09 10:00:03
#   2 2026-11-10 11:01:13
#   3 2026-11-11 09:21:31
# Рекомендований формат збереження даних - JSON

import json
import os
from datetime import datetime

LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs.json")
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def read_log(path):
    # якщо файлу ще немає або він пошкоджений - починаємо з порожнього журналу
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        print("Файл журналу пошкоджено, створюю новий")
        return []


def write_log(path, runs):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(runs, f, ensure_ascii=False, indent=2)


def main():
    runs = read_log(LOG_FILE)                       # 1. зчитування
    runs.append(datetime.now().strftime(DATE_FORMAT))  # 2. оновлення
    write_log(LOG_FILE, runs)                       # 3. запис

    print("Журнал запусків програми:")
    for number, moment in enumerate(runs, start=1):
        print(number, moment)


if __name__ == "__main__":
    main()
