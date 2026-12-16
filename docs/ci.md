# Пайплайн

Пайплайн `ci.yml` прийшов з виклику курсу ЛР4 з трьома дефектами. Нижче кожен дефект: що було не так, як я його побачив і як полагодив. Усе в pull request https://github.com/toff1x-x/engineering-culture-2026/pull/25.

## Дефект 1. Пайплайн не запускався на pull request

Що було не так. У розділі `on:` стояв лише `push` у гілку `main`. Про `pull_request` там нічого не було, тому на pull request пайплайн не запускався взагалі, а required checks не було з чого вибирати.

Як побачив. У PR #25 у списку перевірок були тільки «Перевірка курсу» і «Мутанти курсу», а жодного job з CI (lint, test, build) не було. Напис «All checks have passed» при цьому вводив в оману: перевіряти було нікому.

Як полагодив. Додав у `on:` рядок `pull_request:`, коміт https://github.com/toff1x-x/engineering-culture-2026/commit/3e76815.

## Дефект 2. Job lint падав, не почавши роботу

Що було не так. У job `lint` не було кроку `actions/checkout`. Кожен job запускається на окремій чистій машині, тож без checkout на ній немає ні коду, ні `Makefile`, ні `pyproject.toml`.

Як побачив. Після виправлення дефекту 1 job `CI / lint` падав через 2 секунди на кроці «Поставити Python» з помилкою `Error: No file in /home/runner/work/... matched to [**/requirements.txt or **/pyproject.toml] for pip. Make sure you have checked out the target repository`. До кроку «Лінтер» справа не доходила.

Як полагодив. Додав першим кроком job `lint` крок «Забрати код» з `uses: actions/checkout@v7`, як у `test` і `build`, коміт https://github.com/toff1x-x/engineering-culture-2026/commit/502fd89.

## Дефект 3. Job test був зеленим навіть з упалими тестами

Що було не так. У кроці «Тести» job `test` стояло `continue-on-error: true`. З ним крок, у якому тести впали, однаково вважається успішним, тож job `test` був зеленим завжди. Якби його поставили в required checks, зламаний код однаково пройшов би в `main`.

Як побачив. Ніде видимо не ламалось, тому перевірив навмисно: зламав власний тест (очікуваний код 404 замінив на 500) і запушив. Job `CI / build` почервонів, а `CI / test` лишився зеленим, хоча всередині кроку «Тести» був `1 failed`.

Як полагодив. Прибрав рядок `continue-on-error: true` з кроку «Тести», коміт https://github.com/toff1x-x/engineering-culture-2026/commit/9a36467. Після цього той самий зламаний тест зробив `CI / test` червоним. Потім повернув тест.