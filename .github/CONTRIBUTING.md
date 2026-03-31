# Contributing

Thanks for your interest in improving this project.

Please read and follow the [Code of Conduct](CODE_OF_CONDUCT.md) in all project spaces.

## Development setup

1. Fork the repository and create a feature branch.
2. Copy environment defaults:

   ```bash
   cp .env.example .env
   ```

3. Install dependencies:

   ```bash
   poetry install
   ```

4. Run checks before opening a pull request:

   ```bash
   make lint
   make test
   ```

Optional integration coverage (requires a local BIN file):

```bash
IP2LOCATION_TEST_DB_FILE=app/db/IPV6-COUNTRY-REGION-CITY.BIN poetry run pytest app/tests/test_runtime_integration.py
```

## Pull request guidelines

- Keep pull requests focused on one logical change.
- Add or update tests when behavior changes.
- Update docs (`README.md` and files in `docs/`) when interfaces or deployment steps change.
- Ensure CI is green.

## Reporting issues

Please include:

- current behavior
- expected behavior
- reproduction steps
- environment details (OS, Python version, Docker/SAM versions if relevant)
