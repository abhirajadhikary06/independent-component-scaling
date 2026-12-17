FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libpq5 && rm -rf /var/lib/apt/lists/*
COPY implementations/microservices/notifications/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY shared /app/shared
COPY implementations/microservices/notifications /app/implementations/microservices/notifications
ENV PYTHONPATH=/app
EXPOSE 8000
CMD ["uvicorn", "implementations.microservices.notifications.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
