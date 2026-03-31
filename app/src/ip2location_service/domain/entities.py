from dataclasses import dataclass


@dataclass(frozen=True)
class LocationRecord:
    country_code: str
    country_name: str
    region_name: str
    city_name: str
