
# 1. Base Python image
FROM python:3.11-slim

# 2. Set working directory
WORKDIR /app

# 3. Copy dependency file
COPY requirements.txt .

# 4. Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy application files
COPY main.py .

# 6. Create data directory
RUN mkdir -p /app/data

# 7. Set Python environment
ENV PYTHONUNBUFFERED=1
ENV HISTORY_FILE=/app/data/chat_history.json

# 8. Expose API port
EXPOSE 8000

# 9. Start FastAPI server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
