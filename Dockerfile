FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 DATA_DIR=/data WORKERS=1
COPY requirements.txt .
RUN pip install -r requirements.txt && playwright install --with-deps chromium
COPY . .
RUN mkdir -p /data
EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.service:app --host 0.0.0.0 --port ${PORT:-8000}"]
