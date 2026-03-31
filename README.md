# IP2Location Service

IP geolocation lookup API ([IP2Location](https://www.ip2location.com/)) built with FastAPI and clean architecture, with local Docker runtime and AWS Lambda deployment via SAM.

## Why this project

This service provides a deterministic API contract for IP2Location lookups while keeping infrastructure and business logic cleanly separated. It is designed for production-minded usage, clear maintenance, and straightforward extension.

## Features

- Clean architecture boundaries (`domain`, `application`, `infrastructure`, `interfaces`)
- Stable `GET /` contract with `json` and `csv` response formats
- Docker-first local runtime with environment-driven configuration
- AWS SAM template with IAM auth toggle, throttling, log retention, and Lambda alarms
- CI quality and security checks (lint, tests, dependency audit, secret scanning, CodeQL)

## How it works

```mermaid
flowchart LR
    A[Client App or User] --> B[GET /?ip=...&format=...]
    B --> C[FastAPI Endpoint]
    C --> D[Lookup Use Case]
    D --> E[IP2Location Repository]
    E --> F[(BIN Database File)]
    D --> G[Response Mapper]
    G --> H[JSON or CSV Response]

    subgraph Runtime Options
      I[Docker Compose Local]
      J[AWS Lambda via SAM]
    end

    C -. runs in .-> I
    C -. runs in .-> J
```

## Documentation

- [Documentation index](docs/index.md)
- [Architecture](docs/architecture.md)
- [API contract](docs/api.md)
- [Deployment](docs/deployment.md)
- [Contributing](.github/CONTRIBUTING.md)
- [Security policy](.github/SECURITY.md)
- [Code of Conduct](.github/CODE_OF_CONDUCT.md)

## Quick Start

### Prerequisites

- Docker + Docker Compose
- Python 3.12
- Poetry
- IP2Location BIN file from [ip2location.com](https://www.ip2location.com/)

### 1) Configure local environment

```bash
cp .env.example .env
```

### 2) Add the BIN database

Place your BIN file in `app/db/`, for example:

- `app/db/IPV6-COUNTRY-REGION-CITY.BIN`

### 3) Run locally with Docker

```bash
docker compose up --build
```

### 4) Test the endpoint

```bash
curl "http://localhost:${APP_PORT}/?ip=113.53.111.32&format=json"
curl "http://localhost:${APP_PORT}/?ip=113.53.111.32&format=csv"
```

## API Summary

- Method: `GET`
- Path: `/`
- Query params:
  - `ip` (required, IPv4)
  - `format` (required, `json` or `csv`)

Full examples and response contract: [docs/api.md](docs/api.md).

## Development

```bash
make install
make lint
make test
make local-up
make local-logs
make local-down
```

Optional runtime integration test with a real BIN file:

```bash
IP2LOCATION_TEST_DB_FILE=app/db/IPV6-COUNTRY-REGION-CITY.BIN poetry run pytest app/tests/test_runtime_integration.py
```

## AWS Lambda Deployment (SAM)

```bash
sam build -t infrastructure/aws/template.yaml
sam deploy --guided -t infrastructure/aws/template.yaml
```

The Lambda package scope is intentionally limited to `app/src/`. Provide the BIN file at runtime (for example via Lambda Layer or EFS) and set `DbFilePath` accordingly.

## Project Structure

- `app/src/` - service source code
- `app/tests/` - API contract and runtime integration tests
- `app/db/` - local BIN database location (ignored by git except `.gitkeep`)
- `infrastructure/` - AWS SAM templates and deployment config
- `docs/` - architecture, API, deployment, and index docs

## License

MIT. See [LICENSE](LICENSE).
