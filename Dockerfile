# Настройка Docker с помощью ChatGPT
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/clean.py src/clean.py

CMD ["python", "src/clean.py"]
