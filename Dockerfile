FROM python:3.10-slim

WORKDIR /app

COPY bot.py .
COPY sqlite_storage.py .

CMD ["python", "bot.py"]