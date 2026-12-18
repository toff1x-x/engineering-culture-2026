# Образ сервісу Helpdesk кафедри. Збирається командою `make build`.

FROM python:3.12-slim

WORKDIR /app

# Конфігурація приходить зі змінних оточення, .env в образ не копіюється.
# PYTHONPATH потрібен, бо код лежить у src/app і пакет не встановлюється.
# APP_HOST=0.0.0.0, бо 127.0.0.1 у контейнері недоступний ззовні.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності окремим шаром до коду: якщо requirements.txt не змінився,
# цей шар береться з кешу, і зміна коду перезбирає лише останній шар.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Процес працює від звичайного користувача, а не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Запуск той самий, що й у `make run`: хост і порт беруться з оточення.
EXPOSE 8000
CMD ["python", "-m", "app"]
