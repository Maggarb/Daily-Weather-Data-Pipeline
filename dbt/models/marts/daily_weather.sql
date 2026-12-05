-- One row per day and location.
select
    md5(cast(cast(observed_at as date) as text) || '|' || latitude::text || '|' || longitude::text)
                                                    as daily_weather_key,
    cast(observed_at as date)                       as observation_date,
    latitude,
    longitude,
    count(*)                                        as observation_count,
    round(avg(temperature_c)::numeric, 2)           as avg_temperature_c,
    min(temperature_c)                              as min_temperature_c,
    max(temperature_c)                              as max_temperature_c,
    round(avg(windspeed_kmh)::numeric, 2)           as avg_windspeed_kmh,
    max(windspeed_kmh)                              as max_windspeed_kmh
from {{ ref('stg_weather') }}
group by 2, 3, 4
