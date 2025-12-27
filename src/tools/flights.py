from langchain_core.tools import tool
import random
from datetime import datetime, timedelta

@tool
def search_flights(origin: str, destination: str, departure_date: str, return_date: str = None):
    """
    Search for flights between origin and destination.
    
    Args:
        origin (str): IATA code or city name for origin.
        destination (str): IATA code or city name for destination.
        departure_date (str): Date in YYYY-MM-DD format.
        return_date (str, optional): Date in YYYY-MM-DD format.
        
    Returns:
        list[dict]: A list of available flight options.
    """
    # Mock data generation
    airlines = ["SkyHigh Air", "Oceanic Flights", "Global Wings", "Budget Flyer"]
    results = []
    
    # Generate 3-5 random flight options
    for _ in range(random.randint(3, 5)):
        base_price = random.randint(300, 1200)
        duration_hours = random.randint(2, 14)
        is_direct = random.choice([True, False])
        
        flight = {
            "airline": random.choice(airlines),
            "flight_number": f"{random.choice(['SK', 'OC', 'GW', 'BF'])}{random.randint(100, 999)}",
            "departure_time": "08:00 AM", # Simplified for mock
            "arrival_time": "04:00 PM",   # Simplified for mock
            "duration": f"{duration_hours}h 30m",
            "stops": "Non-stop" if is_direct else "1 stop (Layover)",
            "price": base_price,
            "currency": "USD"
        }
        results.append(flight)
        
    return results
