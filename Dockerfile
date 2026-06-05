FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir proxmoxer fastapi uvicorn requests

COPY main.py .
COPY static ./static

EXPOSE 8765

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8765"]
