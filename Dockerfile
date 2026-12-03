
FROM python:3.12.10-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY dashboard/ ./dashboard/
COPY tests/ ./tests/
COPY benchmark.py .
COPY benchmark_results.json .
COPY run.py .

EXPOSE 8000
EXPOSE 8501

CMD ["python", "run.py"]
