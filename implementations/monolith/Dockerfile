FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

COPY implementations/monolith/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Shared code + monolith implementation
COPY shared /app/shared
COPY implementations/monolith /app/implementations/monolith

ENV PYTHONPATH=/app
ENV APP_ROLE=all

EXPOSE 8000

CMD ["uvicorn", "implementations.monolith.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
