import pandas as pd
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "NILWarehouseandTraining", "Code", "nil_warehouse.db")

def estimate_nil_dollars(swv_df):
    """Maps SWV scores to estimated NIL dollar valuations using exponential bands."""
    
    def calculate_valuation(swv_score):
        if swv_score >= 95:
            # $1M to $3M Elite Band
            base = 1000000
            scale = (swv_score - 95) / 4.0
            return base + (scale * 2000000)
        elif swv_score >= 85:
            # $250k to $1M High Major Starter Band
            base = 250000
            scale = (swv_score - 85) / 9.0
            return base + (scale * 750000)
        elif swv_score >= 70:
            # $50k to $250k Key Contributor Band
            base = 50000
            scale = (swv_score - 70) / 14.0
            return base + (scale * 200000)
        elif swv_score >= 50:
            # $10k to $50k Developmental/Bench Band
            base = 10000
            scale = (swv_score - 50) / 19.0
            return base + (scale * 40000)
        else:
            # $0 to $10k Low Major Band
            scale = swv_score / 49.0
            return scale * 10000
            
    # Apply calculation
    swv_df['nil_valuation'] = swv_df['swv'].apply(calculate_valuation)
    
    # Create the formatted string version for the React Dashboard
    def format_money(val):
        if val >= 1000000:
            return f"${val/1000000:.1f}M"
        if val >= 1000:
            return f"${val/1000:.0f}k"
        return f"${val:.0f}"
        
    swv_df['nil_formatted'] = swv_df['nil_valuation'].apply(format_money)
    
    return swv_df
