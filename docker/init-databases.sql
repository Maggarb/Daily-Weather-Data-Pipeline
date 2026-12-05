-- Runs once, when the PostgreSQL volume is first created.
CREATE DATABASE weather_test;   -- throwaway database for the integration tests
CREATE DATABASE airflow;        -- Airflow's own metadata (runs, task states, ...)
