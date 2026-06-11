FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create a non-root user to run the bot
RUN addgroup --system bot && adduser --system --ingroup bot bot || true
USER bot

CMD ["python", "main.py"]
