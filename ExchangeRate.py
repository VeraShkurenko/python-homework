# Д.З. Запитати в користувача бажану дату, на яку потрібний курс.
# Перевірити, що це дата з минулого.
# Використати АРІ https://bank.gov.ua/ua/open-data/api-dev з курсом на задану дату.
# Розширити можливість пошуку, включити пошук за скороченою назвою (USD).

import json
import urllib.error
import urllib.request
from datetime import date, datetime

API_URL = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?date={}&json"


def ask_date():
    # питаємо дату, поки користувач не введе коректну дату з минулого
    while True:
        text = input("Введіть дату у форматі ДД.ММ.РРРР: ").strip()
        try:
            day = datetime.strptime(text, "%d.%m.%Y").date()
        except ValueError:
            print("Некоректна дата, спробуйте ще раз")
            continue
        if day >= date.today():
            print("Дата має бути з минулого (раніше за сьогодні)")
            continue
        return day


def load_rates(day):
    url = API_URL.format(day.strftime("%Y%m%d"))
    with urllib.request.urlopen(url, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def search(rates, query):
    query = query.strip().lower()
    # пошук за скороченою назвою (USD, eur) - точний збіг коду
    by_code = [r for r in rates if r["cc"].lower() == query]
    if by_code:
        return by_code
    # пошук за назвою - частина назви ("долар", "євро")
    return [r for r in rates if query in r["txt"].lower()]


def main():
    day = ask_date()
    try:
        rates = load_rates(day)
    except (urllib.error.URLError, TimeoutError) as e:
        print("Не вдалося отримати дані з НБУ:", e)
        return
    if not rates:
        print("НБУ не має курсів на цю дату")
        return

    print(f"Курси НБУ на {day.strftime('%d.%m.%Y')} завантажено ({len(rates)} валют)")
    while True:
        query = input("\nВведіть назву або код валюти (USD, долар), порожній рядок - вихід: ")
        if not query.strip():
            break
        found = search(rates, query)
        if not found:
            print("Нічого не знайдено")
        for r in found:
            print(f"{r['cc']}  {r['txt']}: {r['rate']} грн")


if __name__ == "__main__":
    main()
