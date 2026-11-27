# Build from the services/ folder:  docker build -f notification/Dockerfile .
FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 SERVICE_NAME=notification SERVICE_BASE_DIR=/app

WORKDIR /app
COPY common /common
RUN pip install --no-cache-dir /common
COPY notification/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY notification /app

RUN useradd --create-home appuser && mkdir -p /app/media /app/staticfiles && chown -R appuser /app
USER appuser

EXPOSE 8000
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py collectstatic --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers ${GUNICORN_WORKERS:-2} --timeout 120"]
