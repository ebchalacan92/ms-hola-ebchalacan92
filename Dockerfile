FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app
COPY main.py /app/main.py
USER 1001:0
EXPOSE 8000
CMD ["python", "main.py"]
