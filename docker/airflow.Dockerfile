FROM apache/airflow:3.3.2-python3.12

# The pipeline and dbt live in their own virtualenv, away from Airflow's pinned dependencies.
COPY requirements.txt /tmp/requirements.txt
RUN python -m venv /home/airflow/venv \
 && /home/airflow/venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt \
        "dbt-core==1.12.8" "dbt-postgres==1.11.0"

# Airflow 3 talks to PostgreSQL through asyncpg as well; a no-op if the image already has it.
RUN pip install --no-cache-dir asyncpg

# Create the folder first so it belongs to the airflow user, not to root.
RUN mkdir -p /opt/airflow/project
