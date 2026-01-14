import pandas as pd
import numpy as np

class Analytics:
    def __init__(self):
        pass

    def generate_sensitivity_matrix(self, base_multiple, target_tvl, premium_range=0.2, steps=5):
        """
        Generates a 2D matrix of valuations based on varying Multiples and Market Premiums.
        """
        # Create ranges
        # Multiples: +/- 20% from base, in 'steps' increments
        min_mult = base_multiple * (1 - 0.2)
        max_mult = base_multiple * (1 + 0.2)
        multiples = np.linspace(min_mult, max_mult, steps)
        
        # Premiums: +/- range (e.g. -20% to +20%)
        # multi_prem = 1 + premium
        min_prem = -premium_range
        max_prem = premium_range
        premiums = np.linspace(min_prem, max_prem, steps)
        
        matrix = []
        for p in premiums:
            row = []
            for m in multiples:
                # Valuation = TVL * Multiple * (1 + Premium)
                val = target_tvl * m * (1 + p)
                row.append(val)
            matrix.append(row)
            
        # Create DataFrame for display - use actual multiple values with more precision to ensure uniqueness
        cols = [f"Multiple: {m:.4f}x" for m in multiples]
        index = [f"Premium: {p*100:+.1f}%" for p in premiums]
        
        df = pd.DataFrame(matrix, columns=cols, index=index)
        return df

    def get_football_field_data(self, target_tvl, sector_median, comps_df):
        """
        Generates High/Low/Mean/Median valuation ranges for the Football Field chart.
        """
        # 1. Sector Median logic (Base)
        base_val = target_tvl * sector_median
        
        # 2. Comps Range (User selected comps)
        if not comps_df.empty:
            min_mult = comps_df['P_TVL_Multiple'].min()
            max_mult = comps_df['P_TVL_Multiple'].max()
            mean_mult = comps_df['P_TVL_Multiple'].mean()
            
            comps_low = target_tvl * min_mult
            comps_high = target_tvl * max_mult
            comps_mean = target_tvl * mean_mult
        else:
            comps_low = comps_high = comps_mean = base_val

        # 3. Recent Deals ( Last 12 months? or just top 3 recent)
        # Simple logic: assume "Recent Deals" is another methodology
        # For demo, we might simulated a "Precedent Transactions" range vs "Public Comps" (if we had public data)
        # We will use the 25th and 75th percentile of the Comps as "Consultant Range"
        
        q1_mult = comps_df['P_TVL_Multiple'].quantile(0.25)
        q3_mult = comps_df['P_TVL_Multiple'].quantile(0.75)
        
        range_low = target_tvl * q1_mult
        range_high = target_tvl * q3_mult
        
        return {
            "Sector Median": [base_val * 0.9, base_val * 1.1], # Tight range around median
            "Comps Range (Min/Max)": [comps_low, comps_high],
            "Interquartile Range (25th-75th)": [range_low, range_high]
        }
