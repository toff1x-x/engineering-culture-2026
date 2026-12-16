"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Тести в
`tests/legacy/` фіксують його поведінку, і після рефакторингу вони лишились
зеленими без жодної правки.
"""

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05

SMALL_ORDER_THRESHOLD = 500
LARGE_ORDER_THRESHOLD = 1000

# Знижка за типом клієнта: "large" для замовлення понад LARGE_ORDER_THRESHOLD,
# "small" для замовлення понад SMALL_ORDER_THRESHOLD.
CUSTOMER_DISCOUNTS = {
    "regular": {"large": 0.10, "small": 0.05},
    "vip": {"large": 0.15, "small": 0.10},
    "staff": {"large": 0.20, "small": 0.15},
}

WELCOME_DISCOUNT = 0.05
SPRING_MIN_TOTAL = 300
SPRING_AMOUNT_OFF = 50

FREE_DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY_FEE = 60
INTERNATIONAL_DELIVERY_FEE = 150
INTERNATIONAL_DELIVERY_FEE_LARGE = 100


def _line_total(item):
    if item["quantity"] <= 0 or item["price"] <= 0:
        return 0
    line = item["price"] * item["quantity"]
    if item["quantity"] >= BULK_QUANTITY:
        line = line - line * BULK_DISCOUNT
    return line


def _apply_customer_discount(total, customer_type):
    if customer_type not in CUSTOMER_DISCOUNTS:
        return total
    discounts = CUSTOMER_DISCOUNTS[customer_type]
    if total > LARGE_ORDER_THRESHOLD:
        return total - total * discounts["large"]
    if total > SMALL_ORDER_THRESHOLD:
        return total - total * discounts["small"]
    return total


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_DISCOUNT
    if promo_code == "SPRING" and total > SPRING_MIN_TOTAL:
        return total - SPRING_AMOUNT_OFF
    return total


def _delivery_fee(total, region):
    if region == "local":
        return 0
    if region == "national":
        return 0 if total > FREE_DELIVERY_THRESHOLD else NATIONAL_DELIVERY_FEE
    if total > FREE_DELIVERY_THRESHOLD:
        return INTERNATIONAL_DELIVERY_FEE_LARGE
    return INTERNATIONAL_DELIVERY_FEE


def calculate_order_total(items, customer_type, promo_code, region):
    total = 0
    for item in items:
        total = total + _line_total(item)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo(total, promo_code)
    total = total + _delivery_fee(total, region)
    if total < 0:
        total = 0
    return round(total, 2)
