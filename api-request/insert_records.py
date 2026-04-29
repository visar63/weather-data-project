import psycopg2
from api_request import mock_fetch_data, fetch_data

def connect_to_db():
    # Inside Docker (Airflow container), use 'db'. Locally, use 'localhost'
    import socket
    host = "db" if socket.gethostname() != "localhost" else "localhost"
    port = 5432
    
    print("Connecting to the PostgreSQL database...")
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname="db",
            user="db_user",
            password="db_password",
        )
        print("Connection successful!")
        return conn
    except psycopg2.Error as e:
        print(f"Error connecting to the database: {e}")
        raise

def create_table(conn):
    # Simulate creating a table
    print("Creating the weather_data table...")
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE SCHEMA IF NOT EXISTS dev;
                CREATE TABLE IF NOT EXISTS dev.raw_weather_data (
                    id SERIAL PRIMARY KEY,
                    city TEXT,
                    temperature FLOAT,
                    weather_description TEXT,
                    wind_speed FLOAT,
                    time TIMESTAMP,
                    inserted_at TIMESTAMP DEFAULT NOW(),
                    utc_offset TEXT
                );
            """)
            conn.commit()
            print("Table created successfully!")
    except psycopg2.Error as e:
        print(f"Error creating table: {e}")
        raise





def insert_data(conn, data):
    print("Inserting data into the database...")
    try:
        weather = data['current']
        location = data['location']
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO dev.raw_weather_data (city, temperature, weather_description, wind_speed, time, inserted_at, utc_offset)
                VALUES (%s, %s, %s, %s, %s, NOW(), %s);
            """, (
                location['name'],
                weather['temperature'],
                weather['weather_descriptions'][0],
                weather['wind_speed'],
                location['localtime'],
                location['utc_offset']
            ))
            conn.commit()
            print("Data inserted successfully!")
    except psycopg2.Error as e:
        print(f"Error inserting data: {e}")
        raise

def main():
    try:
        conn = connect_to_db()
        create_table(conn)
        data = fetch_data()
        insert_data(conn, data)
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()
            print("Database connection closed.")

# if __name__ == "__main__":
#     main()