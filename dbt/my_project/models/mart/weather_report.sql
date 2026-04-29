-- This model is responsible for creating the final weather report by selecting all records from the staging model 'stg_weather_data'. 
-- It is materialized as a table and uses 'id' as the unique key.

{{ config(
    materialized='table',
    unique_key='id'
) }}

-- Select all records from the staging model 'stg_weather_data' to create the final weather report
select
    city,
    temperature,
    weather_description,
    wind_speed,
    weather_time_local
from {{ ref('stg_weather_data') }}