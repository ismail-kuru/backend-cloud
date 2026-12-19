FROM python:3.12-slim

# Print the logs right away instead of collecting them first.
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# The packages change less often than the code, so they get their own cached layer.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run the server as a normal user, not as root.
RUN useradd --create-home --uid 10001 app
USER app

EXPOSE 8000

# "--access-logfile -" prints one line per request, which "docker logs" shows.
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-"]
