-- Singular test: returns the rows that break the rule. The test passes when no rows come back.
select *
from {{ ref('stg_weather') }}
where temperature_c not between -90 and 60
   or windspeed_kmh < 0
