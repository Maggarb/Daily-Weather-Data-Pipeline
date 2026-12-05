-- One row per month and location. Built from staging, not from daily_weather,
-- because an average of daily averages would be wrong when days have different row counts.
select
    md5(cast(date_trunc('month', observed_at)::date as text) || '|' || latitude::text || '|' || longitude::text)
                                                    as monthly_weather_key,
    date_trunc('month', observed_at)::date          as month_start,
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
