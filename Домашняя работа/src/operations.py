"""Числовые операции и функции учебного языка."""

from decimal import Decimal, DivisionByZero
from operator import add, mul, sub, truediv

FIRST_CODE_POINT = 0
LAST_CODE_POINT = 0x10FFFF
FIRST_SURROGATE = 0xD800
LAST_SURROGATE = 0xDFFF


def unicode_character(number):
    """Преобразовать целый код Unicode в один символ."""
    if number != number.to_integral_value():
        raise ValueError("chr ожидает целый код Unicode")
    if not FIRST_CODE_POINT <= number <= LAST_CODE_POINT:
        raise ValueError("код chr вне диапазона Unicode U+0000..U+10FFFF")
    if FIRST_SURROGATE <= number <= LAST_SURROGATE:
        raise ValueError("chr не принимает суррогатные коды Unicode")
    return chr(int(number))


def divide(dividend, divisor):
    """Делить числа с единой диагностикой нулевого делителя."""
    if divisor.is_zero():
        raise DivisionByZero
    return truediv(dividend, divisor)


OPERATIONS = {
    "+": add, "-": sub, "*": mul, "/": divide,
    "abs": Decimal.copy_abs, "chr": unicode_character,
}


def apply_operation(operation, operands):
    """Проверить типы операндов и вычислить результат."""
    name = str(operation)
    function = OPERATIONS.get(name)
    if function is None:
        raise ValueError(f"неизвестная функция {name}")
    if any(not isinstance(value, Decimal) for value in operands):
        raise ValueError(f"{name} ожидает числовые операнды")
    return function(*operands)
