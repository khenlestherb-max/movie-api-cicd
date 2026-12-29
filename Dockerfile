FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# The commit ID, shown by /health
ARG APP_VERSION=local
ENV APP_VERSION=$APP_VERSION

# Render provides PORT; 8000 is used on your computer
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
