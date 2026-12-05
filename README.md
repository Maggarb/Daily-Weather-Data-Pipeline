# Daily Weather Data Pipeline

A small ETL pipeline that pulls current weather from the free
[Open-Meteo](https://open-meteo.com/) API, validates it, and stores it in PostgreSQL.
Built to practise reliable, testable, containerised data pipelines.

## Architecture

```
Open-Meteo API --> extract --> transform --> load --> PostgreSQL: public.weather (raw)
                   (retries)   (validation)  (idempotent)            |
                        \__ logging __/                             v  dbt
                                                  staging.stg_weather (view, clean names and units)
                                                              |
                                          marts.daily_weather, marts.monthly_weather (tables)

Airflow (hourly):  extract_and_load  -->  dbt_build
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

## Transform with dbt

dbt turns the raw `weather` table into documented, tested models. It runs in Docker, so you don't install it locally:

```bash
docker compose run --rm dbt build              # build all models and run all tests
docker compose run --rm dbt source freshness   # warn if no new data arrived recently
```

| Layer | Model | What it is |
|---|---|---|
| Source | `raw.weather` | The table written by the Python pipeline, with `unique` and `not_null` tests |
| Staging | `stg_weather` (view) | Renamed columns with explicit units (`temperature_c`, `windspeed_kmh`); times are UTC |
| Marts | `daily_weather`, `monthly_weather` (tables) | Count, average, min and max temperature and windspeed per day / month and location |

Data tests: uniqueness and not-null on keys, plus a custom test that fails if a temperature or windspeed is physically impossible.
Monthly figures are computed from staging, not from the daily table, because an average of daily averages is wrong when days have different numbers of readings.

## Schedule with Airflow

An Airflow DAG (`dags/weather_pipeline.py`) runs the pipeline every hour and then rebuilds the dbt models:

```
extract_and_load  -->  dbt_build
```

```bash
# once, only if your PostgreSQL volume already existed before Airflow was added:
docker compose exec db psql -U weather -d weather -c "CREATE DATABASE airflow;"

docker compose up -d airflow      # first start builds the image, which takes a few minutes
# open http://localhost:8080      (no login: local development only)
docker compose stop airflow       # stop it when you are done
```

- **Retries:** each task is retried twice, 5 minutes apart. The pipeline exits non-zero on failure, which is how Airflow knows a task failed.
- **No overlapping runs:** `max_active_runs=1`. If a run is stuck retrying, the next hour waits.
- **No catch-up:** the API returns only the current weather, so missed hours cannot be replayed (a real backfill would need Open-Meteo's historical API).
- **Isolation:** the pipeline and dbt run in their own virtualenv inside the Airflow image, so their dependencies cannot clash with Airflow's.
- **Metadata:** Airflow stores its state in an `airflow` database in the same PostgreSQL server.
- The DAG only runs while your computer and Docker are on. Airflow's own Docker guide recommends giving Docker at least 4 GB of memory.
- `docker compose up` here uses Airflow's `standalone` mode (all components in one container), which is meant for local use. A production setup would run the scheduler, API server and workers separately, with a real authentication manager and secrets.

## Test

```bash
pytest -v
```

Unit tests cover transformation, validation and API retries. Integration tests run the load step against a real PostgreSQL
(`TEST_DATABASE_URL`, a throwaway database) and are skipped if none is configured. GitHub Actions runs everything on every push,
with a PostgreSQL service container. The same workflow then loads sample data and runs `dbt build`, and a separate step checks that the Airflow DAG imports, has the right task order and retries. Everything is checked on every push.

## Design decisions

- **Idempotent load:** a `UNIQUE (observed_at, latitude, longitude)` constraint plus `ON CONFLICT DO NOTHING`.
- **Fail loudly:** errors are logged with a traceback and the process exits non-zero.
- **Data quality:** values outside physical ranges are rejected before they reach the database.
- **Containerised:** the database and the pipeline run from `docker-compose.yml`, so setup is two commands.
- **Local-only credentials:** the passwords in `docker-compose.yml` are for local development; real deployments should use a secrets manager.

## Technologies

Python, PostgreSQL, Docker, Docker Compose, dbt, Apache Airflow, requests, psycopg, pandas, matplotlib, pytest, GitHub Actions

## Roadmap

- [x] Docker and PostgreSQL
- [x] dbt models (staging, daily and monthly aggregates) with tests
- [x] Scheduling with Airflow (hourly DAG: pipeline, then dbt)
