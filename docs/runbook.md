# Runbook

Команди для того, у кого щось зламалось. Пояснення в README, тут тільки дії.

## Як запустити

Локально, з кореня репозиторію (у `.env` має стояти `APP_ENV=local`, зразок у `.env.example`):

```bash
make run
```

З релізу, без Python на машині:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/toff1x-x/engineering-culture-2026:v0.1.1
```

## Як перевірити, що сервіс живий

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.1"}
```

Немає відповіді або `Connection refused`: сервіс не піднявся, дивіться логи нижче.

Перевірка з кодом виходу (0 живий, 1 ні) і лічильники з моменту старту:

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
curl -s http://127.0.0.1:8000/metrics
```

## Де логи

Сервіс пише один рядок JSON на подію в stdout: і `make run`, і `docker run` друкують його в той самий термінал. Щоб лог лишився у файлі, запускайте з перенаправленням:

```bash
make run > service.log 2>&1
```

Помилки і повільні місця одним фільтром за полем:

```bash
grep '"level": "error"' service.log
grep '"status": 500' service.log | head
```

Кожен рядок запиту має `ts`, `request_id`, `method`, `path`, `status` і `duration_ms`; той самий `request_id` клієнт бачить у заголовку `X-Request-ID`. Якщо контейнер запущений у фоні з `-d --name helpdesk`:

```bash
docker logs helpdesk
```

Сервіс, що не стартує, пише причину останнім рядком, наприклад `RuntimeError: Змінна оточення APP_ENV не задана`.

## Як відкотити реліз

Повний порядок, логи і час з репетиції в [docs/rollback.md](rollback.md). Відкат починається з запуску попереднього тега:

```bash
docker run --rm -p 8000:8000 ghcr.io/toff1x-x/engineering-culture-2026:v0.1.0
```

## Сервіс віддає 500

Ознака: у звіті `tools/load.py` або в `/metrics` з'явився код 500, клієнти бачать `Internal Server Error`. Приклад повного розбору: [постмортем 2026-12-20](postmortems/2026-12-20-items-500.md).

Скільки помилок і на яких шляхах:

```bash
grep -c '"status": 500' service.log
grep '"status": 500' service.log | head -3
```

Клас винятку і місце в коді (рядки з `src/app` у трасуванні):

```bash
grep -m1 -A80 "Traceback" service.log | grep -A2 "src/app"
```

Якщо помилка з'явилась після останнього злиття, спершу зупиніть аварію: кнопка **Revert** на сторінці того pull request або маленький `fix:` PR, що прибирає зламаний виклик. Для релізу див. розділ «Як відкотити реліз». Лагодити причину з тестом треба окремим PR.

Перевірити, що аварію зупинено:

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000; echo "exit=$?"
python3 tools/load.py --seconds 120
grep -c '"status": 500' service.log
```
