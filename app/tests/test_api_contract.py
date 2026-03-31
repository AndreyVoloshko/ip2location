from ipaddress import IPv4Address

from fastapi.testclient import TestClient
from ip2location_service.application.errors import LocationLookupError
from ip2location_service.application.use_cases import LookupIpLocationUseCase
from ip2location_service.domain.entities import LocationRecord
from ip2location_service.infrastructure.config import Settings
from ip2location_service.interfaces.fastapi_app import create_app


class FakeRepository:
    def lookup(self, ip: IPv4Address) -> LocationRecord:
        _ = ip
        return LocationRecord(
            country_code="TH",
            country_name="Thailand",
            region_name="Surat Thani",
            city_name="Ko Samui",
        )


def build_client() -> TestClient:
    use_case = LookupIpLocationUseCase(repository=FakeRepository(), csv_delimiter=";")
    settings = Settings(
        app_title="IP2Location Service",
        app_version="1.0.0",
        debug=True,
        db_file="db/IPV6-COUNTRY-REGION-CITY.BIN",
        csv_delimiter=";",
        log_level="INFO",
    )
    app = create_app(use_case=use_case, settings=settings)
    return TestClient(app)


def test_json_response_contract():
    client = build_client()
    response = client.get("/", params={"ip": "113.53.111.32", "format": "json"})

    assert response.status_code == 200
    assert response.json() == {
        "city_name": "Ko Samui",
        "country_code": "TH",
        "country_name": "Thailand",
        "region_name": "Surat Thani",
    }


def test_csv_response_contract():
    client = build_client()
    response = client.get("/", params={"ip": "113.53.111.32", "format": "csv"})

    assert response.status_code == 200
    assert response.text == "TH;Thailand;Surat Thani;Ko Samui"
    assert response.headers["content-type"].startswith("text/csv")


def test_invalid_ip_validation():
    client = build_client()
    response = client.get("/", params={"ip": "999.1.1.1", "format": "json"})

    assert response.status_code == 422


def test_lookup_error_maps_to_503():
    class FailingRepository:
        def lookup(self, ip: IPv4Address) -> LocationRecord:
            _ = ip
            raise LocationLookupError("boom")

    use_case = LookupIpLocationUseCase(repository=FailingRepository(), csv_delimiter=";")
    settings = Settings(
        app_title="IP2Location Service",
        app_version="1.0.0",
        debug=True,
        db_file="db/IPV6-COUNTRY-REGION-CITY.BIN",
        csv_delimiter=";",
        log_level="INFO",
    )
    app = create_app(use_case=use_case, settings=settings)
    client = TestClient(app)

    response = client.get("/", params={"ip": "113.53.111.32", "format": "json"})

    assert response.status_code == 503
    assert response.json() == {"detail": "Lookup database unavailable"}


def test_csv_response_escapes_delimiter_and_quotes():
    class DelimiterRepository:
        def lookup(self, ip: IPv4Address) -> LocationRecord:
            _ = ip
            return LocationRecord(
                country_code='T"H',
                country_name="Thailand; Kingdom",
                region_name="Surat Thani",
                city_name='Ko "Samui"',
            )

    use_case = LookupIpLocationUseCase(repository=DelimiterRepository(), csv_delimiter=";")
    settings = Settings(
        app_title="IP2Location Service",
        app_version="1.0.0",
        debug=True,
        db_file="db/IPV6-COUNTRY-REGION-CITY.BIN",
        csv_delimiter=";",
        log_level="INFO",
    )
    app = create_app(use_case=use_case, settings=settings)
    client = TestClient(app)

    response = client.get("/", params={"ip": "113.53.111.32", "format": "csv"})

    assert response.status_code == 200
    assert response.text == '"T""H";"Thailand; Kingdom";Surat Thani;"Ko ""Samui"""'
