from __future__ import annotations

import csv
from dataclasses import asdict
from enum import StrEnum
from io import StringIO
from ipaddress import IPv4Address

from ip2location_service.application.ports import LocationRepository


class ResponseFormat(StrEnum):
    JSON = "json"
    CSV = "csv"


class LookupIpLocationUseCase:
    def __init__(self, repository: LocationRepository, csv_delimiter: str) -> None:
        self._repository = repository
        self._csv_delimiter = csv_delimiter

    def execute(self, ip: IPv4Address, response_format: ResponseFormat) -> dict[str, str] | str:
        record = self._repository.lookup(ip)

        if response_format == ResponseFormat.JSON:
            return {
                "city_name": record.city_name,
                "country_code": record.country_code,
                "country_name": record.country_name,
                "region_name": record.region_name,
            }

        record_dict = asdict(record)
        csv_values = [
            record_dict["country_code"],
            record_dict["country_name"],
            record_dict["region_name"],
            record_dict["city_name"],
        ]
        buffer = StringIO()
        writer = csv.writer(buffer, delimiter=self._csv_delimiter, lineterminator="")
        writer.writerow(csv_values)
        return buffer.getvalue()
