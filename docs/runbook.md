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

## Де логи

Лог друкується в той самий термінал, де запущений сервіс, і для `make run`, і для `docker run`. Якщо контейнер запущений у фоні з `-d --name helpdesk`:

```bash
docker logs helpdesk
```

Сервіс, що не стартує, пише причину останнім рядком, наприклад `RuntimeError: Змінна оточення APP_ENV не задана`.

## Як відкотити реліз

Повний порядок, логи і час з репетиції в [docs/rollback.md](rollback.md). Відкат починається з запуску попереднього тега:

```bash
docker run --rm -p 8000:8000 ghcr.io/toff1x-x/engineering-culture-2026:v0.1.0
```
