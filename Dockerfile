FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

EXPOSE 8000

# Railway inyecta la variable PORT y espera que la app escuche ahí.
# Usamos forma shell (no array) para que ${PORT:-8000} se expanda.
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
