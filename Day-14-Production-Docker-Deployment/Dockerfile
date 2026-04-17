FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY Day-14-Production-Docker-Deployment /app/Day-14-Production-Docker-Deployment

WORKDIR /app/Day-14-Production-Docker-Deployment

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

