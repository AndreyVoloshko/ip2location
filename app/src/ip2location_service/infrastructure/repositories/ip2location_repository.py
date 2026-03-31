from __future__ import annotations

from ipaddress import IPv4Address

import IP2Location
from ip2location_service.application.errors import LocationLookupError
from ip2location_service.application.ports import LocationRepository
from ip2location_service.domain.entities import LocationRecord


class Ip2LocationRepository(LocationRepository):
    def __init__(self, db_file: str) -> None:
        self._db_file = db_file
        self._db = IP2Location.IP2Location()
        try:
            self._db.open(self._db_file)
        except Exception as exc:
            raise LocationLookupError("Failed to initialize IP2Location database") from exc

    def lookup(self, ip: IPv4Address) -> LocationRecord:
        try:
            record = self._db.get_all(str(ip))
        except Exception as exc:
            raise LocationLookupError("Failed to read IP2Location database") from exc
        return LocationRecord(
            country_code=self._sanitize(record.country_short),
            country_name=self._sanitize(record.country_long),
            region_name=self._sanitize(record.region),
            city_name=self._sanitize(record.city),
        )

    @staticmethod
    def _sanitize(value: str) -> str:
        if not value or value == "-":
            return ""
        return value
