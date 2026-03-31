ARG PYTHON_IMAGE=python:3.12-slim
FROM ${PYTHON_IMAGE}

WORKDIR /app

ARG POETRY_VERSION
ENV POETRY_VIRTUALENVS_CREATE=false
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir "poetry==$POETRY_VERSION"

COPY pyproject.toml poetry.lock ./
RUN poetry install --no-interaction --no-ansi --only main

COPY . .

CMD ["sh", "-c", "poetry run uvicorn ${APP_MODULE:?APP_MODULE is required} --factory --app-dir /app/app/src --host ${APP_HOST:?APP_HOST is required} --port ${APP_PORT:?APP_PORT is required}"]
