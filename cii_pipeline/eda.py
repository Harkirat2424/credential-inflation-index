"""
Phase 5: EDA — distributions, trends, and weighting comparison charts.
All Thursday deliverables.
"""
import json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from .config import CHARTS_DIR, CII_JOB_FILE


plt.rcParams.update({
    'figure.figsize': (12, 7),
    'font.size': 12,
    'axes.titlesize': 14,
    'axes.labelsize': 12,
    'figure.dpi': 150,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.2,
})

COMPONENT_LABELS = {
    'E_raw': 'Education (E)',
    'S_raw': 'Skill Intensity (S)',
    'D_raw': 'Skill Difficulty (D)',
    'B_raw': 'Skill Breadth (B)',
    'X_raw': 'Experience (X)',
}

Z_LABELS = {
    'Z_E': 'Education (E)',
    'Z_S': 'Skill Intensity (S)',
    'Z_D': 'Skill Difficulty (D)',
    'Z_B': 'Skill Breadth (B)',
    'Z_X': 'Experience (X)',
}


def generate_all_charts(df: pd.DataFrame = None):
    """Generate all Thursday deliverable charts."""
    if df is None:
        df = pd.read_csv(CII_JOB_FILE)
        # Parse skill lists
        for col in ['skills_required', 'skills_preferred']:
            if col in df.columns:
                df[col] = df[col].apply(
                    lambda x: json.loads(x) if isinstance(x, str) and x.startswith('[') else []
                )
    
    print("=" * 60)
    print("PHASE 5: Generating charts")
    print("=" * 60)
    
    chart_1_raw_distributions(df)
    chart_2_distributions_by_seniority(df)
    chart_3_features_over_time(df)
    chart_4_cii_distribution(df)
    chart_5_cii_by_company(df)
    chart_6_cii_by_seniority(df)
    chart_7_component_correlations(df)
    chart_8_weighting_comparison(df)
    chart_9_summary_stats_table(df)
    
    print(f"\n✅ All charts saved to {CHARTS_DIR}/")


def chart_1_raw_distributions(df):
    """Histograms of each raw CII component."""
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    axes = axes.flatten()
    
    for idx, (col, label) in enumerate(COMPONENT_LABELS.items()):
        ax = axes[idx]
        data = df[col].dropna()
        ax.hist(data, bins=30, color='#3366CC', edgecolor='white', alpha=0.8)
        ax.axvline(data.mean(), color='red', linestyle='--', label=f'Mean: {data.mean():.2f}')
        ax.axvline(data.median(), color='orange', linestyle='--', label=f'Median: {data.median():.2f}')
        ax.set_title(label)
        ax.set_xlabel('Score')
        ax.set_ylabel('Count')
        ax.legend(fontsize=9)
    
    axes[5].set_visible(False)  # hide extra subplot
    fig.suptitle('Distribution of Raw CII Components', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / '01_raw_distributions.png')
    plt.close()
    print("  ✓ 01_raw_distributions.png")


def chart_2_distributions_by_seniority(df):
    """Box plots of each component by seniority level."""
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    axes = axes.flatten()
    
    for idx, (col, label) in enumerate(COMPONENT_LABELS.items()):
        ax = axes[idx]
        data = df[['seniority', col]].dropna()
        sns.boxplot(data=data, x='seniority', y=col, ax=ax, palette='viridis')
        ax.set_title(label)
        ax.set_xlabel('Seniority Level')
        ax.set_ylabel('Score')
    
    axes[5].set_visible(False)
    fig.suptitle('CII Components by Seniority Level', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / '02_by_seniority.png')
    plt.close()
    print("  ✓ 02_by_seniority.png")


def chart_3_features_over_time(df):
    """Line charts showing how each feature changes 2020–2026."""
    df_time = df.copy()
    df_time['year'] = df_time['year'].astype(int)
    
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    axes = axes.flatten()
    
    for idx, (col, label) in enumerate(COMPONENT_LABELS.items()):
        ax = axes[idx]
        yearly = df_time.groupby('year')[col].agg(['mean', 'std']).dropna()
        ax.plot(yearly.index, yearly['mean'], 'o-', color='#3366CC', linewidth=2)
        ax.fill_between(
            yearly.index,
            yearly['mean'] - yearly['std'],
            yearly['mean'] + yearly['std'],
            alpha=0.2, color='#3366CC'
        )
        ax.set_title(label)
        ax.set_xlabel('Year')
        ax.set_ylabel('Mean Score')
        ax.grid(True, alpha=0.3)
    
    axes[5].set_visible(False)
    fig.suptitle('CII Components Over Time (2020–2026)', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / '03_features_over_time.png')
    plt.close()
    print("  ✓ 03_features_over_time.png")


def chart_4_cii_distribution(df):
    """Distribution of job-level CII."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Histogram
    ax1.hist(df['CII'].dropna(), bins=50, color='#3366CC', edgecolor='white', alpha=0.8)
    ax1.axvline(df['CII'].mean(), color='red', linestyle='--', label=f'Mean: {df["CII"].mean():.3f}')
    ax1.axvline(df['CII'].median(), color='orange', linestyle='--', label=f'Median: {df["CII"].median():.3f}')
    ax1.set_title('Distribution of Job-Level CII')
    ax1.set_xlabel('CII Score')
    ax1.set_ylabel('Count')
    ax1.legend()
    
    # Density by seniority using pure numpy
    for sen in sorted(df['seniority'].unique()):
        subset = df[df['seniority'] == sen]['CII'].dropna()
        if len(subset) > 10:
            counts, bins = np.histogram(subset, bins=30, density=True)
            bin_centers = (bins[:-1] + bins[1:]) / 2
            ax2.plot(bin_centers, counts, label=f'Seniority {int(sen)}', alpha=0.8, linewidth=2)
    ax2.set_title('CII Distribution by Seniority (Density)')
    ax2.set_xlabel('CII Score')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / '04_cii_distribution.png')
    plt.close()
    print("  ✓ 04_cii_distribution.png")


def chart_5_cii_by_company(df):
    """Top and bottom 20 companies by mean CII."""
    co_cii = df.groupby('company').agg(
        CII_mean=('CII', 'mean'),
        n_postings=('CII', 'count')
    ).reset_index()
    
    # Only companies with enough data
    co_cii = co_cii[co_cii['n_postings'] >= 10]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8))
    
    # Top 20
    top20 = co_cii.nlargest(20, 'CII_mean')
    ax1.barh(range(len(top20)), top20['CII_mean'], color='#CC3333')
    ax1.set_yticks(range(len(top20)))
    ax1.set_yticklabels([c[:30] for c in top20['company']], fontsize=9)
    ax1.set_xlabel('Mean CII')
    ax1.set_title('Top 20 Companies by CII')
    ax1.invert_yaxis()
    
    # Bottom 20
    bot20 = co_cii.nsmallest(20, 'CII_mean')
    ax2.barh(range(len(bot20)), bot20['CII_mean'], color='#33CC66')
    ax2.set_yticks(range(len(bot20)))
    ax2.set_yticklabels([c[:30] for c in bot20['company']], fontsize=9)
    ax2.set_xlabel('Mean CII')
    ax2.set_title('Bottom 20 Companies by CII')
    ax2.invert_yaxis()
    
    plt.suptitle('Companies Ranked by Credential Intensity Index', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / '05_cii_by_company.png')
    plt.close()
    print("  ✓ 05_cii_by_company.png")


def chart_6_cii_by_seniority(df):
    """Mean CII over time, broken down by seniority."""
    fig, ax = plt.subplots(figsize=(12, 7))
    
    df_time = df.copy()
    df_time['year'] = df_time['year'].astype(int)
    
    for sen in sorted(df_time['seniority'].unique()):
        subset = df_time[df_time['seniority'] == sen]
        yearly = subset.groupby('year')['CII'].mean()
        if len(yearly) >= 2:
            ax.plot(yearly.index, yearly.values, 'o-', label=f'Seniority {int(sen)}', linewidth=2)
    
    ax.set_xlabel('Year')
    ax.set_ylabel('Mean CII')
    ax.set_title('CII Over Time by Seniority Level')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / '06_cii_over_time_by_seniority.png')
    plt.close()
    print("  ✓ 06_cii_over_time_by_seniority.png")


def chart_7_component_correlations(df):
    """Correlation matrix of the 5 raw components."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Raw correlations
    raw_cols = list(COMPONENT_LABELS.keys())
    raw_labels = list(COMPONENT_LABELS.values())
    corr_raw = df[raw_cols].corr()
    corr_raw.index = raw_labels
    corr_raw.columns = raw_labels
    sns.heatmap(corr_raw, annot=True, fmt='.2f', cmap='RdBu_r', center=0,
                ax=ax1, vmin=-1, vmax=1, square=True)
    ax1.set_title('Correlation: Raw Components')
    
    # Z-score correlations
    z_cols = list(Z_LABELS.keys())
    z_labels = list(Z_LABELS.values())
    corr_z = df[z_cols].corr()
    corr_z.index = z_labels
    corr_z.columns = z_labels
    sns.heatmap(corr_z, annot=True, fmt='.2f', cmap='RdBu_r', center=0,
                ax=ax2, vmin=-1, vmax=1, square=True)
    ax2.set_title('Correlation: Z-Scored Components')
    
    plt.suptitle('CII Component Correlations', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / '07_component_correlations.png')
    plt.close()
    print("  ✓ 07_component_correlations.png")


def chart_8_weighting_comparison(df):
    """Scatter: equal-weight CII vs PCA CII."""
    if 'CII_pca' not in df.columns:
        print("  ⚠️  Skipping weighting comparison (no PCA column)")
        return
    
    fig, ax = plt.subplots(figsize=(8, 8))
    
    ax.scatter(df['CII'], df['CII_pca'], alpha=0.2, s=5, color='#3366CC')
    
    # 45-degree line
    lims = [min(df['CII'].min(), df['CII_pca'].min()),
            max(df['CII'].max(), df['CII_pca'].max())]
    ax.plot(lims, lims, 'r--', alpha=0.5, label='45° line')
    
    corr = df[['CII', 'CII_pca']].corr().iloc[0, 1]
    ax.set_xlabel('CII (Equal Weights)')
    ax.set_ylabel('CII (PCA Weights)')
    ax.set_title(f'Equal-Weight vs PCA CII (r = {corr:.3f})')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / '08_weighting_comparison.png')
    plt.close()
    print("  ✓ 08_weighting_comparison.png")


def chart_9_summary_stats_table(df):
    """Create a formatted summary statistics table image."""
    raw_cols = list(COMPONENT_LABELS.keys())
    labels = list(COMPONENT_LABELS.values())
    
    stats_data = []
    for col, label in zip(raw_cols, labels):
        vals = df[col].dropna()
        stats_data.append({
            'Component': label,
            'N': f'{len(vals):,}',
            'Mean': f'{vals.mean():.2f}',
            'Std': f'{vals.std():.2f}',
            'Min': f'{vals.min():.1f}',
            'P25': f'{vals.quantile(0.25):.2f}',
            'Median': f'{vals.median():.2f}',
            'P75': f'{vals.quantile(0.75):.2f}',
            'Max': f'{vals.max():.1f}',
        })
    
    # Add CII
    cii_vals = df['CII'].dropna()
    stats_data.append({
        'Component': 'CII (composite)',
        'N': f'{len(cii_vals):,}',
        'Mean': f'{cii_vals.mean():.3f}',
        'Std': f'{cii_vals.std():.3f}',
        'Min': f'{cii_vals.min():.3f}',
        'P25': f'{cii_vals.quantile(0.25):.3f}',
        'Median': f'{cii_vals.median():.3f}',
        'P75': f'{cii_vals.quantile(0.75):.3f}',
        'Max': f'{cii_vals.max():.3f}',
    })
    
    stats_df = pd.DataFrame(stats_data)
    
    # Save as CSV too
    stats_df.to_csv(CHARTS_DIR / '09_summary_stats.csv', index=False)
    
    # Render as image
    fig, ax = plt.subplots(figsize=(14, 4))
    ax.axis('off')
    table = ax.table(
        cellText=stats_df.values,
        colLabels=stats_df.columns,
        cellLoc='center',
        loc='center'
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.2, 1.5)
    
    # Style header
    for j in range(len(stats_df.columns)):
        table[0, j].set_facecolor('#3366CC')
        table[0, j].set_text_props(color='white', fontweight='bold')
    
    plt.title('Summary Statistics: CII Components', fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / '09_summary_stats.png')
    plt.close()
    print("  ✓ 09_summary_stats.png + .csv")

