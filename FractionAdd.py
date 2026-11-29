# Д.З. Реалізувати оператор "+" для класу Fraction (попереднє ДЗ)
# передбачити можливість додавання інших дробів,
# а також цілих чисел, кортежів та лістів з 2 елементів,
# dict з полями numerator, denominator

from Fraction import Fraction

a = Fraction(1, 2)
b = Fraction(1, 3)

print("=== Fraction + Fraction ===")
print(f"{a} + {b} = {a + b}")
print(f"{a} + {a} = {a + a}")
print(f"{a} + {Fraction(-1, 2)} = {a + Fraction(-1, 2)}")

print("\n=== Fraction + int ===")
print(f"{a} + 2 = {a + 2}")
print(f"2 + {a} = {2 + a}")

print("\n=== Fraction + tuple / list ===")
print(f"{a} + (1, 4) = {a + (1, 4)}")
print(f"(1, 4) + {a} = {(1, 4) + a}")
print(f"{a} + [3, 4] = {a + [3, 4]}")
print(f"[3, 4] + {a} = {[3, 4] + a}")

print("\n=== Fraction + dict ===")
d = {"numerator": 2, "denominator": 3}
print(f"{a} + {d} = {a + d}")
print(f"{d} + {a} = {d + a}")

print("\n=== Ланцюжок ===")
print(f"{a} + 1 + (1, 3) + [1, 6] + {d} = {a + 1 + (1, 3) + [1, 6] + d}")

print("\n=== Некоректні значення ===")
bad_values = [(1, 2, 3), [1], (1, 0), {"numerator": 1}, 1.5, "1/2"]
for value in bad_values:
    try:
        print(f"{a} + {value!r} = {a + value}")
    except (ValueError, TypeError) as e:
        print(f"{a} + {value!r} -> {type(e).__name__}: {e}")
