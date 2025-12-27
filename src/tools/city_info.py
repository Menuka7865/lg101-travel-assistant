from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_core.tools import tool

@tool
def get_city_info(city_name: str):
    """
    Get information about a specific city including attractions and general info.
    
    Args:
        city_name (str): Name of the city.
        
    Returns:
        str: Summary of the city information.
    """
    try:
        wiki = WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=2000))
        # Search for "Tourism in [City]" or just "[City]"
        # We try to be specific to get travel info
        result = wiki.run(city_name)
        return result
    except Exception as e:
        return f"Could not fetch information for {city_name}: {str(e)}"
