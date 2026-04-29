import requests

api_key = "96834df1a376f5bd931553bfd1ceabcb"
api_url = f"https://api.weatherstack.com/current?access_key={api_key}&query=Prishtina"

def fetch_data():
    print("Fetching data from the Weatherstack API...")
    try:
        response = requests.get(api_url)
        response.raise_for_status()  # Check if the request was successful
        print("API response received successfully.")
        return response.json()  # Return the JSON data
    except requests.exceptions.RequestException as e:
        print(f"An error occurred: {e}")

def mock_fetch_data():
    print("Mock fetching data...")
    return {'request': {'type': 'City', 'query': 'New York, United States of America', 'language': 'en', 'unit': 'm'}, 'location': {'name': 'New York', 'country': 'United States of America', 'region': 'New York', 'lat': '40.714', 'lon': '-74.006', 'timezone_id': 'America/New_York', 'localtime': '2026-04-23 19:31', 'localtime_epoch': 1776972660, 'utc_offset': '-4.0'}, 'current': {'observation_time': '11:31 PM', 'temperature': 22, 'weather_code': 113, 'weather_icons': ['https://cdn.worldweatheronline.com/images/wsymbols01_png_64/wsymbol_0001_sunny.png'], 'weather_descriptions': ['Sunny'], 'astro': {'sunrise': '06:05 AM', 'sunset': '07:44 PM', 'moonrise': '11:22 AM', 'moonset': '02:03 AM', 'moon_phase': 'Waxing Crescent', 'moon_illumination': 38}, 'air_quality': {'co': '187.85', 'no2': '25.75', 'o3': '58', 'so2': '4.35', 'pm2_5': '7.35', 'pm10': '8.85', 'us-epa-index': '1', 'gb-defra-index': '1'}, 'wind_speed': 18, 'wind_degree': 340, 'wind_dir': 'NNW', 'pressure': 1011, 'precip': 0, 'humidity': 23, 'cloudcover': 0, 'feelslike': 22, 'uv_index': 0, 'visibility': 16, 'is_day': 'yes'}}

# if __name__ == "__main__":
#     # fetch_data()
#     mock_fetch_data()