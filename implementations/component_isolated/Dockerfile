FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

COPY implementations/component_isolated/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY shared /app/shared
COPY implementations/component_isolated /app/implementations/component_isolated

ENV PYTHONPATH=/app
ENV APP_ROLE=auth

EXPOSE 8000

# Role is selected at runtime via APP_ROLE environment variable
CMD ["sh", "-c", "uvicorn implementations.component_isolated.app.main:app --host 0.0.0.0 --port 8000"]
