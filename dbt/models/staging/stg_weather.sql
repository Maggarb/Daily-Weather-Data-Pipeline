-- Staging: rename columns and make units explicit. No business logic here.
select
    id                  as observation_id,
    observed_at,                                  -- UTC (the API default)
    latitude,
    longitude,
    temperature         as temperature_c,         -- degrees Celsius
    windspeed           as windspeed_kmh,         -- kilometres per hour
    loaded_at
from {{ source('raw', 'weather') }}
