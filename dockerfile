# Используем официальный легковесный базовый образ Python
FROM python:3.11-slim

# Устанавливаем рабочую директорию в контейнере
WORKDIR /app

# Устанавливаем переменные окружения для Python
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

# Копируем файл зависимостей и устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь исходный код проекта в образ
COPY . .

# Выполняем сбор статических файлов
RUN python manage.py collectstatic --noinput

# Открываем порт 8000 для приложения
EXPOSE 8000

# Запускаем приложение через Gunicorn (WSGI-сервер)
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "config.wsgi:application"]
