from langchain_core.tools import tool

@tool
def calculate_trip_budget(flights_cost: float, hotel_cost: float, duration_days: int, daily_spending: float = 100.0):
    """
    Calculate the total budget for a trip.
    
    Args:
        flights_cost (float): Total cost of flights.
        hotel_cost (float): Total cost of accommodation.
        duration_days (int): Number of days for the trip.
        daily_spending (float, optional): Estimated daily spending on food/activities. Defaults to 100.0.
        
    Returns:
        dict: A breakdown of the total estimated cost.
    """
    total_daily_spending = daily_spending * duration_days
    total_cost = flights_cost + hotel_cost + total_daily_spending
    
    breakdown = {
        "flight_cost": flights_cost,
        "accommodation_cost": hotel_cost,
        "estimated_daily_expenses": total_daily_spending,
        "total_trip_cost": total_cost,
        "currency": "USD"
    }
    
    # Add simple money-saving tips
    tips = []
    if total_cost > 3000:
        tips.append("Consider booking flights mid-week to save money.")
        tips.append("Look for hotels slightly further from the city center.")
    elif daily_spending > 200:
        tips.append("Your daily spending estimate is high. Consider using public transport.")
        
    return {"breakdown": breakdown, "tips": tips}
