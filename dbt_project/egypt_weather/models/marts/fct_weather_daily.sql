{{ config(materialized='table') }}

select
    city,
    weather_date,
    temp_max,
    temp_min,
    temp_mean,
    round(temp_max - temp_min, 2) as temp_range,
    precipitation_sum,
    wind_speed_max,
    case
        when temp_max >= 40 then 'extreme_heat'
        when temp_max >= 30 then 'warm'
        when temp_max >= 20 then 'mild'
        else 'cool'
    end as heat_category
from {{ ref('stg_weather') }}
