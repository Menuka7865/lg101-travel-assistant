import openmeteo_requests
import requests_cache
import pandas as pd
from retry_requests import retry
from langchain_core.tools import tool
from datetime import datetime

# Setup the Open-Meteo API client with cache and retry on error
cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)

@tool
def get_weather(location: str):
    """
    Get the 7-day weather forecast for a specific location.
    
    Args:
        location (str): The name of the city/location (e.g., "Paris", "New York").
        
    Returns:
        str: A summary of the 7-day forecast including temperature ranges and precipitation chances.
    """
    # First, get lat/long for the city (using a simple geocoding approach or hardcoded/mock for simplicity if needed, 
    # but Open-Meteo works with lat/long. Let's use a quick lookup or just rely on the LLM to provide lat/long if we want to follow strict tool use,
    # OR simpler: use the geocoding API from open-meteo).
    # For robustnes, let's just use the Geocoding API included in open-meteo docs usually, OR just ask the model to provide lat/long. 
    # To keep it simple for the user, I'll add a simple geocoding helper here using Open-Meteo Geocoding API.
    
    # helper to get lat lon
    try:
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        params = {"name": location, "count": 1, "language": "en", "format": "json"}
        res = getattr(requests_cache.CachedSession('.cache', expire_after=3600), 'get')(geo_url, params=params).json() # Use direct requests if client doesn't support geocoding directly easily
        # Wait, using requests directly for geocoding to keep it simple
        import requests
        res = requests.get(geo_url, params=params).json()
        
        if not res.get("results"):
            return f"Could not find coordinates for {location}."
            
        lat = res["results"][0]["latitude"]
        lon = res["results"][0]["longitude"]
    except Exception as e:
        return f"Error finding location {location}: {str(e)}"

    # Now get weather
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": ["weather_code", "temperature_2m_max", "temperature_2m_min", "precipitation_probability_max"],
        "timezone": "auto"
    }
    
    try:
        responses = openmeteo.weather_api(url, params=params)
        response = responses[0]
        
        daily = response.Daily()
        daily_weather_code = daily.Variables(0).ValuesAsNumpy()
        daily_temp_max = daily.Variables(1).ValuesAsNumpy()
        daily_temp_min = daily.Variables(2).ValuesAsNumpy()
        daily_precip_prob = daily.Variables(3).ValuesAsNumpy()
        
        # Simple WMO code map
        wmo_codes = {
            0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
            45: "Fog", 48: "Depositing rime fog",
            51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
            61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
            71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
            95: "Thunderstorm", 96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail"
        }

        forecast_summary = [f"Weather Forecast for {location} (next 7 days):"]
        
        # Determine best time to visit and advisories
        best_days = []
        advisories = []
        
        start_date = pd.to_datetime(daily.Time(), unit="s", origin="unix")
        
        for i in range(len(daily_weather_code)):
            date_str = (start_date + pd.Timedelta(days=i)).strftime("%Y-%m-%d")
            code = int(daily_weather_code[i])
            desc = wmo_codes.get(code, "Unknown")
            max_t = round(daily_temp_max[i], 1)
            min_t = round(daily_temp_min[i], 1)
            precip = int(daily_precip_prob[i])
            
            line = f"- {date_str}: {desc}, High: {max_t}°C, Low: {min_t}°C, Rain Prob: {precip}%"
            forecast_summary.append(line)
            
            if precip < 20 and code <= 3:
                best_days.append(date_str)
            if code >= 95 or precip > 80:
                advisories.append(f"WARNING: Severe weather ({desc}) expected on {date_str}.")

        if best_days:
            forecast_summary.append(f"\n🌞 Best days to visit: {', '.join(best_days)}")
        else:
            forecast_summary.append("\n🌧️ No ideal weather days found in this forecast window.")
            
        if advisories:
            forecast_summary.append("\n⚠️ TRAVEL ADVISORIES:\n" + "\n".join(advisories))
            
        return "\n".join(forecast_summary)

    except Exception as e:
        return f"Error fetching weather data: {str(e)}"
