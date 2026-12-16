"""Межові випадки calculate_order_total.

Тестуємо тільки публічну функцію: мутанти курсу підміняють модуль цілим
файлом, і внутрішніх функцій у них немає. Кожне очікуване число пораховане
вручну в коментарі, а не скопійоване з того, що функція повернула.

Тип клієнта "guest" у тестах означає клієнта без знижки: такого типу в модулі
немає, тому сума не змінюється. Регіон "local" означає доставку за 0.
"""

from legacy.pricing import calculate_order_total


def item(price, quantity):
    return {"price": price, "quantity": quantity}


# Позиції замовлення


def test_empty_order_costs_nothing():
    assert calculate_order_total([], "guest", None, "local") == 0


def test_item_with_zero_quantity_is_ignored():
    # 0 штук не додає нічого, лишається 1 * 10 = 10
    items = [item(100, 0), item(10, 1)]

    assert calculate_order_total(items, "guest", None, "local") == 10


def test_item_with_negative_price_is_ignored():
    # позиція з ціною -0.5 не віднімається від суми, лишається 10
    items = [item(-0.5, 2), item(10, 1)]

    assert calculate_order_total(items, "guest", None, "local") == 10


def test_item_with_price_of_one_is_counted():
    # 5 * 1 = 5
    assert calculate_order_total([item(1, 5)], "guest", None, "local") == 5


def test_single_item_with_quantity_one():
    assert calculate_order_total([item(40, 1)], "guest", None, "local") == 40


def test_several_lines_are_summed():
    # 10 * 2 + 30 * 1 = 50
    items = [item(10, 2), item(30, 1)]

    assert calculate_order_total(items, "guest", None, "local") == 50


# Знижка за кількістю


def test_nine_items_do_not_get_the_bulk_discount():
    # 9 * 10 = 90, знижки ще немає
    assert calculate_order_total([item(10, 9)], "guest", None, "local") == 90


def test_ten_items_get_five_percent_bulk_discount():
    # 10 * 10 = 100, мінус 5% = 95
    assert calculate_order_total([item(10, 10)], "guest", None, "local") == 95


def test_bulk_discount_applies_per_line_not_per_order():
    # дві позиції по 5 штук: разом 10, але кожна менше 10, тож 5*10 + 5*10 = 100
    items = [item(10, 5), item(10, 5)]

    assert calculate_order_total(items, "guest", None, "local") == 100


# Знижка за типом клієнта


def test_regular_order_of_exactly_500_has_no_discount():
    assert calculate_order_total([item(500, 1)], "regular", None, "local") == 500


def test_regular_order_just_over_500_gets_five_percent():
    # 501 - 5% = 501 - 25.05 = 475.95
    assert calculate_order_total([item(501, 1)], "regular", None, "local") == 475.95


def test_regular_order_of_exactly_1000_gets_only_five_percent():
    # 1000 ще не "понад 1000": 1000 - 5% = 950
    assert calculate_order_total([item(1000, 1)], "regular", None, "local") == 950


def test_regular_order_just_over_1000_gets_ten_percent():
    # 1001 - 10% = 1001 - 100.1 = 900.9
    assert calculate_order_total([item(1001, 1)], "regular", None, "local") == 900.9


def test_vip_order_of_exactly_500_has_no_discount():
    assert calculate_order_total([item(500, 1)], "vip", None, "local") == 500


def test_vip_order_just_over_500_gets_ten_percent():
    # 501 - 10% = 501 - 50.1 = 450.9
    assert calculate_order_total([item(501, 1)], "vip", None, "local") == 450.9


def test_vip_order_of_exactly_1000_gets_only_ten_percent():
    # 1000 - 10% = 900
    assert calculate_order_total([item(1000, 1)], "vip", None, "local") == 900


def test_vip_order_just_over_1000_gets_fifteen_percent():
    # 1001 - 15% = 1001 - 150.15 = 850.85
    assert calculate_order_total([item(1001, 1)], "vip", None, "local") == 850.85


def test_staff_order_just_over_500_gets_fifteen_percent():
    # 501 - 15% = 501 - 75.15 = 425.85
    assert calculate_order_total([item(501, 1)], "staff", None, "local") == 425.85


def test_staff_order_of_exactly_1000_gets_only_fifteen_percent():
    # 1000 - 15% = 850
    assert calculate_order_total([item(1000, 1)], "staff", None, "local") == 850


def test_staff_order_just_over_1000_gets_twenty_percent():
    # 1001 - 20% = 1001 - 200.2 = 800.8
    assert calculate_order_total([item(1001, 1)], "staff", None, "local") == 800.8


def test_staff_order_of_exactly_500_has_no_discount():
    assert calculate_order_total([item(500, 1)], "staff", None, "local") == 500


def test_unknown_customer_type_gets_no_discount():
    assert calculate_order_total([item(2000, 1)], "guest", None, "local") == 2000


# Промокоди


def test_welcome_promo_takes_five_percent():
    # 200 - 5% = 190
    assert calculate_order_total([item(200, 1)], "guest", "WELCOME", "local") == 190


def test_spring_promo_takes_fifty_off_orders_over_300():
    # 400 - 50 = 350
    assert calculate_order_total([item(400, 1)], "guest", "SPRING", "local") == 350


def test_spring_promo_does_not_apply_to_order_of_exactly_300():
    assert calculate_order_total([item(300, 1)], "guest", "SPRING", "local") == 300


def test_spring_promo_applies_to_order_just_over_300():
    # 301 - 50 = 251
    assert calculate_order_total([item(301, 1)], "guest", "SPRING", "local") == 251


def test_unknown_promo_code_changes_nothing():
    assert calculate_order_total([item(200, 1)], "guest", "SUMMER", "local") == 200


def test_promo_is_applied_after_customer_discount():
    # 600 - 10% (vip) = 540, потім SPRING: 540 - 50 = 490
    assert calculate_order_total([item(600, 1)], "vip", "SPRING", "local") == 490


# Доставка


def test_national_delivery_costs_60_for_order_of_exactly_800():
    # 800 ще не "понад 800": 800 + 60 = 860
    assert calculate_order_total([item(800, 1)], "guest", None, "national") == 860


def test_national_delivery_is_free_just_over_800():
    assert calculate_order_total([item(801, 1)], "guest", None, "national") == 801


def test_international_delivery_costs_150_for_order_of_exactly_800():
    # 800 + 150 = 950
    assert calculate_order_total([item(800, 1)], "guest", None, "international") == 950


def test_international_delivery_costs_100_just_over_800():
    # 801 + 100 = 901
    assert calculate_order_total([item(801, 1)], "guest", None, "international") == 901


def test_delivery_threshold_uses_total_after_discounts():
    # 820 з WELCOME: 820 - 41 = 779, це не понад 800, тому +60 = 839
    total = calculate_order_total([item(820, 1)], "guest", "WELCOME", "national")

    assert total == 839


def test_empty_international_order_still_pays_delivery():
    # 0 + 150 = 150
    assert calculate_order_total([], "guest", None, "international") == 150


def test_result_is_rounded_to_cents():
    # 1.234 округлюється до двох знаків після коми: 1.23
    assert calculate_order_total([item(1.234, 1)], "guest", None, "local") == 1.23
