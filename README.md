# Daily Weather Data Pipeline

A small ETL pipeline that pulls current weather from the free
[Open-Meteo](https://open-meteo.com/) API, validates it, and stores it in SQLite.
Built to practise reliable, testable data pipelines.

## Architecture

```
Open-Meteo API --> extract --> transform --> load --> SQLite (data/weather.db)
                   (retries)   (validation)  (idempotent)
                        \__________ logging (console + pipeline.log) __________/
```

| Step | File | What it does |
|---|---|---|
| Config | `pipeline/config.py` | Reads `LATITUDE`, `LONGITUDE`, `DB_PATH` from `.env` |
| Extract | `pipeline/extract.py` | HTTP request with timeout, status check and retries with backoff |
| Transform | `pipeline/transform.py` | Parses the response and rejects impossible values |
| Load | `pipeline/load.py` | Inserts one row per observation; running twice never duplicates |
| Run | `pipeline/run_pipeline.py` | Runs the steps; exits with code 1 on failure so a scheduler can detect it |

## Setup

```bash
git clone https://github.com/Maggarb/Daily-Weather-Data-Pipeline
cd Daily-Weather-Data-Pipeline
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                 # then edit the coordinates
```

## Run

```bash
python -m pipeline.run_pipeline    # fetch and store one observation
python check_db.py                 # print stored rows
python -m analysis.visualize       # plot temperature over time
```

## Test

```bash
pytest -v
```

Tests cover transformation and validation, idempotent loading, and API retry behaviour.
They run automatically on every push through GitHub Actions.

## Design decisions

- **Idempotent load:** a unique index on `(timestamp, latitude, longitude)` plus `INSERT OR IGNORE`.
- **Fail loudly:** errors are logged with a traceback and the process exits non-zero.
- **Data quality:** values outside physical ranges are rejected before they reach the database.

## Roadmap

- [ ] Docker and PostgreSQL
- [ ] dbt models (staging, daily and monthly aggregates) with tests
- [ ] Scheduling and backfills with Airflow
