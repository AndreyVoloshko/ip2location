# API Contract

This contract is replicated from the original internal service.

## Endpoint

- Method: `GET`
- Path: `/`

## Query Parameters

- `ip` (required): IPv4 address
- `format` (required): `json` or `csv`

## JSON response (`format=json`)

```json
{
  "city_name": "Ko Samui",
  "country_code": "TH",
  "country_name": "Thailand",
  "region_name": "Surat Thani"
}
```

## CSV response (`format=csv`)

Delimiter is configurable by `CSV_DELIMITER` (default `;`).
Field order is fixed:

1. `country_code`
2. `country_name`
3. `region_name`
4. `city_name`

Example:

```csv
TH;Thailand;Surat Thani;Ko Samui
```

## Example requests

```bash
curl "http://localhost:${APP_PORT}/?ip=113.53.111.32&format=json"
curl "http://localhost:${APP_PORT}/?ip=113.53.111.32&format=csv"
```
