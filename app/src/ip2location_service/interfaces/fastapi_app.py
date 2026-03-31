from __future__ import annotations

from functools import lru_cache
from ipaddress import IPv4Address
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import PlainTextResponse
from ip2location_service.application.errors import LocationLookupError
from ip2location_service.application.use_cases import LookupIpLocationUseCase, ResponseFormat
from ip2location_service.infrastructure.config import Settings, get_settings
from ip2location_service.infrastructure.repositories.ip2location_repository import (
    Ip2LocationRepository,
)


def create_use_case(settings: Settings) -> LookupIpLocationUseCase:
    repository = Ip2LocationRepository(db_file=settings.db_file)
    return LookupIpLocationUseCase(repository=repository, csv_delimiter=settings.csv_delimiter)


@lru_cache(maxsize=1)
def get_use_case() -> LookupIpLocationUseCase:
    try:
        return create_use_case(get_settings())
    except LocationLookupError as exc:
        raise HTTPException(status_code=503, detail="Lookup database unavailable") from exc


IpParam = Annotated[IPv4Address, Query(description="Any IPv4 address")]
UseCaseDep = Annotated[LookupIpLocationUseCase, Depends(get_use_case)]


def create_app(
    use_case: LookupIpLocationUseCase | None = None,
    settings: Settings | None = None,
) -> FastAPI:
    app_settings = settings or get_settings()
    app = FastAPI(
        title=app_settings.app_title,
        version=app_settings.app_version,
        docs_url="/docs",
        redoc_url=None,
    )

    if use_case is not None:
        app.dependency_overrides[get_use_case] = lambda: use_case

    @app.get("/", tags=["lookup"])
    def lookup_ip(
        ip: IpParam,
        response_format: Annotated[
            ResponseFormat,
            Query(alias="format", description="Response format: json or csv"),
        ],
        live_use_case: UseCaseDep,
    ):
        try:
            response = live_use_case.execute(ip=ip, response_format=response_format)
        except LocationLookupError as exc:
            raise HTTPException(status_code=503, detail="Lookup database unavailable") from exc
        except Exception as exc:  # pragma: no cover - defensive boundary
            raise HTTPException(status_code=500, detail="Lookup failed") from exc

        if response_format == ResponseFormat.CSV:
            return PlainTextResponse(content=response, media_type="text/csv")

        return response

    return app

