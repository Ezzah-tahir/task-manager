# 1. Slim base image: Python without the extra tools we don't need
FROM python:3.12-slim

# 2. Python settings: no .pyc files, and logs are shown immediately
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. Working directory inside the container
WORKDIR /app

# 4. Install dependencies first, so Docker can cache this layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Create a non-root user to run the application
RUN useradd --create-home --shell /usr/sbin/nologin appuser

# 6. Copy the application code, owned by that user
COPY --chown=appuser:appuser . .

# 7. Switch from root to the non-root user
USER appuser

# 8. Document the port the app listens on
EXPOSE 8000

# 9. Start the app with Gunicorn instead of the Flask development server
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app:app"]