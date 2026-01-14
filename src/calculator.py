import pandas as pd
from src.fetcher import HistoricalDataFetcher
from concurrent.futures import ThreadPoolExecutor, as_completed

class MultipleCalculator:
    def __init__(self, deals_csv_path):
        self.deals_csv_path = deals_csv_path
        self.df = pd.read_csv(deals_csv_path)
        self.fetcher = HistoricalDataFetcher()
        self.cached_results = None

    def calculate_multiples(self):
        """
        Iterates through the deals DataFrame, fetches historical TVL concurrently,
        and calculates the Price/TVL multiple.
        Returns the updated DataFrame.
        """
        print("Starting valuation calculations (using concurrent requests)...")
        
        calculated_tvls = [None] * len(self.df)
        multiples = [None] * len(self.df)
        
        def fetch_deal_tvl(index_row_tuple):
            """Helper function to fetch TVL for a single deal"""
            index, row = index_row_tuple
            target = row['Target_Name']
            slug = row['DefiLlama_Slug']
            deal_date = row['Date']
            price = row['Deal_Price_USD']
            
            print(f"Processing {target} ({deal_date})...")
            tvl = self.fetcher.get_tvl_on_date(slug, deal_date)
            
            if tvl and tvl > 0:
                multiple = price / tvl
                return index, tvl, multiple
            else:
                print(f"  Warning: No valid TVL found for {target}")
                return index, None, None
        
        # Use ThreadPoolExecutor for concurrent API calls
        with ThreadPoolExecutor(max_workers=5) as executor:
            # Submit all tasks
            futures = {executor.submit(fetch_deal_tvl, item): item for item in self.df.iterrows()}
            
            # Collect results as they complete
            for future in as_completed(futures):
                index, tvl, multiple = future.result()
                calculated_tvls[index] = tvl
                multiples[index] = multiple

        self.df['TvL_at_Deal'] = calculated_tvls
        self.df['P_TVL_Multiple'] = multiples
        
        # Cache for later use
        self.cached_results = self.df
        return self.df

    def get_sector_stats(self, sector):
        """
        Returns stats (median, count) for a specific sector.
        """
        if self.cached_results is None:
            self.calculate_multiples()
            
        sector_df = self.df[self.df['Sector'] == sector]
        if sector_df.empty:
            return None
            
        median_multiple = sector_df['P_TVL_Multiple'].median()
        count = len(sector_df)
        
        return {
            'sector': sector,
            'median_multiple': median_multiple,
            'deal_count': count,
            'deals': sector_df
        }

if __name__ == "__main__":
    # Test
    calc = MultipleCalculator("data/deals_database.csv")
    df = calc.calculate_multiples()
    print("\nCalculated Data:")
    print(df[['Target_Name', 'Deal_Price_USD', 'TvL_at_Deal', 'P_TVL_Multiple']])
