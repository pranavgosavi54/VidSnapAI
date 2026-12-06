
FROM python:3.11-slim

WORKDIR /app

# Install FFmpeg
RUN apt-get update && apt-get install -y ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Create folders
RUN mkdir -p user_uploads static/reels

# Start Flask and video processor
CMD ["sh", "-c", "python generate_process.py & exec gunicorn --workers 1 --threads 4 --timeout 120 main:app"]
