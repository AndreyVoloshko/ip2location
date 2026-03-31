.PHONY: install lint test local-up local-down local-logs sam-validate

SERVICE_NAME ?= ip2location-api
SAM_TEMPLATE ?= infrastructure/aws/template.yaml

install:
	poetry install

lint:
	poetry run ruff check .

test:
	poetry run pytest

local-up:
	docker compose up --build -d

local-down:
	docker compose down

local-logs:
	docker compose logs -f $(SERVICE_NAME)

sam-validate:
	sam validate -t $(SAM_TEMPLATE)
