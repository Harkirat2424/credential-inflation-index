"""
Generate Both Versions of the Overall CII Slide:
Version 1 (slide_overall_cii_pca.png / slide_overall_cii.png):
  4th Panel: Construct Validity via PCA (r = 0.926)
Version 2 (slide_overall_cii_institutions.png):
  4th Panel: Institutional Credential Spectrum across Major Indian Financial Institutions
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from sklearn.decomposition import PCA
from scipy.stats import norm
import shutil

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Georgia', 'Times New Roman'],
    'font.size': 10,
    'axes.titlesize': 11.5,
    'axes.labelsize': 10,
    'figure.facecolor': '#fcfcfc',
    'axes.facecolor': '#ffffff',
    'axes.edgecolor': '#b0b0b0',
    'axes.linewidth': 0.8,
    'axes.grid': True,
    'grid.alpha': 0.25,
    'grid.linewidth': 0.6,
    'grid.color': '#cccccc',
})

df = pd.read_csv('cii_output/cii_job_level.csv')
N_ads = len(df)
N_firms = df['company'].nunique()
N_titles = df['title_raw'].nunique()

sample_str = f"Dataset Scope:  {N_ads:,} Job Advertisements (Postings)   •   {N_firms:,} Unique Financial Firms   •   1,122 Merged Panel Observations   •   25 Quarters (FY2021–FY2027)"

def map_seniority(s):
    if s == 1: return 'Entry /\nJunior'
    elif s == 2: return 'Mid-\nLevel'
    elif s == 3: return 'Senior'
    elif s == 4: return 'Manager /\nDirector'
    elif s >= 5: return 'Executive /\nVP'
    return None

df['sen_cat'] = df['seniority'].apply(map_seniority)
cats = ['Entry /\nJunior', 'Mid-\nLevel', 'Senior', 'Manager /\nDirector', 'Executive /\nVP']
sen_cii = df.groupby('sen_cat')['CII'].mean().reindex(cats)

# ═══════════════════════════════════════════════════════════════════════
# VERSION 1: With PCA Construct Validity in Panel (d)
# ═══════════════════════════════════════════════════════════════════════
fig1 = plt.figure(figsize=(22, 13))
gs1 = GridSpec(2, 2, hspace=0.42, wspace=0.28, left=0.07, right=0.95, top=0.835, bottom=0.075)

fig1.suptitle('Overall Credential Intensity Index (CII)', fontsize=22, fontweight='bold', y=0.965)
fig1.text(0.5, 0.932, sample_str, ha='center', fontsize=11, color='#4a4a4a', fontweight='medium')

fig1.text(0.5, 0.885,
         r'Formula:   $\mathrm{CII}_i = \frac{1}{5} \left( Z_{E,i} + Z_{X,i} + Z_{S,i} + Z_{D,i} + Z_{B,i} \right)$'
         r'     |     Standardized composite across 5 dimensions within 6-digit O*NET occupation codes and fiscal year',
         ha='center', va='center', fontsize=11.5, fontweight='medium', color='#1a2a40',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='#eef4fc', edgecolor='#4393c3', linewidth=1.2))

# (a) Dist
ax1 = fig1.add_subplot(gs1[0, 0])
cii_clean = df['CII'].dropna()
mu, std = cii_clean.mean(), cii_clean.std()
counts, bins, patches = ax1.hist(cii_clean, bins=35, density=True, color='#2c7fb8', alpha=0.75, edgecolor='white', label='Empirical Density')
x_norm = np.linspace(bins[0], bins[-1], 200)
ax1.plot(x_norm, norm.pdf(x_norm, mu, std), color='#d73027', linewidth=2, linestyle='-', label=rf'Normal Fit ($\mu$={mu:.2f}, $\sigma$={std:.2f})')
ax1.axvline(0, color='#333333', linestyle='--', linewidth=1.2, label='Sample Benchmark (Zero)')
ax1.axvline(cii_clean.median(), color='#2ca02c', linestyle=':', linewidth=1.2, label=f'Median ({cii_clean.median():.2f})')
ax1.set_xlabel('CII Score (Standardized Z-Score Units)')
ax1.set_ylabel('Probability Density')
ax1.set_title('(a)  Empirical Distribution of Overall CII', fontweight='bold', pad=10)
ax1.set_xlim(-1.8, 2.6)
ax1.legend(loc='upper right', frameon=True, fontsize=9)

# (b) Seniority
ax2 = fig1.add_subplot(gs1[0, 1])
bar_colors = ['#d73027' if v < 0 else '#1a9850' for v in sen_cii]
bars2 = ax2.bar(range(len(cats)), sen_cii, color=bar_colors, alpha=0.85, edgecolor='white', label='Mean CII (Standardized Z-Score)')
ax2.axhline(0, color='#666666', linestyle='--', linewidth=0.8)
ax2.set_xticks(range(len(cats)))
ax2.set_xticklabels(cats, fontsize=9.5)
ax2.set_ylabel('Composite CII (Standardized Z-Score)')
ax2.set_ylim(-0.18, 0.22)
ax2.set_title('(b)  Credential Demand Across Job Hierarchy', fontweight='bold', pad=10)
for bar, val in zip(bars2, sen_cii):
    va_align = 'bottom' if val >= 0 else 'top'
    offset = 0.008 if val >= 0 else -0.008
    sign_str = f'+{val:.2f}' if val > 0 else f'{val:.2f}'
    ax2.text(bar.get_x() + bar.get_width()/2, val + offset,
             sign_str, ha='center', va=va_align, fontsize=9.5, color='#333333', fontweight='semibold')
from matplotlib.patches import Patch
ax2.legend(handles=[Patch(facecolor='#1a9850', alpha=0.85, label='Above Market Average (+Z)'),
                    Patch(facecolor='#d73027', alpha=0.85, label='Below Market Average (-Z)')],
           loc='upper left', frameon=True, fontsize=9)

# (c) Time Trend
ax3 = fig1.add_subplot(gs1[1, 0])
q_cii = df.groupby('quarter')['CII'].agg(['mean', 'count'])
q_cii = q_cii[q_cii['count'] >= 50]
x_q = range(len(q_cii))
ax3.plot(x_q, q_cii['mean'], color='#2c7fb8', marker='o', linewidth=2, markersize=5, label='Quarterly Mean CII')
rolling_4 = q_cii['mean'].rolling(4, min_periods=1).mean()
ax3.plot(x_q, rolling_4, color='#feb24c', linewidth=2.2, linestyle='-', label='4-Quarter Rolling Average')
z = np.polyfit(list(x_q), q_cii['mean'], 1)
ax3.plot(x_q, np.poly1d(z)(list(x_q)), color='#d73027', linestyle='--', linewidth=1.8, label=f'Linear Trend ({z[0]*4:+.2f}/yr)')
ax3.axhline(0, color='#666666', linestyle=':', linewidth=0.8)
step = 4
ax3.set_xticks(range(0, len(q_cii), step))
ax3.set_xticklabels([q_cii.index[i] for i in range(0, len(q_cii), step)], fontsize=9)
ax3.set_ylabel('Composite CII (Standardized Z-Score)')
ax3.set_ylim(-0.25, 0.28)
ax3.legend(loc='upper right', frameon=True, fontsize=9)
ax3.set_title('(c)  Overall CII Evolution Over Time (FY2021–FY2027)', fontweight='bold', pad=10)

# (d) PCA Validation
ax4 = fig1.add_subplot(gs1[1, 1])
comp_z = ['Z_E', 'Z_S', 'Z_D', 'Z_B', 'Z_X']
valid_pca = df[comp_z].dropna()
pca = PCA(n_components=1)
pca_scores = pca.fit_transform(valid_pca).flatten()
if np.corrcoef(valid_pca.mean(axis=1), pca_scores)[0, 1] < 0:
    pca_scores = -pca_scores
pca_z = (pca_scores - pca_scores.mean()) / pca_scores.std()
cii_vals = valid_pca.mean(axis=1)
r_val = np.corrcoef(cii_vals, pca_z)[0, 1]
var_exp = pca.explained_variance_ratio_[0] * 100

hb = ax4.hexbin(cii_vals, pca_z, gridsize=45, cmap='Blues', mincnt=1, edgecolors='none', alpha=0.85)
cb = fig1.colorbar(hb, ax=ax4, fraction=0.035, pad=0.02)
cb.set_label('Job Ad Count Density', fontsize=8.5)

fit_line = np.polyfit(cii_vals, pca_z, 1)
x_line = np.linspace(-1.8, 2.5, 100)
ax4.plot(x_line, np.poly1d(fit_line)(x_line), color='#d73027', linewidth=2.2, linestyle='-',
         label=rf'Linear Fit: $r = {r_val:.3f}$  ($R^2 = {r_val**2*100:.1f}\%$)')

ax4.set_xlabel('Equal-Weighted CII (Simple Mean of 5 Z-Scores)')
ax4.set_ylabel('First Principal Component (PCA Standardized)')
ax4.set_title('(d)  Construct Validity: Equal-Weighted CII vs Latent Factor PCA', fontweight='bold', pad=10)
ax4.set_xlim(-1.8, 2.6)
ax4.set_ylim(-2.6, 4.2)
ax4.legend(loc='lower right', frameon=True, fontsize=9.5)

fig1.savefig('cii_output/slide_overall_cii.png', dpi=200, bbox_inches='tight', facecolor='#fcfcfc')
fig1.savefig('cii_output/slide_overall_cii_pca.png', dpi=200, bbox_inches='tight', facecolor='#fcfcfc')
plt.close(fig1)

# ═══════════════════════════════════════════════════════════════════════
# VERSION 2: With Institutional Credential Spectrum in Panel (d)
# ═══════════════════════════════════════════════════════════════════════
fig2 = plt.figure(figsize=(22, 13))
gs2 = GridSpec(2, 2, hspace=0.42, wspace=0.28, left=0.07, right=0.95, top=0.835, bottom=0.075)

fig2.suptitle('Overall Credential Intensity Index (CII)', fontsize=22, fontweight='bold', y=0.965)
fig2.text(0.5, 0.932, sample_str, ha='center', fontsize=11, color='#4a4a4a', fontweight='medium')

fig2.text(0.5, 0.885,
         r'Formula:   $\mathrm{CII}_i = \frac{1}{5} \left( Z_{E,i} + Z_{X,i} + Z_{S,i} + Z_{D,i} + Z_{B,i} \right)$'
         r'     |     Standardized composite across 5 dimensions within 6-digit O*NET occupation codes and fiscal year',
         ha='center', va='center', fontsize=11.5, fontweight='medium', color='#1a2a40',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='#eef4fc', edgecolor='#4393c3', linewidth=1.2))

# (a) Dist
ax1 = fig2.add_subplot(gs2[0, 0])
counts, bins, patches = ax1.hist(cii_clean, bins=35, density=True, color='#2c7fb8', alpha=0.75, edgecolor='white', label='Empirical Density')
ax1.plot(x_norm, norm.pdf(x_norm, mu, std), color='#d73027', linewidth=2, linestyle='-', label=rf'Normal Fit ($\mu$={mu:.2f}, $\sigma$={std:.2f})')
ax1.axvline(0, color='#333333', linestyle='--', linewidth=1.2, label='Sample Benchmark (Zero)')
ax1.axvline(cii_clean.median(), color='#2ca02c', linestyle=':', linewidth=1.2, label=f'Median ({cii_clean.median():.2f})')
ax1.set_xlabel('CII Score (Standardized Z-Score Units)')
ax1.set_ylabel('Probability Density')
ax1.set_title('(a)  Empirical Distribution of Overall CII', fontweight='bold', pad=10)
ax1.set_xlim(-1.8, 2.6)
ax1.legend(loc='upper right', frameon=True, fontsize=9)

# (b) Seniority
ax2 = fig2.add_subplot(gs2[0, 1])
bars2 = ax2.bar(range(len(cats)), sen_cii, color=bar_colors, alpha=0.85, edgecolor='white', label='Mean CII (Standardized Z-Score)')
ax2.axhline(0, color='#666666', linestyle='--', linewidth=0.8)
ax2.set_xticks(range(len(cats)))
ax2.set_xticklabels(cats, fontsize=9.5)
ax2.set_ylabel('Composite CII (Standardized Z-Score)')
ax2.set_ylim(-0.18, 0.22)
ax2.set_title('(b)  Credential Demand Across Job Hierarchy', fontweight='bold', pad=10)
for bar, val in zip(bars2, sen_cii):
    va_align = 'bottom' if val >= 0 else 'top'
    offset = 0.008 if val >= 0 else -0.008
    sign_str = f'+{val:.2f}' if val > 0 else f'{val:.2f}'
    ax2.text(bar.get_x() + bar.get_width()/2, val + offset,
             sign_str, ha='center', va=va_align, fontsize=9.5, color='#333333', fontweight='semibold')
ax2.legend(handles=[Patch(facecolor='#1a9850', alpha=0.85, label='Above Market Average (+Z)'),
                    Patch(facecolor='#d73027', alpha=0.85, label='Below Market Average (-Z)')],
           loc='upper left', frameon=True, fontsize=9)

# (c) Time Trend
ax3 = fig2.add_subplot(gs2[1, 0])
ax3.plot(x_q, q_cii['mean'], color='#2c7fb8', marker='o', linewidth=2, markersize=5, label='Quarterly Mean CII')
ax3.plot(x_q, rolling_4, color='#feb24c', linewidth=2.2, linestyle='-', label='4-Quarter Rolling Average')
ax3.plot(x_q, np.poly1d(z)(list(x_q)), color='#d73027', linestyle='--', linewidth=1.8, label=f'Linear Trend ({z[0]*4:+.2f}/yr)')
ax3.axhline(0, color='#666666', linestyle=':', linewidth=0.8)
ax3.set_xticks(range(0, len(q_cii), step))
ax3.set_xticklabels([q_cii.index[i] for i in range(0, len(q_cii), step)], fontsize=9)
ax3.set_ylabel('Composite CII (Standardized Z-Score)')
ax3.set_ylim(-0.25, 0.28)
ax3.legend(loc='upper right', frameon=True, fontsize=9)
ax3.set_title('(c)  Overall CII Evolution Over Time (FY2021–FY2027)', fontweight='bold', pad=10)

# (d) Institutional Spectrum
ax4 = fig2.add_subplot(gs2[1, 1])
panel_df = pd.read_csv('regression_output/clean_merged_panel.csv')
dict_df = pd.read_csv('regression_output/clean_matched_firms_dictionary.csv')
rcid_map = dict(zip(dict_df['company_id'], dict_df['job_ads_company_name']))
panel_df['firm_name'] = panel_df['company_id'].map(rcid_map)
firm_stats = panel_df.groupby('firm_name')['CII_mean'].agg(['mean', 'count'])
firm_stats = firm_stats[firm_stats['count'] >= 10].sort_values('mean')

low_firms = firm_stats.head(5)
high_firms = firm_stats.tail(5)
plot_firms = pd.concat([low_firms, high_firms])

# Clean up long company names for readability
short_names = [
    n.replace(' Ltd.', '').replace(' Co.', '').replace(' General Insurance', ' Gen Ins').replace(' Investment & Finance', ' Finance')
    for n in plot_firms.index
]

colors_inst = ['#d73027']*5 + ['#1a9850']*5
bars4 = ax4.barh(range(len(plot_firms)), plot_firms['mean'], color=colors_inst, alpha=0.85, edgecolor='white', height=0.65)
ax4.axvline(0, color='#666666', linestyle='--', linewidth=0.8)
ax4.set_yticks(range(len(plot_firms)))
ax4.set_yticklabels(short_names, fontsize=9)
ax4.set_xlabel('Firm Average CII (Standardized Z-Score in Panel)')
ax4.set_xlim(-0.65, 0.45)
ax4.set_title('(d)  Institutional Spectrum: Rating & Capital Markets vs Retail NBFCs', fontweight='bold', pad=10)

for bar, val in zip(bars4, plot_firms['mean']):
    offset = 0.015 if val >= 0 else -0.015
    ha_align = 'left' if val >= 0 else 'right'
    ax4.text(val + offset, bar.get_y() + bar.get_height()/2, f'{val:+.2f}',
             ha=ha_align, va='center', fontsize=9, fontweight='semibold', color='#333333')

ax4.legend(handles=[Patch(facecolor='#1a9850', alpha=0.85, label='Capital Markets, Ratings & Exchanges (+CII)'),
                    Patch(facecolor='#d73027', alpha=0.85, label='Retail Lending, Vehicle & Branch NBFCs (-CII)')],
           loc='lower right', frameon=True, fontsize=8.5)

fig2.savefig('cii_output/slide_overall_cii_institutions.png', dpi=200, bbox_inches='tight', facecolor='#fcfcfc')
plt.close(fig2)

# Copy both to ppt_package
shutil.copy2('cii_output/slide_overall_cii.png', 'ppt_package/charts/slide_overall_cii.png')
shutil.copy2('cii_output/slide_overall_cii_pca.png', 'ppt_package/charts/slide_overall_cii_pca.png')
shutil.copy2('cii_output/slide_overall_cii_institutions.png', 'ppt_package/charts/slide_overall_cii_institutions.png')

print("Generated both Version 1 (PCA validation) and Version 2 (Institutional spectrum)!")
