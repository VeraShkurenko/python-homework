# Д.З. Створити таблицю БД з додатковими даними користувача:
#   user_data
#     user_data_id
#     user_id
#     user_data_phone
#     user_data_work_email
#     user_data_telegram
#     ...
# Додати метод до DAO, додати скріншоти

import os
import re
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db")


class UserDao:
    PHONE_RE = re.compile(r"^\+?\d{10,15}$")
    EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    TELEGRAM_RE = re.compile(r"^@[A-Za-z0-9_]{5,32}$")

    def __init__(self, connection):
        self.connection = connection
        # у SQLite зовнішні ключі вмикаються окремо для кожного з'єднання
        self.connection.execute("PRAGMA foreign_keys = ON")

    # ---------- структура БД ----------
    def create_tables(self):
        self.connection.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
                user_name     TEXT    NOT NULL,
                user_email    TEXT    NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS user_data (
                user_data_id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id               INTEGER NOT NULL UNIQUE,
                user_data_phone       TEXT,
                user_data_work_email  TEXT,
                user_data_telegram    TEXT,
                user_data_birthdate   TEXT,
                user_data_city        TEXT,
                user_data_position    TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
            );
        """)
        self.connection.commit()

    # ---------- users ----------
    def add_user(self, name, email):
        cursor = self.connection.execute(
            "INSERT INTO users (user_name, user_email) VALUES (?, ?)", (name, email))
        self.connection.commit()
        return cursor.lastrowid

    # ---------- user_data: нові методи DAO ----------
    def _validate(self, phone, work_email, telegram):
        if phone is not None and not self.PHONE_RE.match(phone):
            raise ValueError(f"Некоректний телефон: {phone}")
        if work_email is not None and not self.EMAIL_RE.match(work_email):
            raise ValueError(f"Некоректний робочий email: {work_email}")
        if telegram is not None and not self.TELEGRAM_RE.match(telegram):
            raise ValueError(f"Некоректний telegram: {telegram}")

    def save_user_data(self, user_id, phone=None, work_email=None, telegram=None,
                       birthdate=None, city=None, position=None):
        """Додає додаткові дані користувача або оновлює їх, якщо вони вже є."""
        self._validate(phone, work_email, telegram)
        cursor = self.connection.execute("""
            INSERT INTO user_data (user_id, user_data_phone, user_data_work_email,
                                   user_data_telegram, user_data_birthdate,
                                   user_data_city, user_data_position)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                user_data_phone      = excluded.user_data_phone,
                user_data_work_email = excluded.user_data_work_email,
                user_data_telegram   = excluded.user_data_telegram,
                user_data_birthdate  = excluded.user_data_birthdate,
                user_data_city       = excluded.user_data_city,
                user_data_position   = excluded.user_data_position
        """, (user_id, phone, work_email, telegram, birthdate, city, position))
        self.connection.commit()
        return cursor.lastrowid

    def get_user_data(self, user_id):
        """Повертає користувача разом з додатковими даними (LEFT JOIN) або None."""
        cursor = self.connection.execute("""
            SELECT u.user_id, u.user_name, u.user_email,
                   d.user_data_id, d.user_data_phone, d.user_data_work_email,
                   d.user_data_telegram, d.user_data_birthdate,
                   d.user_data_city, d.user_data_position
            FROM users u
            LEFT JOIN user_data d ON d.user_id = u.user_id
            WHERE u.user_id = ?
        """, (user_id,))
        row = cursor.fetchone()
        if row is None:
            return None
        columns = [c[0] for c in cursor.description]
        return dict(zip(columns, row))

    def delete_user_data(self, user_id):
        cursor = self.connection.execute(
            "DELETE FROM user_data WHERE user_id = ?", (user_id,))
        self.connection.commit()
        return cursor.rowcount > 0


def print_user(info):
    if info is None:
        print("  користувача не знайдено")
        return
    for key, value in info.items():
        print(f"  {key:22} = {value}")


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)  # щоразу демонстрація з чистої БД

    with sqlite3.connect(DB_PATH) as connection:
        dao = UserDao(connection)
        dao.create_tables()

        alice = dao.add_user("Alice", "alice@mail.com")
        bob = dao.add_user("Bob", "bob@mail.com")

        print("=== Додаємо додаткові дані користувача Alice ===")
        dao.save_user_data(alice, phone="+380501234567",
                           work_email="alice@company.com", telegram="@alice_dev",
                           birthdate="1998-04-12", city="Kyiv", position="Developer")
        print_user(dao.get_user_data(alice))

        print("\n=== Bob без додаткових даних (LEFT JOIN) ===")
        print_user(dao.get_user_data(bob))

        print("\n=== Оновлюємо дані Alice (той самий метод save_user_data) ===")
        dao.save_user_data(alice, phone="+380671112233",
                           work_email="alice@newcompany.com", telegram="@alice_dev",
                           city="Lviv", position="Team Lead")
        print_user(dao.get_user_data(alice))

        print("\n=== Перевірка некоректних даних ===")
        for bad in ({"phone": "12-34"}, {"work_email": "no-at-sign"},
                    {"telegram": "alice"}):
            try:
                dao.save_user_data(bob, **bad)
            except ValueError as e:
                print(" ", e)

        print("\n=== Дані для неіснуючого користувача (FOREIGN KEY) ===")
        try:
            dao.save_user_data(999, phone="+380501234567")
        except sqlite3.IntegrityError as e:
            print("  IntegrityError:", e)

        print("\n=== Додаємо і видаляємо дані Bob ===")
        dao.save_user_data(bob, phone="+380931234567", telegram="@bob_qa")
        print("  видалено:", dao.delete_user_data(bob))
        print_user(dao.get_user_data(bob))

    print(f"\nБД збережено у файлі: {os.path.basename(DB_PATH)}")


if __name__ == "__main__":
    main()
