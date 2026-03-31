# Architecture

The project follows clean architecture boundaries:

- `app/src/ip2location_service/domain`: domain entities
- `app/src/ip2location_service/application`: use cases and ports
- `app/src/ip2location_service/infrastructure`: external adapters (IP2Location DB, config)
- `app/src/ip2location_service/interfaces`: HTTP and Lambda entry points

Dependency direction is inward:

- Interfaces -> Application -> Domain
- Infrastructure -> Application + Domain

## Layer diagram

```mermaid
flowchart LR
    subgraph Interfaces
        HTTP[FastAPI endpoint]
        Lambda[Mangum Lambda handler]
    end

    subgraph Application
        UC[LookupIpLocationUseCase]
        Port[LocationRepository port]
    end

    subgraph Infrastructure
        Repo[Ip2LocationRepository]
        Config[Settings]
        BIN[(IP2Location BIN file)]
    end

    subgraph Domain
        Entity[LocationRecord]
    end

    HTTP --> UC
    Lambda --> HTTP
    UC --> Port
    Port --> Repo
    Repo --> BIN
    UC --> Entity
    Repo --> Entity
    Config --> Repo
```

## Flow

1. `GET /?ip=<ipv4>&format=<json|csv>`
2. FastAPI validates query params
3. `LookupIpLocationUseCase` requests data from repository port
4. `Ip2LocationRepository` reads local BIN file using `ip2location` package
5. Use case maps output to JSON schema or CSV schema
