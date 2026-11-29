# Д.З. Реалізувати взаємодію з користувачем: користувач вводить дату,
# вона передається до запиту БД (на визначення кількості днів від початку року).
# Виводиться повідомлення про кількість днів.
# Виконати попередню перевірку введених даних.
# * визначати дату початку року програмно

import sqlite3
from datetime import date, datetime

DAYS_QUERY = "SELECT CAST(julianday(?) - julianday(?) AS INTEGER)"


def ask_date():
    # попередня перевірка: формат ДД.ММ.РРРР і реальна дата (не 31.02)
    while True:
        text = input("Введіть дату у форматі ДД.ММ.РРРР (порожній рядок - вихід): ").strip()
        if not text:
            return None
        try:
            return datetime.strptime(text, "%d.%m.%Y").date()
        except ValueError:
            print("Некоректна дата, спробуйте ще раз")


def days_from_year_start(connection, day):
    # початок року визначаємо програмно - з року введеної дати
    year_start = date(day.year, 1, 1)
    cursor = connection.execute(DAYS_QUERY, (day.isoformat(), year_start.isoformat()))
    return cursor.fetchone()[0]


def main():
    with sqlite3.connect(":memory:") as connection:
        while True:
            day = ask_date()
            if day is None:
                break
            days = days_from_year_start(connection, day)
            print(f"Від 01.01.{day.year} до {day.strftime('%d.%m.%Y')} минуло днів: {days}")
    print("До побачення!")


if __name__ == "__main__":
    main()
