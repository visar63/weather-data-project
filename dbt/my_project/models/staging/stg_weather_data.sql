-- This model is responsible for staging the raw weather data 
-- by de-duplicating records based on the 'time' column and keeping the most recent record for each time. 
-- It also converts the 'inserted_at' timestamp to local time using the 'utc_offset' value.

{{ config(
    materialized='table',
    unique_key='id'
) }}

-- Common Table Expression (CTE) to read from the source table
with source as (
    select *
    from {{ source('dev', 'raw_weather_data') }}
),

-- CTE to de-duplicate records based on the 'time' column, keeping the most recent record for each time
de_dup as (
    select
        *,
        row_number() over (partition by time order by inserted_at desc) as row_num
    from source
)

-- Final selection of records, keeping only the most recent record for each time
select
    id,
    city,
    temperature,
    weather_description,
    wind_speed,
    time as weather_time_local,
    (inserted_at + (utc_offset || 'hours')::interval) as inserted_at_local
from de_dup
where row_num = 1