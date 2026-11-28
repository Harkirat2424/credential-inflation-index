"""
Phase 4: Firm × Quarter aggregation of CII.
"""
import pandas as pd
import numpy as np

from .config import CII_JOB_FILE, CII_FIRM_QUARTER_FILE


def aggregate_to_firm_quarter(df: pd.DataFrame = None) -> pd.DataFrame:
    """
    Aggregate job-level CII to firm × quarter level.
    
    Produces:
      - CII_mean:  average CII across all job ads for (firm, quarter)
      - CII_std:   standard deviation of CII (within-firm heterogeneity)
      - n_postings: number of job ads
      - E/S/D/B/X means: component-level averages
      - LogSalary: average log salary
    """
    if df is None:
        df = pd.read_csv(CII_JOB_FILE)
    
    print("=" * 60)
    print("PHASE 4: Firm × Quarter aggregation")
    print("=" * 60)
    
    # Ensure quarter exists
    if 'quarter' not in df.columns:
        df['quarter'] = pd.to_datetime(df['post_date']).dt.to_period('Q').astype(str)
    
    # Log salary
    df['log_salary'] = np.log(df['salary'].clip(lower=1))
    
    # Aggregate
    agg = df.groupby(['rc_id', 'company', 'quarter']).agg(
        CII_mean=('CII', 'mean'),
        CII_std=('CII', 'std'),
        CII_median=('CII', 'median'),
        n_postings=('CII', 'count'),
        E_mean=('E_raw', 'mean'),
        S_mean=('S_raw', 'mean'),
        D_mean=('D_raw', 'mean'),
        B_mean=('B_raw', 'mean'),
        X_mean=('X_raw', 'mean'),
        LogSalary_mean=('log_salary', 'mean'),
        seniority_mean=('seniority', 'mean'),
    ).reset_index()
    
    # Fill NaN std with 0 (firms with only 1 posting)
    agg['CII_std'] = agg['CII_std'].fillna(0)
    
    print(f"  Unique firms: {agg['rc_id'].nunique():,}")
    print(f"  Unique quarters: {agg['quarter'].nunique():,}")
    print(f"  Total firm-quarter observations: {len(agg):,}")
    print(f"\n  CII firm-quarter summary:")
    print(f"    mean={agg['CII_mean'].mean():.3f}, std={agg['CII_mean'].std():.3f}")
    print(f"    Median postings per firm-quarter: {agg['n_postings'].median():.0f}")
    
    agg.to_csv(CII_FIRM_QUARTER_FILE, index=False)
    print(f"\n  ✅ Saved: {CII_FIRM_QUARTER_FILE}")
    
    return agg

