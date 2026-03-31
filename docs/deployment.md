# Deployment

## Infrastructure schema

```mermaid
flowchart LR
    User[Client or service caller] --> APIGW[API Gateway HTTP API]
    APIGW --> Lambda[AWS Lambda: ip2location]
    Lambda --> BIN[(BIN file from runtime path/layer/EFS)]
    Lambda --> Logs[CloudWatch Logs]

    CI[GitHub Actions or GitLab CI] --> SAM[AWS SAM build/deploy]
    DevMachine[Local machine] --> SAM
    SAM --> CloudFormation[AWS CloudFormation stack]
    CloudFormation --> APIGW
    CloudFormation --> Lambda
```

## Prerequisites

- AWS CLI configured
- AWS SAM CLI installed
- Python 3.12
- Poetry installed
- IP2Location BIN file present in `app/db/` (for local Docker)

## Configuration-first setup

Runtime and infrastructure values are centralized in config files:

- `.env` (copy from `.env.example`) for local Docker runtime variables
- `.env` also contains Docker build variables (`PYTHON_IMAGE`, `POETRY_VERSION`)
- `infrastructure/aws/samconfig.example.toml` for SAM deploy defaults
- `infrastructure/aws/template.yaml` parameters for AWS function/runtime limits
- API auth, throttling, and log-retention settings are also controlled by SAM parameters

## Get the database file

1. Go to [IP2Location](https://www.ip2location.com/).
2. Sign in and download the BIN database package you want to use.
3. Put the BIN file into the local `app/db/` directory.
4. Use `db/IPV6-COUNTRY-REGION-CITY.BIN` (container runtime path) or set `DB_FILE` explicitly.

For AWS Lambda deployments, package scope is limited to `app/src/`, so the BIN file should be provided externally (for example via Lambda layer, EFS mount, or startup download) and `DbFilePath` must point to that runtime path.

## Local deployment (Docker-only, isolated)

Local runtime is intentionally Docker-only (standalone service in container) to guarantee environment isolation and parity.

```bash
cp .env.example .env
docker compose up --build
```

The service listens on `http://localhost:${APP_PORT}` where `APP_PORT` comes from `.env`.

## SAM build and deploy

```bash
sam build -t infrastructure/aws/template.yaml
sam deploy --guided -t infrastructure/aws/template.yaml
```

Optional:

```bash
cp infrastructure/aws/samconfig.example.toml samconfig.toml
```

Then deploy with:

```bash
sam deploy
```

## Production hardening defaults in SAM

The template includes baseline controls for internet-facing workloads:

- IAM authorization toggle for HTTP API (`EnableIamAuth`)
- API throttling (`ApiThrottleBurstLimit`, `ApiThrottleRateLimit`)
- Lambda log retention (`LambdaLogRetentionDays`)
- CloudWatch alarms for Lambda errors and p95 duration

For internal services, keep `EnableIamAuth=true`. For public demo environments, set it to `false` intentionally.

Example external DB path for Lambda parameter override:

```bash
sam deploy --parameter-overrides DbFilePath=/opt/IPV6-COUNTRY-REGION-CITY.BIN
```

## CI/CD notes

Both CI templates validate/lint/test code and validate SAM infrastructure:

- GitHub Actions: `.github/workflows/ci.yml`
- GitLab CI: `.gitlab-ci.yml`

You can extend either pipeline with:

- `sam build`
- `sam deploy --no-confirm-changeset`
- environment-specific parameter overrides

## Poetry shortcuts

```bash
poetry install
poetry run ruff check .
poetry run pytest
```
