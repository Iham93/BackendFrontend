# Dockerfile untuk BACKEND (Python Flask)
FROM python:3.11-slim

WORKDIR /app

# Install dependency sistem untuk mysqlclient
RUN apt-get update && apt-get install -y \
    pkg-config \
    default-libmysqlclient-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements dan install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy seluruh kodingan backend
COPY . .

# Buka port 5000
EXPOSE 5000

# Jalankan aplikasi
CMD ["python", "run.py"]