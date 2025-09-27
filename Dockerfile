# =========================
# Base image
# =========================
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install pipenv
RUN pip install --no-cache-dir pipenv

# Copy Pipenv files
COPY Pipfile Pipfile.lock ./

# Install dependencies from Pipenv
RUN pipenv install --system --deploy --ignore-pipfile

# Copy project files
COPY . .

# =========================
# Development (Django runserver)
# =========================
# CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

# =========================
# Production (Gunicorn)
# =========================
CMD ["gunicorn", "IMDC.wsgi:application", "--bind", "0.0.0.0:8000"]
