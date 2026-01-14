import requests
from datetime import datetime
import difflib

class HistoricalDataFetcher:
    def __init__(self):
        self.api_base = "https://api.llama.fi"
        # Known mappings to handle "Slug Mismatch"
        self.slug_mapping = {
            'gem': 'gem-aggregator',
            'genie': 'genie', 
            'sakura-exchange': 'sakura', # Hypothethical example, user mentioned fuzzy matching
            'x': 'x-token', # Example from user
             # Add more known mappings here
        }
    
    def _fuzzy_match_slug(self, target_name):
        """
        Attempts to find a matching slug by searching the full DefiLlama protocol list.
        """
        # 1. Check direct mapping
        if target_name.lower() in self.slug_mapping:
            return self.slug_mapping[target_name.lower()]
            
        print(f"Searching DefiLlama for '{target_name}'...")
        try:
            # Fetch all protocols (lightweight endpoint)
            response = requests.get(f"{self.api_base}/protocols")
            if response.status_code == 200:
                protocols = response.json()
                
                # Search for exact name match (case insensitive)
                for p in protocols:
                    if p.get('name', '').lower() == target_name.lower():
                        print(f"  Found match: {p.get('slug')}")
                        return p.get('slug')
                
                # Search for contains
                for p in protocols:
                    if target_name.lower() in p.get('name', '').lower():
                         print(f"  Found fuzzy match: {p.get('slug')}")
                         return p.get('slug')
        except Exception as e:
            print(f"Error searching protocols: {e}")
        
        # 2. Simple fallback
        return target_name.lower().replace(" ", "-")

    def get_tvl_on_date(self, slug, date_str):
        """
        Fetches TVL for a specific protocol on a specific date.
        
        Args:
            slug (str): The DefiLlama protocol slug (e.g., 'uniswap').
            date_str (str): Date in 'YYYY-MM-DD' format.
            
        Returns:
            float: TVL on that date, or None if not found/error.
        """
        # Resolve slug
        resolved_slug = self._fuzzy_match_slug(slug)
        
        # Correct endpoint is /protocol/{slug} not /tvl/{slug}
        url = f"{self.api_base}/protocol/{resolved_slug}"
        print(f"Fetching data for {resolved_slug} from {url}...")
        
        try:
            response = requests.get(url)
            if response.status_code != 200:
                print(f"Error fetching data: HTTP {response.status_code}")
                return None
                
            protocol_data = response.json()
            
            # The response has a 'tvl' array with historical data
            if 'tvl' not in protocol_data or not protocol_data['tvl']:
                print(f"No TVL data available for {resolved_slug}")
                return None
                
            data = protocol_data['tvl']  # This is the historical TVL array
        except Exception as e:
            print(f"API Request Failed: {e}")
            return None

        # Convert target date to Unix Timestamp
        try:
            dt_obj = datetime.strptime(date_str, "%Y-%m-%d")
            target_timestamp = int(dt_obj.timestamp())
        except ValueError:
             print("Invalid date format. Use YYYY-MM-DD")
             return None

        # Find closest TVL
        closest_tvl = 0
        min_diff = float('inf')
        found_data = False
        
        # Data structure is {date: timestamp, totalLiquidityUSD: value}
        for point in data:
            if isinstance(point, dict):
                ts = int(point.get('date', 0))
                tvl = point.get('totalLiquidityUSD', 0)
                
                diff = abs(ts - target_timestamp)
                
                if diff < min_diff:
                    min_diff = diff
                    closest_tvl = tvl
                    found_data = True

        if not found_data:
            return None

        # Warning logic
        if min_diff > (3 * 24 * 60 * 60):
            days_off = min_diff / 86400
            print(f"Warning: Closest data point for {slug} is {days_off:.1f} days away from {date_str}.")

        return closest_tvl

# Simple test block
if __name__ == "__main__":
    fetcher = HistoricalDataFetcher()
    # Test with Uniswap
    val = fetcher.get_tvl_on_date("uniswap", "2022-01-01")
    print(f"Uniswap TVL on 2022-01-01: {val}")
