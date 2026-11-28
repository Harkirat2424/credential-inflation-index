"""
Generate Two Core Slides:
1. Panel-Level CII Slide (slide_panel_cii.png)
   Context: 1,122 firm-quarter observations across 89 verified firms over 26 quarters
2. Dependent Variables Slide: Employee Satisfaction Reviews (slide_dependent_variables_reviews.png)
   Context: 267,199 reviews across 8 dimensions on AmbitionBox (1.0 to 5.0 scale)
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Patch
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

# Load final panel dataset
panel = pd.read_csv('regression_output/clean_merged_panel.csv')
dict_df = pd.read_csv('regression_output/clean_matched_firms_dictionary.csv')
rcid_map = dict(zip(dict_df['company_id'], dict_df['job_ads_company_name']))
panel['firm_name'] = panel['company_id'].map(rcid_map)

N_obs = len(panel)
N_firms = panel['company_id'].nunique()
N_quarters = panel['quarter_rev'].nunique()
N_reviews = int(panel['review_count_in_period'].sum())
N_jobs = int(panel['n_postings'].sum())

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 1: PANEL-LEVEL CREDENTIAL INTENSITY INDEX (CII)
# ═══════════════════════════════════════════════════════════════════════
fig1 = plt.figure(figsize=(22, 13))
gs1 = GridSpec(2, 2, hspace=0.42, wspace=0.28, left=0.07, right=0.95, top=0.835, bottom=0.075)

fig1.suptitle('Credential Intensity Index (CII) — Final Panel Level', fontsize=22, fontweight='bold', y=0.965)
scope_str1 = f"Final Regression Panel:  {N_obs:,} Firm-Quarter Observations   •   {N_firms} Verified Financial Institutions   •   {N_jobs:,} Underlying Job Postings   •   {N_quarters} Quarters"
fig1.text(0.5, 0.932, scope_str1, ha='center', fontsize=11, color='#4a4a4a', fontweight='medium')

fig1.text(0.5, 0.885,
         r'Formula:   $\mathrm{CII}_{j,t} = \frac{1}{N_{j,t}} \sum_{i=1}^{N_{j,t}} \mathrm{CII}_{i,j,t}$'
         r'     |     Quarterly mean of within-role standardized credential demands for firm $j$ in quarter $t$',
         ha='center', va='center', fontsize=11.5, fontweight='medium', color='#1a2a40',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='#eef4fc', edgecolor='#4393c3', linewidth=1.2))

# (a) Distribution of Firm-Quarter CII
ax1 = fig1.add_subplot(gs1[0, 0])
cii_vals = panel['CII_mean'].dropna()
mu1, std1 = cii_vals.mean(), cii_vals.std()
counts1, bins1, patches1 = ax1.hist(cii_vals, bins=30, density=True, color='#2c7fb8', alpha=0.75, edgecolor='white', label='Firm-Quarter Cells (N=1,122)')
x_norm1 = np.linspace(bins1[0], bins1[-1], 200)
ax1.plot(x_norm1, norm.pdf(x_norm1, mu1, std1), color='#d73027', linewidth=2, linestyle='-', label=rf'Normal Fit ($\mu$={mu1:.2f}, $\sigma$={std1:.2f})')
ax1.axvline(0, color='#333333', linestyle='--', linewidth=1.2, label='Sample Benchmark (Zero)')
ax1.axvline(cii_vals.median(), color='#2ca02c', linestyle=':', linewidth=1.2, label=f'Panel Median ({cii_vals.median():.2f})')
ax1.set_xlabel('Firm-Quarter Average CII (Standardized Units)')
ax1.set_ylabel('Probability Density')
ax1.set_title('(a)  Distribution of CII Across Panel Cells (Firm-Quarter Level)', fontweight='bold', pad=10)
ax1.set_xlim(-1.1, 1.3)
ax1.legend(loc='upper right', frameon=True, fontsize=9)

# (b) Seniority Profile at Panel Level
ax2 = fig1.add_subplot(gs1[0, 1])
# Average seniority posted in firm-quarter
sen_bins = {
    '1.0–2.0\nEntry Focus': panel[panel['seniority_mean'] < 2.0]['CII_mean'].mean(),
    '2.0–2.5\nJunior-Mid': panel[(panel['seniority_mean'] >= 2.0) & (panel['seniority_mean'] < 2.5)]['CII_mean'].mean(),
    '2.5–3.0\nMid-Senior': panel[(panel['seniority_mean'] >= 2.5) & (panel['seniority_mean'] < 3.0)]['CII_mean'].mean(),
    '3.0–3.5\nSenior-Lead': panel[(panel['seniority_mean'] >= 3.0) & (panel['seniority_mean'] < 3.5)]['CII_mean'].mean(),
    '3.5+\nExecutive Focus': panel[panel['seniority_mean'] >= 3.5]['CII_mean'].mean(),
}
b_x = range(len(sen_bins))
b_vals = list(sen_bins.values())
b_colors = ['#d73027' if v < 0 else '#1a9850' for v in b_vals]
bars2 = ax2.bar(b_x, b_vals, color=b_colors, alpha=0.85, edgecolor='white', label='Mean CII across Seniority Mix')
ax2.axhline(0, color='#666666', linestyle='--', linewidth=0.8)
ax2.set_xticks(b_x)
ax2.set_xticklabels(list(sen_bins.keys()), fontsize=9)
ax2.set_ylabel('Firm-Quarter Average CII')
ax2.set_ylim(-0.25, 0.20)
ax2.set_title('(b)  Firm Credential Demands by Average Seniority Mix', fontweight='bold', pad=10)
for bar, val in zip(bars2, b_vals):
    va_align = 'bottom' if val >= 0 else 'top'
    offset = 0.008 if val >= 0 else -0.008
    sign_str = f'+{val:.2f}' if val > 0 else f'{val:.2f}'
    ax2.text(bar.get_x() + bar.get_width()/2, val + offset,
             sign_str, ha='center', va=va_align, fontsize=9.5, color='#333333', fontweight='semibold')
ax2.legend(handles=[Patch(facecolor='#1a9850', alpha=0.85, label='Above Market Average (+Z)'),
                    Patch(facecolor='#d73027', alpha=0.85, label='Below Market Average (-Z)')],
           loc='upper left', frameon=True, fontsize=9)

# (c) Evolution Across the 26 Fiscal Quarters
ax3 = fig1.add_subplot(gs1[1, 0])
q_panel = panel.groupby('quarter_rev')['CII_mean'].agg(['mean', 'count'])
x_qp = range(len(q_panel))
ax3.plot(x_qp, q_panel['mean'], color='#2c7fb8', marker='o', linewidth=2, markersize=5, label='Quarterly Panel Mean CII')
rolling_p = q_panel['mean'].rolling(4, min_periods=1).mean()
ax3.plot(x_qp, rolling_p, color='#feb24c', linewidth=2.2, linestyle='-', label='4-Quarter Rolling Average')
zp = np.polyfit(list(x_qp), q_panel['mean'], 1)
ax3.plot(x_qp, np.poly1d(zp)(list(x_qp)), color='#d73027', linestyle='--', linewidth=1.8, label=f'Linear Trend ({zp[0]*4:+.2f}/yr)')
ax3.axhline(0, color='#666666', linestyle=':', linewidth=0.8)
step_p = 4
ax3.set_xticks(range(0, len(q_panel), step_p))
ax3.set_xticklabels([q_panel.index[i] for i in range(0, len(q_panel), step_p)], fontsize=9)
ax3.set_ylabel('Firm-Quarter Average CII')
ax3.set_ylim(-0.40, 0.55)
ax3.legend(loc='upper right', frameon=True, fontsize=9)
ax3.set_title('(c)  Panel-Level CII Evolution (FY2021–FY2027, 26 Quarters)', fontweight='bold', pad=10)

# (d) Institutional Variation Across Verified Panel Firms
ax4 = fig1.add_subplot(gs1[1, 1])
firm_stats = panel.groupby('firm_name')['CII_mean'].agg(['mean', 'count'])
firm_stats = firm_stats[firm_stats['count'] >= 10].sort_values('mean')
low_f = firm_stats.head(5)
high_f = firm_stats.tail(5)
plot_f = pd.concat([low_f, high_f])
short_names_p = [
    n.replace(' Ltd.', '').replace(' Co.', '').replace(' General Insurance', ' Gen Ins').replace(' Investment & Finance', ' Finance')
    for n in plot_f.index
]
colors_f = ['#d73027']*5 + ['#1a9850']*5
bars4 = ax4.barh(range(len(plot_f)), plot_f['mean'], color=colors_f, alpha=0.85, edgecolor='white', height=0.65)
ax4.axvline(0, color='#666666', linestyle='--', linewidth=0.8)
ax4.set_yticks(range(len(plot_f)))
ax4.set_yticklabels(short_names_p, fontsize=9)
ax4.set_xlabel('Firm Average CII (Standardized Units)')
ax4.set_xlim(-0.65, 0.45)
ax4.set_title('(d)  Institutional Variation Across Verified Panel Institutions', fontweight='bold', pad=10)
for bar, val in zip(bars4, plot_f['mean']):
    offset = 0.015 if val >= 0 else -0.015
    ha_align = 'left' if val >= 0 else 'right'
    ax4.text(val + offset, bar.get_y() + bar.get_height()/2, f'{val:+.2f}',
             ha=ha_align, va='center', fontsize=9, fontweight='semibold', color='#333333')
ax4.legend(handles=[Patch(facecolor='#1a9850', alpha=0.85, label='Capital Markets, Ratings & Exchanges (+CII)'),
                    Patch(facecolor='#d73027', alpha=0.85, label='Retail Lending, Vehicle & Branch NBFCs (-CII)')],
           loc='lower right', frameon=True, fontsize=8.5)

fig1.savefig('cii_output/slide_panel_cii.png', dpi=200, bbox_inches='tight', facecolor='#fcfcfc')
plt.close(fig1)

# ═══════════════════════════════════════════════════════════════════════
# SLIDE 2: DEPENDENT VARIABLES — EMPLOYEE SATISFACTION REVIEWS
# ═══════════════════════════════════════════════════════════════════════
fig2 = plt.figure(figsize=(22, 13))
gs2 = GridSpec(2, 2, hspace=0.42, wspace=0.28, left=0.07, right=0.95, top=0.835, bottom=0.075)

fig2.suptitle('Dependent Variables: Employee Workplace Satisfaction', fontsize=22, fontweight='bold', y=0.965)
scope_str2 = f"Review Panel Scope:  {N_reviews:,} Verified Employee Reviews   •   {N_obs:,} Firm-Quarter Observations   •   {N_firms} Financial Institutions   •   AmbitionBox"
fig2.text(0.5, 0.932, scope_str2, ha='center', fontsize=11, color='#4a4a4a', fontweight='medium')

fig2.text(0.5, 0.885,
         r'Measurement:   $Y_{j,t}^{(k)} \in [1.0, 5.0]$'
         r'     |     8 standardized dimensions capturing pecuniary and non-pecuniary workplace experience from AmbitionBox',
         ha='center', va='center', fontsize=11.5, fontweight='medium', color='#1a2a40',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='#eef4fc', edgecolor='#4393c3', linewidth=1.2))

# (a) Mean Ratings Across 8 Dimensions
ax1_2 = fig2.add_subplot(gs2[0, 0])
outcome_labels = {
    'overall_rating': 'Overall Company Rating',
    'rating_job_security': 'Job Security',
    'rating_work_life_balance': 'Work-Life Balance',
    'rating_skill_development': 'Skill Development',
    'rating_company_culture': 'Company Culture',
    'rating_salary': 'Salary & Benefits',
    'rating_work_satisfaction': 'Work Satisfaction',
    'rating_promotions': 'Promotions & Growth'
}
outcome_means = {label: panel[col].mean() for col, label in outcome_labels.items()}
sorted_outcomes = dict(sorted(outcome_means.items(), key=lambda item: item[1]))

y_pos2 = range(len(sorted_outcomes))
# Distinct colors: Overall (blue), Non-pecuniary (teal), Pecuniary/Growth (coral)
bar_colors_outcomes = []
for k in sorted_outcomes.keys():
    if 'Overall' in k: bar_colors_outcomes.append('#2166ac')
    elif k in ['Job Security', 'Work-Life Balance', 'Skill Development', 'Company Culture', 'Work Satisfaction']: bar_colors_outcomes.append('#4393c3')
    else: bar_colors_outcomes.append('#d6604d')

bars1_2 = ax1_2.barh(y_pos2, list(sorted_outcomes.values()), color=bar_colors_outcomes, alpha=0.85, edgecolor='white', height=0.65)
ax1_2.set_yticks(y_pos2)
ax1_2.set_yticklabels(list(sorted_outcomes.keys()), fontsize=9.5)
ax1_2.set_xlabel('Average Employee Rating (1.0 to 5.0 Scale)')
ax1_2.set_xlim(0, 4.5)
ax1_2.set_title('(a)  Mean Rating Across the 8 Satisfaction Dimensions', fontweight='bold', pad=10)

for bar, val in zip(bars1_2, sorted_outcomes.values()):
    ax1_2.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2, f'{val:.2f} / 5.0',
               ha='left', va='center', fontsize=9.5, fontweight='semibold', color='#333333')

ax1_2.legend(handles=[Patch(facecolor='#2166ac', alpha=0.85, label='Overall Rating (3.74)'),
                      Patch(facecolor='#4393c3', alpha=0.85, label='Non-Pecuniary Culture & Security (3.46–3.68)'),
                      Patch(facecolor='#d6604d', alpha=0.85, label='Pecuniary & Promotion Opportunities (3.28–3.53)')],
             loc='lower right', frameon=True, fontsize=8.5)

# (b) Distribution of Overall Ratings
ax2_2 = fig2.add_subplot(gs2[0, 1])
ovr = panel['overall_rating'].dropna()
mu2, std2 = ovr.mean(), ovr.std()
counts2, bins2, patches2 = ax2_2.hist(ovr, bins=25, density=True, color='#4393c3', alpha=0.75, edgecolor='white', label='Firm-Quarter Cells (N=1,122)')
x_norm2 = np.linspace(bins2[0], bins2[-1], 200)
ax2_2.plot(x_norm2, norm.pdf(x_norm2, mu2, std2), color='#d73027', linewidth=2, linestyle='-', label=rf'Normal Fit ($\mu$={mu2:.2f}, $\sigma$={std2:.2f})')
ax2_2.axvline(mu2, color='#333333', linestyle='--', linewidth=1.2, label=f'Panel Mean ({mu2:.2f})')
ax2_2.axvline(ovr.median(), color='#2ca02c', linestyle=':', linewidth=1.2, label=f'Median ({ovr.median():.2f})')
ax2_2.set_xlabel('Overall Company Rating (1.0 to 5.0 Scale)')
ax2_2.set_ylabel('Probability Density')
ax2_2.set_title('(b)  Distribution of Overall Company Ratings Across Cells', fontweight='bold', pad=10)
ax2_2.set_xlim(1.5, 5.0)
ax2_2.legend(loc='upper left', frameon=True, fontsize=9)

# (c) Evolution of Reviews Over Time
ax3_2 = fig2.add_subplot(gs2[1, 0])
q_rev_agg = panel.groupby('quarter_rev')[['overall_rating', 'rating_job_security', 'rating_work_life_balance', 'rating_promotions']].mean()
x_qr = range(len(q_rev_agg))

ax3_2.plot(x_qr, q_rev_agg['overall_rating'], color='#2166ac', marker='o', linewidth=2, markersize=4.5, label='Overall Rating')
ax3_2.plot(x_qr, q_rev_agg['rating_job_security'], color='#2ca02c', marker='s', linewidth=1.8, markersize=4, label='Job Security')
ax3_2.plot(x_qr, q_rev_agg['rating_work_life_balance'], color='#4393c3', marker='^', linewidth=1.8, markersize=4, label='Work-Life Balance')
ax3_2.plot(x_qr, q_rev_agg['rating_promotions'], color='#d6604d', marker='d', linewidth=1.8, markersize=4, label='Promotions (Lowest)')

ax3_2.set_xticks(range(0, len(q_rev_agg), step_p))
ax3_2.set_xticklabels([q_rev_agg.index[i] for i in range(0, len(q_rev_agg), step_p)], fontsize=9)
ax3_2.set_ylabel('Average Rating (1–5 scale)')
ax3_2.set_ylim(2.9, 4.4)
ax3_2.legend(loc='lower left', frameon=True, fontsize=9)
ax3_2.set_title('(c)  Employee Satisfaction Over Time (FY2021–FY2027, 26 Quarters)', fontweight='bold', pad=10)

# (d) Cross-Dimension Correlation Matrix
ax4_2 = fig2.add_subplot(gs2[1, 1])
corr_cols = [
    'overall_rating', 'rating_work_satisfaction', 'rating_company_culture',
    'rating_skill_development', 'rating_job_security', 'rating_work_life_balance',
    'rating_salary', 'rating_promotions'
]
corr_short_labels = [
    'Overall', 'Work Sat.', 'Culture', 'Skill Dev', 'Job Sec.', 'WLB', 'Salary', 'Promotions'
]
corr_matrix = panel[corr_cols].corr()

im = ax4_2.imshow(corr_matrix, cmap='Blues', vmin=0.5, vmax=1.0)
cb2 = fig2.colorbar(im, ax=ax4_2, fraction=0.035, pad=0.02)
cb2.set_label('Pearson Correlation (r)', fontsize=8.5)

ax4_2.set_xticks(range(len(corr_short_labels)))
ax4_2.set_yticks(range(len(corr_short_labels)))
ax4_2.set_xticklabels(corr_short_labels, fontsize=8.5, rotation=45, ha='right')
ax4_2.set_yticklabels(corr_short_labels, fontsize=8.5)
ax4_2.set_title('(d)  Correlation Matrix Across the 8 Satisfaction Dimensions', fontweight='bold', pad=10)

# Annotate correlation numbers inside cells
for i in range(len(corr_short_labels)):
    for j in range(len(corr_short_labels)):
        val = corr_matrix.iloc[i, j]
        text_color = 'white' if val > 0.82 else '#222222'
        ax4_2.text(j, i, f'{val:.2f}', ha='center', va='center', fontsize=8, color=text_color, fontweight='semibold')

fig2.savefig('cii_output/slide_dependent_variables_reviews.png', dpi=200, bbox_inches='tight', facecolor='#fcfcfc')
plt.close(fig2)

# Copy both to ppt_package
shutil.copy2('cii_output/slide_panel_cii.png', 'ppt_package/charts/slide_panel_cii.png')
shutil.copy2('cii_output/slide_dependent_variables_reviews.png', 'ppt_package/charts/slide_dependent_variables_reviews.png')

print("Successfully generated slide_panel_cii.png and slide_dependent_variables_reviews.png!")

