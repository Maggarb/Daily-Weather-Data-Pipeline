# Daily Weather Data Pipeline

A small ETL pipeline that pulls current weather from the free
[Open-Meteo](https://open-meteo.com/) API, validates it, and stores it in PostgreSQL.
Built to practise reliable, testable, containerised data pipelines.

## Architecture

```
Open-Meteo API --> extract --> transform --> load --> PostgreSQL (Docker)
                   (retries)   (validation)  (idempotent)
                        \__________ logging (console + pipeline.log) __________/
```

| Step | File | What it does |
|---|---|---|
| Config | `pipeline/config.py` | Reads `LATITUDE`, `LONGITUDE`, `DATABASE_URL` from `.env` |
| Extract | `pipeline/extract.py` | HTTP request with timeout, status check and retries with backoff |
| Transform | `pipeline/transform.py` | Parses the response and rejects impossible values |
| Load | `pipeline/load.py` | Inserts one row per observation; running twice never duplicates |
| Run | `pipeline/run_pipeline.py` | Runs the steps; exits with code 1 on failure so a scheduler can detect it |

## Setup

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/) and Python 3.12+.

```bash
git clone https://github.com/Maggarb/Daily-Weather-Data-Pipeline
cd Daily-Weather-Data-Pipeline
cp .env.example .env              # Windows: copy .env.example .env
docker compose up -d db           # start PostgreSQL (creates the weather and weather_test databases)
```

## Run

**In Docker** (no local Python setup needed):

```bash
docker compose run --rm pipeline
```

**Locally:**

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m pipeline.run_pipeline    # Windows: py -m pipeline.run_pipeline
python check_db.py                 # print stored rows
python -m analysis.visualize       # plot temperature over time
```

## Test

```bash
pytest -v
```

Unit tests cover transformation, validation and API retries. Integration tests run the load step against a real PostgreSQL
(`TEST_DATABASE_URL`, a throwaway database) and are skipped if none is configured. GitHub Actions runs everything on every push,
with a PostgreSQL service container.

## Design decisions

- **Idempotent load:** a `UNIQUE (observed_at, latitude, longitude)` constraint plus `ON CONFLICT DO NOTHING`.
- **Fail loudly:** errors are logged with a traceback and the process exits non-zero.
- **Data quality:** values outside physical ranges are rejected before they reach the database.
- **Containerised:** the database and the pipeline run from `docker-compose.yml`, so setup is two commands.
- **Local-only credentials:** the passwords in `docker-compose.yml` are for local development; real deployments should use a secrets manager.

## Technologies

Python, PostgreSQL, Docker, Docker Compose, requests, psycopg, pandas, matplotlib, pytest, GitHub Actions

## Roadmap

- [x] Docker and PostgreSQL
- [ ] dbt models (staging, daily and monthly aggregates) with tests
- [ ] Scheduling and backfills with Airflow
