FROM python:3.12-slim

RUN pip install --no-cache-dir "dbt-core==1.12.8" "dbt-postgres==1.11.0"

ENV DBT_SEND_ANONYMOUS_USAGE_STATS=false
WORKDIR /dbt
ENTRYPOINT ["dbt"]
