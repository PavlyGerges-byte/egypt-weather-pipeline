with source as (
    select * from {{ source('raw', 'weather_daily') }}
),

deduped as (
    select
        *,
        row_number() over (
            partition by city, weather_date
            order by weather_date desc
        ) as row_num
    from source
)

select
    cast(city as varchar) as city,
    cast(weather_date as date) as weather_date,
    cast(temp_max as double) as temp_max,
    cast(temp_min as double) as temp_min,
    cast(temp_mean as double) as temp_mean,
    cast(precipitation_sum as double) as precipitation_sum,
    cast(wind_speed_max as double) as wind_speed_max
from deduped
where row_num = 1
