FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      build-essential \
      libpq-dev \
      python3-dev \
 && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir pipenv

COPY Pipfile ./
COPY Pipfile.lock* ./

RUN if [ -f Pipfile.lock ]; then \
        pipenv install --system --deploy --ignore-pipfile; \
    else \
        pipenv install --system --skip-lock; \
    fi

COPY . .

RUN python manage.py collectstatic --noinput

CMD ["gunicorn", "IMDC.wsgi:application", "--bind", "0.0.0.0:8001"]
