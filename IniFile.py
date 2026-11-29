# Д.З. Реалізувати можливість включення до ini файлу довільних даних,
# наприклад, паролів, які не мають обмежень на перелік символів (окрім \n) -
# пробілу, ":", "#", ";" тощо. Впровадити можливість коментарів символом ";"
#
# Правила формату:
#   [section]            - секція
#   ; текст              - коментар (рядок, що починається з ";")
#   key = value          - значення: усе після ПЕРШОГО "=" до кінця рядка
#                          (пробіли по краях обрізаються). Символи ":", "#", ";",
#                          "=" усередині значення - це частина даних, не коментар.
#   key = "value" ; коментар
#                        - значення в лапках: береться все між першою та ОСТАННЬОЮ
#                          лапкою рядка дослівно (зберігаються пробіли по краях,
#                          можна навіть лапки всередині). Після закритої лапки
#                          можна писати коментар через ";".


class IniFormatError(Exception):
    pass


class IniFile:
    COMMENT = ";"
    QUOTE = '"'

    def __init__(self):
        self.sections = {}

    # ---------- читання ----------
    def parse(self, text):
        self.sections = {}
        section = None
        for num, line in enumerate(text.split("\n"), start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith(self.COMMENT):
                continue  # порожній рядок або коментар
            if stripped.startswith("[") and stripped.endswith("]"):
                section = stripped[1:-1].strip()
                self.sections.setdefault(section, {})
                continue
            if section is None:
                raise IniFormatError(f"Рядок {num}: ключ поза секцією")
            if "=" not in line:
                raise IniFormatError(f"Рядок {num}: очікується 'key = value'")
            key, value = line.split("=", 1)
            key = key.strip()
            if not key:
                raise IniFormatError(f"Рядок {num}: порожній ключ")
            self.sections[section][key] = self._parse_value(value.strip(), num)
        return self

    def _parse_value(self, value, num):
        if not value.startswith(self.QUOTE):
            return value  # усе після "=" - це дані, разом з ; # : пробілами
        end = value.rfind(self.QUOTE)
        if end == 0:
            raise IniFormatError(f"Рядок {num}: немає закриваючої лапки")
        tail = value[end + 1:].strip()
        if tail and not tail.startswith(self.COMMENT):
            raise IniFormatError(f"Рядок {num}: зайві символи після лапки")
        return value[1:end]

    def read(self, path):
        with open(path, encoding="utf-8") as f:
            return self.parse(f.read())

    # ---------- запис ----------
    def _format_value(self, value):
        value = str(value)
        if "\n" in value:
            raise IniFormatError("Значення не може містити \\n")
        # лапки потрібні, якщо без них значення прочиталось би інакше
        if value != value.strip() or value.startswith(self.QUOTE):
            return self.QUOTE + value + self.QUOTE
        return value

    def dumps(self):
        lines = []
        for section, items in self.sections.items():
            lines.append(f"[{section}]")
            for key, value in items.items():
                lines.append(f"{key} = {self._format_value(value)}")
            lines.append("")
        return "\n".join(lines)

    def write(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.dumps())

    # ---------- доступ ----------
    def get(self, section, key, default=None):
        return self.sections.get(section, {}).get(key, default)

    def set(self, section, key, value):
        self.sections.setdefault(section, {})[key] = value


if __name__ == "__main__":
    import os

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.ini")
    ini = IniFile().read(path)

    print("=== Прочитано з config.ini ===")
    for section, items in ini.sections.items():
        print(f"[{section}]")
        for key, value in items.items():
            print(f"  {key!r:12} -> {value!r}")

    # перевірка: записали й прочитали назад - дані не змінились
    ini.set("test", "tricky", '  "пароль" з ; # : = пробілами  ')
    again = IniFile().parse(ini.dumps())
    print("\n=== Запис -> читання ===")
    print("Дані збігаються:", again.sections == ini.sections)
