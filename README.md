# Weather Data Project

A data engineering project that fetches weather data from an API, stores it in PostgreSQL, transforms it with dbt, orchestrates workflows with Apache Airflow, and visualizes it with Apache Superset.

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           Weather Data Pipeline                         │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐    │
│  │ Weather  │────▶│ PostgreSQL│────▶│    dbt   │────▶│ Superset │    │
│  │   API    │     │  Database │     │ Transform│     │   BI     │    │
│  └──────────┘     └──────────┘     └──────────┘     └──────────┘    │
│                        │                   │                            │
│                        ▼                   ▼                            │
│                  ┌──────────┐     ┌──────────────┐                    │
│                  │  Airflow │     │  Transformed  │                    │
│                  │Scheduler │     │     Tables    │                    │
│                  └──────────┘     └──────────────┘                    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## Services

| Service | Port | Description |
|---------|------|-------------|
| **PostgreSQL** | 5000 | Primary database for all data |
| **Airflow** | 8000 | Workflow orchestration |
| **Superset** | 8088 | Data visualization & BI |
| **Redis** | 6379 | Cache for Airflow & Superset |
| **dbt** | - | Data transformation |

## Project Structure

```
weather-data-project/
├── airflow/
│   └── dags/
│       ├── dbt_orchestrator.py    # DAG that runs API + dbt
│       ├── orchestrator.py       # Weather data DAG
│       └── sample.py             # Sample DAG
├── api-request/
│   ├── api_request.py            # Fetches weather data from API
│   └── insert_records.py         # Inserts data into PostgreSQL
├── dbt/
│   └── my_project/
│       ├── models/
│       │   ├── staging/
│       │   │   └── stg_weather_data.sql    # Staging model
│       │   └── mart/
│       │       ├── daily_average.sql       # Daily avg temp
│       │       └── weather_report.sql      # Weather report
│       └── profiles.yml                    # dbt profile config
├── docker/
│   ├── docker-init.sh            # Superset init script
│   ├── docker-bootstrap.sh       # Superset bootstrap
│   ├── superset_config.py        # Superset configuration
│   └── .env                      # Environment variables
├── postgres/
│   ├── airflow_init.sql         # Airflow DB init
│   ├── superset_init.sql         # Superset DB init
│   └── data/                    # PostgreSQL data volume
└── docker-compose.yaml           # Docker Compose config
```

## Quick Start

### Prerequisites

- Docker
- Docker Compose

### Start All Services

```bash
cd weather-data-project
docker-compose up -d
```

### Check Status

```bash
docker-compose ps
```

## Accessing Services

| Service | URL | Credentials |
|---------|-----|-------------|
| **Airflow** | http://localhost:8000 | `admin` / `admin` |
| **Superset** | http://localhost:8088 | `admin` / `admin` |
| **PostgreSQL** | localhost:5000 | `db_user` / `db_password` |

> NOTE: copy `docker/.env.example` to `docker/.env` and provide secure values before deploying.

## Data Flow

### 1. Fetch Weather Data

The `api_request.py` fetches weather data from Weatherstack API:

```python
# api-request/api_request.py
api_key = "YOUR_API_KEY"
api_url = f"https://api.weatherstack.com/current?access_key={api_key}&query=Prishtina"
```

### 2. Insert into PostgreSQL

The `insert_records.py` creates the source table and inserts data:

```python
# api-request/insert_records.py
CREATE TABLE dev.raw_weather_data (
    id SERIAL PRIMARY KEY,
    city TEXT,
    temperature FLOAT,
    weather_description TEXT,
    wind_speed FLOAT,
    time TIMESTAMP,
    inserted_at TIMESTAMP DEFAULT NOW(),
    utc_offset TEXT
);
```

### 3. Transform with dbt

dbt transforms raw data into analytics-ready tables:

| Model | Description |
|-------|-------------|
| `stg_weather_data` | Deduplicates records, converts UTC to local time |
| `daily_average` | Calculates daily average temperature per city |
| `weather_report` | Creates weather summary report |

### 4. Orchestrate with Airflow

The DAG `weather_dbt_orchestrator` orchestrates the entire pipeline:

```python
# airflow/dags/dbt_orchestrator.py
@dag(dag_id='weather_dbt_orchestrator', schedule=timedelta(minutes=5))
def weather_orchestrator():
    task_insert_records = PythonOperator(...)
    task_transform_data = DockerOperator(...)  # Runs dbt
    task_insert_records >> task_transform_data
```

### 5. Visualize with Superset

Connect Superset to PostgreSQL to create dashboards:

1. Login to Superset (http://localhost:8088)
2. Go to **Data → Databases → + Database**
3. Configure connection:
   - **Database**: PostgreSQL
   - **Host**: db
   - **Port**: 5432
   - **Database Name**: db
   - **Username**: db_user
   - **Password**: db_password

## Running Individual Components

### Run API Only

```bash
docker-compose run --rm af python -c "
import sys
sys.path.append('/opt/airflow/api-request')
from insert_records import main
main()
"
```

### Run dbt Only

```bash
docker-compose run --rm dbt
```

### Trigger Airflow DAG

```bash
docker exec airflow_container airflow dags trigger weather_dbt_orchestrator
```

## Database Schema

### Source Table

```sql
dev.raw_weather_data
├── id              -- Primary key
├── city            -- City name
├── temperature     -- Temperature in Celsius
├── weather_description -- Weather condition
├── wind_speed      -- Wind speed in km/h
├── time            -- Observation time
├── inserted_at     -- Record insertion time
└── utc_offset      -- UTC offset for timezone
```

### Transformed Tables

```sql
dev.stg_weather_data      -- Deduplicated staging data
dev.daily_average         -- Daily average by city
dev.weather_report        -- Full weather report
```

## Environment Variables

Key configurations in `docker/.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_USER` | superset | PostgreSQL user |
| `DATABASE_PASSWORD` | superset | PostgreSQL password |
| `SUPERSET_SECRET_KEY` | TEST_NON_DEV_SECRET | Secret for sessions |
| `SUPERSET_LOAD_EXAMPLES` | yes | Load example datasets |

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs <service_name>

# Restart service
docker-compose restart <service_name>
```

### dbt Fails with "relation does not exist"

```bash
# Create source table manually
docker exec postgres_container psql -U db_user -d db -c "
CREATE SCHEMA IF NOT EXISTS dev;
CREATE TABLE dev.raw_weather_data (...);
"
```

### Superset Login Issues

```bash
# Recreate admin user
docker exec -it superset_app superset fab create-admin \
    --username admin \
    --firstname Admin \
    --lastname User \
    --email admin@superset.com \
    --password admin
```

### Out of Memory (OOM)

If containers are being killed, reduce memory usage:

```bash
# Stop Superset (memory intensive)
docker-compose stop superset

# Or reduce docker memory limit in Docker Desktop settings
```

## Stopping the Project

```bash
# Stop all containers
docker-compose down

# Remove volumes (deletes all data)
docker-compose down -v
```

## License

Apache License 2.0