# Д.З. Забезпечити введення з консолі величин початку та кінця діапазону,
# вивести усі числа з діапазону включно з межами.
# Наприклад:
#   1 5 > 1 2 3 4 5
#   5 1 > 5 4 3 2 1
#   5 5 > 5


def print_range(start, end):
    step = 1 if start <= end else -1
    for i in range(start, end + step, step):
        print(i, end=" ")
    print()


start, end = map(int, input("Введіть початок і кінець діапазону через пробіл: ").split())
print_range(start, end)
