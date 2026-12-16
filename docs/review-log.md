# Журнал рев'ю

## ЛР3

Окремої issue з ротацією не було, тому за домовленістю групи брав сусідів зверху і знизу в списку репозиторіїв: https://github.com/MarnyiDanylo/engineering-culture-2026-kn42-marnyi і https://github.com/bohdanmuko/engineering-culture-mukomela-kn42. На момент рев'ю відкритих pull request в обох не було, тому взяв обидва запасні PR курсу.

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3
  Найважливіше: зріз `items[offset:limit]` повертає порожню сторінку вже на другій сторінці, а тест цього не ловить, бо перевіряє лише `total >= 0`. Запропонував `items[offset:offset + limit]` і тест на другу сторінку.
- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4
  Найважливіше: PATCH на неіснуючий id мовчки створює новий запис замість 404, а через `created=datetime.now(UTC)` у параметрі за замовчуванням усі оновлені записи отримують час запуску сервера. Запропонував 404 і окрему модель для часткового оновлення.