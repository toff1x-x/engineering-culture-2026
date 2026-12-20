# Рев'ю патча асистента: звіти за записами

Патч з гілки курсу `challenge/lr11`: `src/app/reports.py` і `tests/test_reports.py`. На патчі як отриманому `make lint` і `make test` зелені (69 passed), тобто пайплайн проблем не бачить. Номери рядків нижче за патчем як отриманим (перший коміт PR). Порядок пошуку за слайдом 18 L8: тести, виклики, дублювання, розмір diff, те, чого немає.

## Знахідка 1. Тест експорту зелений за будь-якої реалізації

Що не так. `tests/test_reports.py:22`: цикл `for item in storage.list_all()` іде по списку, який рядком вище очищено `storage.clear()`, тому `assert` у рядку 23 не виконується жодного разу.

Чим загрожує. Тест виглядає як перевірка CSV, але не перевіряє нічого: зламаний експорт (див. знахідку 2) проходить CI зеленим, і наступна регресія у `build_csv` теж пройде непоміченою.

Як перевірено. Тимчасово замінив `return buffer.getvalue()` у `build_csv` на `return ""` і запустив `.venv/bin/python -m pytest tests/test_reports.py -v`: `test_export_contains_every_item PASSED`. Після цього повернув файл `git checkout -- src/app/reports.py`.

## Знахідка 2. Виклик методу, якого не існує

Що не так. `src/app/reports.py:31`: `writer.write_row(...)`, але в `csv.writer` такого методу немає, є лише `writerow`; коментар поруч упевнено описує вигаданий метод.

Чим загрожує. Експорт падає з 500 на першому ж записі, тобто на будь-якій реальній базі ендпойнт `GET /reports/export.csv` не працює взагалі. Працює він тільки на порожньому сховищі, на якому його й перевіряв тест із знахідки 1.

Як перевірено. `make run`, далі `curl -X POST /items` з одним записом і `curl -i /reports/export.csv`: `HTTP/1.1 500 Internal Server Error`. У `service.log` рядок `"path": "/reports/export.csv", "status": 500, "error": "AttributeError"` і трасування `AttributeError: '_csv.writer' object has no attribute 'write_row'. Did you mean: 'writerow'?`.

## Знахідка 3. Запис файла за межі теки експорту

Що не так. `src/app/reports.py:65`: параметр запиту `filename` без перевірки склеюється з текою через `os.path.join(EXPORT_DIR, filename)`, тож `../` або абсолютний шлях виводять запис куди завгодно.

Чим загрожує. Будь-хто, хто може зробити GET на сервіс, записує файл від імені процесу сервісу в довільне місце: може перезаписати `.env`, код у `src/app/` чи конфіг, і наступний перезапуск підхопить чужий вміст. Це path traversal, OWASP A01 Broken Access Control.

Як перевірено. На порожньому сховищі `curl "http://127.0.0.1:8000/reports/export.csv?filename=../../../tmp/pwned.csv"` відповів 200, `ls -la /tmp/pwned.csv` показав новий файл з рядком заголовків, а тека `exports/` лишилась порожньою.

## Знахідка 4. Абстракція і фабрика для одного формату

Що не так. `src/app/reports.py:35`: абстрактний `ReportFormatter`, `CsvReportFormatter` і `ReportFormatterFactory` з реєстром (рядки 35–52) обгортають один виклик `build_csv`, а формат у реєстрі лише один, `csv`.

Чим загрожує. 18 рядків коду, які нічого не роблять, але кожна наступна зміна експорту йде крізь три класи і реєстр замість однієї функції: більше читати, більше тестувати, більше місць для помилки. Гілка `ValueError` у фабриці недосяжна з ендпойнта, бо назва формату там захардкоджена.

Як перевірено. `sed -n '35,67p' src/app/reports.py`: у `_registry` один ключ `"csv"`, `CsvReportFormatter.render` лише викликає `build_csv`, а `export_csv` викликає фабрику з константою `"csv"`. Після заміни на прямий виклик `build_csv(storage.list_all())` усі тести зелені.

## Що змінено

- `writerow` замість `write_row`.
- `filename` приймається лише як ім'я виду `назва.csv` (літери, цифри, `_`, `-`), інакше 400; запис через `Path(EXPORT_DIR) / filename`.
- Класи форматера і фабрику прибрано, ендпойнт викликає `build_csv` напряму.
- Тест із знахідки 1 замінено: `test_build_csv_has_row_for_every_item` перевіряє CSV на двох записах, `test_export_returns_created_item` і `test_export_rejects_path_outside_export_dir` ловлять знахідки 2 і 3. На початковому модулі всі три червоні.
