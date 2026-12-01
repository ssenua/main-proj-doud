FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN useradd --create-home appuser \
    && mkdir -p /data /app/staticfiles \
    && chmod +x entrypoint.sh \
    && chown -R appuser:appuser /data /app

USER appuser

ENV DJANGO_DB_PATH=/data/db.sqlite3 \
    DJANGO_DEBUG=False

EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]
CMD ["gunicorn", "crawler_site.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120"]
