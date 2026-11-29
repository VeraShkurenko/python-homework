# Д.З. Оголосити клас для роботи з раціональними дробами
# Fraction зі складом: чисельник та знаменник.
# Реалізувати ініціалізатор ("конструктор") із перевіркою
# знаменника на ненульове значення.
# Додати скріншоти результатів випробування.
#
# Д.З. Реалізувати оператор "+" для класу Fraction - див. __add__ / __radd__,
# випробування - у файлі FractionAdd.py

from math import gcd


class Fraction:
    def __init__(self, numerator, denominator=1):
        if not isinstance(numerator, int) or not isinstance(denominator, int):
            raise TypeError("Чисельник і знаменник мають бути цілими числами")
        if denominator == 0:
            raise ValueError("Знаменник не може дорівнювати нулю")
        # знак дробу зберігаємо в чисельнику: 1/-2 -> -1/2
        if denominator < 0:
            numerator, denominator = -numerator, -denominator
        self.numerator = numerator
        self.denominator = denominator

    @staticmethod
    def _to_fraction(value):
        # перетворює підтримувані типи на Fraction, інакше - None
        if isinstance(value, Fraction):
            return value
        if isinstance(value, int) and not isinstance(value, bool):
            return Fraction(value)
        if isinstance(value, (tuple, list)):
            if len(value) != 2:
                raise ValueError("Кортеж або список має містити рівно 2 елементи")
            return Fraction(value[0], value[1])
        if isinstance(value, dict):
            if "numerator" not in value or "denominator" not in value:
                raise ValueError("dict має містити поля numerator і denominator")
            return Fraction(value["numerator"], value["denominator"])
        return None

    def __add__(self, other):
        other = Fraction._to_fraction(other)
        if other is None:
            return NotImplemented
        # a/b + c/d = (a*d + c*b) / (b*d), результат скорочуємо
        numerator = self.numerator * other.denominator + other.numerator * self.denominator
        denominator = self.denominator * other.denominator
        divisor = gcd(numerator, denominator)
        return Fraction(numerator // divisor, denominator // divisor)

    # щоб працювало і 1 + Fraction, і (1, 2) + Fraction
    __radd__ = __add__

    def __str__(self):
        return f"{self.numerator}/{self.denominator}"

    def __repr__(self):
        return f"Fraction({self.numerator}, {self.denominator})"


if __name__ == "__main__":
    print("=== Створення дробів ===")
    tests = [(1, 2), (3, 4), (5, 1), (1, -2), (-3, -7), (0, 5), (7,)]
    for args in tests:
        f = Fraction(*args)
        print(f"Fraction{args} -> {f}  (чисельник={f.numerator}, знаменник={f.denominator})")

    print("\n=== Перевірка некоректних значень ===")
    bad_tests = [(1, 0), (0, 0), (1.5, 2), ("1", 2)]
    for args in bad_tests:
        try:
            Fraction(*args)
            print(f"Fraction{args} -> створено (помилка перевірки!)")
        except (ValueError, TypeError) as e:
            print(f"Fraction{args} -> {type(e).__name__}: {e}")
