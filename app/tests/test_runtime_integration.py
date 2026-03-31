import importlib
import json
import os
from ipaddress import IPv4Address
from pathlib import Path

import pytest
from ip2location_service.infrastructure.repositories.ip2location_repository import (
    Ip2LocationRepository,
)
from ip2location_service.interfaces.fastapi_app import get_use_case


def test_repository_lookup_with_real_bin_if_available():
    db_file = os.getenv("IP2LOCATION_TEST_DB_FILE", "app/db/IPV6-COUNTRY-REGION-CITY.BIN")
    if not Path(db_file).exists():
        pytest.skip("No BIN file available; set IP2LOCATION_TEST_DB_FILE or place BIN in app/db/")

    repository = Ip2LocationRepository(db_file=db_file)
    record = repository.lookup(IPv4Address("8.8.8.8"))

    assert isinstance(record.country_code, str)
    assert isinstance(record.country_name, str)
    assert isinstance(record.region_name, str)
    assert isinstance(record.city_name, str)


def test_lambda_handler_http_api_event_with_dependency_override(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("APP_TITLE", "IP2Location Service")
    monkeypatch.setenv("APP_VERSION", "1.0.0")
    monkeypatch.setenv("DEBUG", "true")
    monkeypatch.setenv("DB_FILE", "db/IPV6-COUNTRY-REGION-CITY.BIN")
    monkeypatch.setenv("CSV_DELIMITER", ";")
    monkeypatch.setenv("LOG_LEVEL", "INFO")

    module = importlib.import_module("ip2location_service.interfaces.lambda_handler")
    module = importlib.reload(module)

    class FakeUseCase:
        def execute(self, ip: IPv4Address, response_format):
            _ = ip
            if response_format.value == "csv":
                return "TH;Thailand;Surat Thani;Ko Samui"
            return {
                "city_name": "Ko Samui",
                "country_code": "TH",
                "country_name": "Thailand",
                "region_name": "Surat Thani",
            }

    module.app.dependency_overrides[get_use_case] = lambda: FakeUseCase()
    try:
        event = {
            "version": "2.0",
            "routeKey": "GET /",
            "rawPath": "/",
            "rawQueryString": "ip=113.53.111.32&format=json",
            "headers": {
                "accept": "application/json",
                "host": "localhost",
            },
            "requestContext": {
                "accountId": "123456789012",
                "apiId": "api-id",
                "domainName": "localhost",
                "domainPrefix": "localhost",
                "http": {
                    "method": "GET",
                    "path": "/",
                    "protocol": "HTTP/1.1",
                    "sourceIp": "127.0.0.1",
                    "userAgent": "pytest",
                },
                "requestId": "request-id",
                "routeKey": "GET /",
                "stage": "$default",
                "time": "01/Jan/2026:00:00:00 +0000",
                "timeEpoch": 0,
            },
            "isBase64Encoded": False,
        }

        response = module.handler(event, {})
    finally:
        module.app.dependency_overrides.clear()

    assert response["statusCode"] == 200
    assert response["isBase64Encoded"] is False
    assert json.loads(response["body"]) == {
        "city_name": "Ko Samui",
        "country_code": "TH",
        "country_name": "Thailand",
        "region_name": "Surat Thani",
    }
