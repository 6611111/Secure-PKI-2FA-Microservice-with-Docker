FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN apt-get update && apt-get install -y cron && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -r requirements.txt

COPY app /app
COPY crontab /etc/cron.d/totp-cron
COPY cron /cron
COPY keys /keys

RUN chmod 0644 /etc/cron.d/totp-cron && crontab /etc/cron.d/totp-cron

RUN mkdir -p /data
# Ensure the log file exists and is writable
RUN touch /cron/last_code.txt && chmod 666 /cron/last_code.txt

# Fix PAM permissions for cron
RUN sed -i 's/pam_loginuid.so/pam_permit.so/g' /etc/pam.d/cron

CMD service cron start && uvicorn main:app --host 0.0.0.0 --port 8080
