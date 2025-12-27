from langchain_core.tools import tool
import random

@tool
def search_hotels(destination: str, check_in: str, check_out: str, budget_per_night: int = None):
    """
    Search for hotels in a specific destination.
    
    Args:
        destination (str): City name or location.
        check_in (str): Check-in date YYYY-MM-DD.
        check_out (str): Check-out date YYYY-MM-DD.
        budget_per_night (int, optional): Maximum budget per night.
        
    Returns:
        list[dict]: A list of available hotel options.
    """
    # Mock data
    hotel_names = [f"{destination} Grand Hotel", f"The {destination} Inn", "Cozy Stay Suites", "Luxury Palace", "Backpacker Hostel"]
    amenities_list = ["Free WiFi", "Pool", "Gym", "Breakfast Included", "Spa"]
    
    results = []
    
    for name in hotel_names:
        price = random.randint(50, 500)
        
        # Filter by budget if provided
        if budget_per_night and price > budget_per_night:
            continue
            
        hotel = {
            "name": name,
            "price_per_night": price,
            "currency": "USD",
            "stars": random.randint(3, 5),
            "amenities": random.sample(amenities_list, k=3),
            "location_score": f"{random.randint(7, 10)}/10 from city center"
        }
        results.append(hotel)
        
    if not results:
        return f"No hotels found in {destination} under ${budget_per_night}."
        
    return results
