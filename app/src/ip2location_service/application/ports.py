from __future__ import annotations

from abc import ABC, abstractmethod
from ipaddress import IPv4Address

from ip2location_service.domain.entities import LocationRecord


class LocationRepository(ABC):
    @abstractmethod
    def lookup(self, ip: IPv4Address) -> LocationRecord:
        raise NotImplementedError
