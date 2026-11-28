"""
Phase 2 & 3: Within-role Z-score standardization and CII computation.
"""
import pandas as pd
import numpy as np

from .config import MIN_GROUP_SIZE, WINSORIZE_LIMIT, CII_JOB_FILE


COMPONENTS = ['E_raw', 'S_raw', 'D_raw', 'B_raw', 'X_raw']
Z_COMPONENTS = ['Z_E', 'Z_S', 'Z_D', 'Z_B', 'Z_X']


def standardize_within_role(df: pd.DataFrame) -> pd.DataFrame:
    """
    Z-score each CII component within role groups.
    
    Grouping: onet_code (primary) → mapped_role (fallback if group < MIN_GROUP_SIZE)
    Winsorizes at ±WINSORIZE_LIMIT.
    """
    print("=" * 60)
    print("PHASE 2: Within-role Z-score standardization")
    print("=" * 60)
    
    df = df.copy()
    
    # ── Determine grouping key ──────────────────────────────────────
    # Count group sizes for onet_code
    onet_counts = df.groupby('onet_code').size()
    small_onet = set(onet_counts[onet_counts < MIN_GROUP_SIZE].index)
    
    # For small onet groups, use mapped_role instead
    df['z_group'] = df['onet_code']
    mask_small = df['onet_code'].isin(small_onet) | df['onet_code'].isna()
    df.loc[mask_small, 'z_group'] = 'role_' + df.loc[mask_small, 'mapped_role'].fillna('Unknown')
    
    n_groups = df['z_group'].nunique()
    print(f"  Z-score groups: {n_groups:,}")
    print(f"  Groups using onet_code: {(~mask_small).sum():,} JDs")
    print(f"  Groups using mapped_role fallback: {mask_small.sum():,} JDs")
    
    # ── Impute missing D_raw ────────────────────────────────────────
    # For JDs where no skill had a known difficulty, impute with group median
    d_missing = df['D_raw'].isna().sum()
    if d_missing > 0:
        print(f"  Imputing {d_missing:,} missing D_raw values with group median...")
        df['D_raw'] = df.groupby('z_group')['D_raw'].transform(
            lambda x: x.fillna(x.median())
        )
        # If still missing (entire group has no difficulty), use global median
        global_d_median = df['D_raw'].median()
        df['D_raw'] = df['D_raw'].fillna(global_d_median)
    
    # ── Z-score within groups ───────────────────────────────────────
    for raw, z in zip(COMPONENTS, Z_COMPONENTS):
        df[z] = df.groupby('z_group')[raw].transform(
            lambda x: (x - x.mean()) / x.std() if x.std() > 0 else 0
        )
        # Winsorize
        df[z] = df[z].clip(-WINSORIZE_LIMIT, WINSORIZE_LIMIT)
    
    print("\n  Z-score summary (after winsorization):")
    for z in Z_COMPONENTS:
        vals = df[z]
        print(f"    {z}: mean={vals.mean():.3f}, std={vals.std():.3f}, "
              f"min={vals.min():.2f}, max={vals.max():.2f}")
    
    return df


def compute_cii(df: pd.DataFrame) -> pd.DataFrame:
    """
    Phase 3: Compute job-level CII as equal-weight average of Z-scores.
    Also computes PCA-based CII for robustness comparison.
    """
    print("\n" + "=" * 60)
    print("PHASE 3: Job-level CII computation")
    print("=" * 60)
    
    df = df.copy()
    
    # ── Equal-weight CII ────────────────────────────────────────────
    df['CII'] = df[Z_COMPONENTS].mean(axis=1)
    
    print(f"\n  CII (equal-weight) summary:")
    print(f"    mean={df['CII'].mean():.3f}, std={df['CII'].std():.3f}")
    print(f"    min={df['CII'].min():.3f}, max={df['CII'].max():.3f}")
    print(f"    p10={df['CII'].quantile(0.10):.3f}, p50={df['CII'].quantile(0.50):.3f}, "
          f"p90={df['CII'].quantile(0.90):.3f}")
    
    # ── PCA-based CII (robustness) ──────────────────────────────────
    try:
        z_data = df[Z_COMPONENTS].dropna().values
        z_centered = z_data - z_data.mean(axis=0)
        u, s, vt = np.linalg.svd(z_centered, full_matrices=False)
        loadings = vt[0]
        # Align sign so majority loadings are positive
        if np.sum(loadings < 0) > np.sum(loadings > 0):
            loadings = -loadings
        explained = (s[0]**2) / np.sum(s**2)
        
        print(f"\n  PCA robustness check:")
        print(f"    PC1 explained variance: {explained:.1%}")
        print(f"    PC1 loadings:")
        for z, w in zip(Z_COMPONENTS, loadings):
            print(f"      {z}: {w:.3f}")
        
        # PCA-weighted CII
        weights = np.abs(loadings) / np.abs(loadings).sum()
        df['CII_pca'] = (df[Z_COMPONENTS] * weights).sum(axis=1)
        
        # Correlation between equal-weight and PCA
        corr = df[['CII', 'CII_pca']].corr().iloc[0, 1]
        print(f"\n    Correlation (equal-weight vs PCA): r = {corr:.3f}")
        if corr > 0.9:
            print(f"    ✅ High correlation — equal weights are empirically validated")
        else:
            print(f"    ⚠️  Moderate correlation — consider using PCA weights")
    except Exception as e:
        print(f"  ⚠️  PCA calculation failed: {e}")
    
    # ── Save ────────────────────────────────────────────────────────
    df.to_csv(CII_JOB_FILE, index=False)
    print(f"\n  ✅ Saved job-level CII: {CII_JOB_FILE}")
    
    return df


if __name__ == "__main__":
    df = pd.read_csv(CII_JOB_FILE)
    print(df[['CII']].describe())

