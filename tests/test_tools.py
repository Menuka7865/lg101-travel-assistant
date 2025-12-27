import pytest
from src.tools.weather import get_weather
from src.tools.flights import search_flights
from src.tools.hotels import search_hotels
from src.tools.budget import calculate_trip_budget
# Note: we skip CITY_INFO integration test to avoid network calls if possible, or we test it if meaningful.

def test_calculate_trip_budget():
    model = calculate_trip_budget.invoke({"flights_cost": 500, "hotel_cost": 500, "duration_days": 5})
    # The tool returns a dict with 'breakdown' and 'tips'
    assert "breakdown" in model
    assert model["breakdown"]["total_trip_cost"] == 1500  # 500 + 500 + (100*5)
    
def test_search_flights_mock():
    # It returns a list of flights
    res = search_flights.invoke({"origin": "NYC", "destination": "LON", "departure_date": "2025-05-01"})
    assert isinstance(res, list)
    assert len(res) > 0
    assert "price" in res[0]

def test_search_hotels_mock():
    res = search_hotels.invoke({"destination": "Paris", "check_in": "2025-06-01", "check_out": "2025-06-05"})
    assert isinstance(res, list)
    assert len(res) > 0
    assert "name" in res[0]
