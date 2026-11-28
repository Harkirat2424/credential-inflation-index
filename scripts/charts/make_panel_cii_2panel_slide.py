"""
Generate Clean 2-Panel CII Slide:
- Panel (a): Empirical Distribution of CII Across Panel Cells (Firm-Quarter Level, N=1,122)
- Panel (b): Panel-Level CII Evolution Over Time (FY2021–FY2027, 26 Quarters)

Features:
- Spacious 1x2 landscape layout (widescreen)
- Title + Scope Banner + Formula Banner on top
- Clear legends in both plots
- Distinct panel borders and generous padding
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from scipy.stats import norm
import shutil

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Georgia', 'Times New Roman'],
    'font.size': 10,
    'axes.titlesize': 13,
    'axes.labelsize': 11,
    'figure.facecolor': '#fcfcfc',
    'axes.facecolor': '#ffffff',
    'axes.edgecolor': '#b0b0b0',
    'axes.linewidth': 0.8,
    'axes.grid': True,
    'grid.alpha': 0.25,
    'grid.linewidth': 0.6,
    'grid.color': '#cccccc',
})

# Load final panel dataset
panel = pd.read_csv('regression_output/clean_merged_panel.csv')
N_obs = len(panel)
N_firms = panel['company_id'].nunique()
N_quarters = panel['quarter_rev'].nunique()
N_jobs = int(panel['n_postings'].sum())

# ── 1 ROW × 2 COLUMNS WIDESCREEN LAYOUT ─────────────────────────────────
fig = plt.figure(figsize=(22, 11))
gs = GridSpec(1, 2, wspace=0.25, left=0.07, right=0.95, top=0.79, bottom=0.12)

fig.suptitle('Credential Intensity Index (CII) — Final Panel Level', fontsize=22, fontweight='bold', y=0.96)
scope_str = f"Final Regression Panel:  {N_obs:,} Firm-Quarter Observations   •   {N_firms} Verified Financial Institutions   •   {N_jobs:,} Underlying Job Postings   •   {N_quarters} Quarters"
fig.text(0.5, 0.915, scope_str, ha='center', fontsize=11.5, color='#4a4a4a', fontweight='medium')

fig.text(0.5, 0.850,
         r'Formula:   $\mathrm{CII}_{j,t} = \frac{1}{N_{j,t}} \sum_{i=1}^{N_{j,t}} \mathrm{CII}_{i,j,t}$'
         r'     |     Quarterly mean of within-role standardized credential demands for firm $j$ in quarter $t$',
         ha='center', va='center', fontsize=12, fontweight='medium', color='#1a2a40',
         bbox=dict(boxstyle='round,pad=0.55', facecolor='#eef4fc', edgecolor='#4393c3', linewidth=1.2))

# ═══════════════════════════════════════════════════════════════════════
# (a) Distribution of Firm-Quarter CII Across Panel Cells
# ═══════════════════════════════════════════════════════════════════════
ax1 = fig.add_subplot(gs[0, 0])
cii_vals = panel['CII_mean'].dropna()
mu, std = cii_vals.mean(), cii_vals.std()

counts, bins, patches = ax1.hist(cii_vals, bins=32, density=True, color='#2c7fb8', alpha=0.75, edgecolor='white', label=f'Firm-Quarter Cells (N={N_obs:,})')
x_norm = np.linspace(bins[0], bins[-1], 200)
ax1.plot(x_norm, norm.pdf(x_norm, mu, std), color='#d73027', linewidth=2.2, linestyle='-', label=rf'Normal Fit ($\mu$={mu:.2f}, $\sigma$={std:.2f})')
ax1.axvline(0, color='#333333', linestyle='--', linewidth=1.4, label='Sample Benchmark (Zero)')
ax1.axvline(cii_vals.median(), color='#2ca02c', linestyle=':', linewidth=1.4, label=f'Panel Median ({cii_vals.median():.2f})')

ax1.set_xlabel('Firm-Quarter Average CII (Standardized Z-Score Units)', labelpad=8)
ax1.set_ylabel('Probability Density', labelpad=8)
ax1.set_title('(a)  Empirical Distribution of CII Across Panel Cells', fontweight='bold', pad=12)
ax1.set_xlim(-1.1, 1.3)
ax1.set_ylim(0, 1.7)
ax1.legend(loc='upper right', frameon=True, fontsize=10)

# ═══════════════════════════════════════════════════════════════════════
# (b) Panel-Level CII Evolution Over 26 Fiscal Quarters
# ═══════════════════════════════════════════════════════════════════════
ax2 = fig.add_subplot(gs[0, 1])
q_panel = panel.groupby('quarter_rev')['CII_mean'].agg(['mean', 'count'])
x_qp = range(len(q_panel))

ax2.plot(x_qp, q_panel['mean'], color='#2c7fb8', marker='o', linewidth=2.2, markersize=6, label='Quarterly Panel Mean CII')
rolling_p = q_panel['mean'].rolling(4, min_periods=1).mean()
ax2.plot(x_qp, rolling_p, color='#feb24c', linewidth=2.4, linestyle='-', label='4-Quarter Rolling Average')
zp = np.polyfit(list(x_qp), q_panel['mean'], 1)
ax2.plot(x_qp, np.poly1d(zp)(list(x_qp)), color='#d73027', linestyle='--', linewidth=1.8, label=f'Linear Trend ({zp[0]*4:+.2f}/yr)')

ax2.axhline(0, color='#666666', linestyle=':', linewidth=1.0)
step_p = 4
ax2.set_xticks(range(0, len(q_panel), step_p))
ax2.set_xticklabels([q_panel.index[i] for i in range(0, len(q_panel), step_p)], fontsize=9.5)
ax2.set_xlabel('Fiscal Quarter (FY2020-21 Q1 to FY2026-27 Q2)', labelpad=8)
ax2.set_ylabel('Firm-Quarter Average CII', labelpad=8)
ax2.set_ylim(-0.40, 0.55)
ax2.legend(loc='upper right', frameon=True, fontsize=10)
ax2.set_title('(b)  Panel-Level CII Evolution Over Time (26 Quarters)', fontweight='bold', pad=12)

# Save to cii_output and ppt_package
out_path = 'cii_output/slide_panel_cii.png'
fig.savefig(out_path, dpi=200, bbox_inches='tight', facecolor='#fcfcfc')
plt.close(fig)

shutil.copy2(out_path, 'ppt_package/charts/slide_panel_cii.png')
print("Successfully generated clean 2-panel slide: slide_panel_cii.png!")

