"""
Generate 5 Clean Component Slides with:
- NO "Component Deep-Dive" in title
- Prominent Sample Metadata: 25,000 Job Ads / Postings • 2,875 Unique Firms • 25 Quarters
- Highlighted prominent formula banner on top
- NO conclusions or takeaways inside any plot
- Informative legend in EVERY single subplot
- Generous spacing, indentation, and distinct borders
- Clean numbers on top of bars with headroom
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Patch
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

def map_seniority(s):
    if s == 1: return 'Entry /\nJunior'
    elif s == 2: return 'Mid-\nLevel'
    elif s == 3: return 'Senior'
    elif s == 4: return 'Manager /\nDirector'
    elif s >= 5: return 'Executive /\nVP'
    return None

df['sen_cat'] = df['seniority'].apply(map_seniority)
cats = ['Entry /\nJunior', 'Mid-\nLevel', 'Senior', 'Manager /\nDirector', 'Executive /\nVP']

# Identify roles with >= 100 job ads
role_counts = df['mapped_role'].value_counts()
top_roles = role_counts[role_counts >= 100].index
df_roles = df[df['mapped_role'].isin(top_roles)]

sample_str = f"Dataset Scope:  {N_ads:,} Job Advertisements (Postings)   •   {N_firms:,} Unique Financial Firms   •   {N_titles:,} Job Titles   •   25 Quarters (FY2021–FY2027)"

# ═══════════════════════════════════════════════════════════════════════
# 1. SLIDE: EDUCATION LEVEL (E)
# ═══════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(22, 13))
gs = GridSpec(2, 2, hspace=0.42, wspace=0.28, left=0.07, right=0.95, top=0.835, bottom=0.075)

fig.suptitle('Education Level (E)', fontsize=22, fontweight='bold', y=0.965)
fig.text(0.5, 0.932, sample_str, ha='center', fontsize=11, color='#4a4a4a', fontweight='medium')

fig.text(0.5, 0.885,
         r'Formula:   $E = E_{\mathrm{req}} + 0.5 \times E_{\mathrm{pref}}$'
         r'     |     Hierarchy: 0 = None,  1 = Diploma/HSC,  2 = Bachelor’s,  3 = Master’s/MBA,  3.5 = CA/CFA/CPA,  4 = Ph.D.',
         ha='center', va='center', fontsize=11.5, fontweight='medium', color='#1a2a40',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='#eef4fc', edgecolor='#4393c3', linewidth=1.2))

# (a) Overall Distribution
ax1 = fig.add_subplot(gs[0, 0])
edu_bins = {
    '0\nNone': (df['E_raw'] == 0).sum(),
    '1\nDiploma/\nHSC': ((df['E_raw'] >= 0.5) & (df['E_raw'] <= 1.5)).sum(),
    '2\nBachelor\'s': ((df['E_raw'] >= 1.75) & (df['E_raw'] <= 2.5)).sum(),
    '3\nMaster\'s/\nMBA': ((df['E_raw'] >= 2.75) & (df['E_raw'] <= 3.25)).sum(),
    '3.5\nCA/CFA/\nCPA': ((df['E_raw'] >= 3.5) & (df['E_raw'] <= 3.75)).sum(),
    '4+\nPh.D.': (df['E_raw'] >= 4.0).sum(),
}
bars1 = ax1.bar(range(len(edu_bins)), list(edu_bins.values()), color='#2166ac', alpha=0.85, edgecolor='white', label='Job Ad Count')
ax1.set_xticks(range(len(edu_bins)))
ax1.set_xticklabels(list(edu_bins.keys()), fontsize=9)
ax1.set_ylabel('Number of Job Advertisements')
ax1.set_ylim(0, 13800)
ax1.set_title('(a)  Overall Degree Distribution in Job Postings', fontweight='bold', pad=10)
for bar, val in zip(bars1, edu_bins.values()):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 150, f'{val:,}', ha='center', va='bottom', fontsize=9, fontweight='semibold')
ax1.legend(loc='upper right', frameon=True, fontsize=9.5)

# (b) Seniority Hierarchy
ax2 = fig.add_subplot(gs[0, 1])
sen_e = df.groupby('sen_cat')['E_raw'].mean().reindex(cats)
bars2 = ax2.bar(range(len(cats)), sen_e, color='#4393c3', alpha=0.85, edgecolor='white', label='Mean Education Score (0–4)')
ax2.set_xticks(range(len(cats)))
ax2.set_xticklabels(cats, fontsize=9.5)
ax2.set_ylabel('Average Education Score')
ax2.set_ylim(0, 1.95)
ax2.set_title('(b)  Education Demand Across Job Hierarchy', fontweight='bold', pad=10)
for bar, val in zip(bars2, sen_e):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.03, f'{val:.2f}', ha='center', va='bottom', fontsize=9.5, fontweight='semibold')
ax2.legend(loc='upper left', frameon=True, fontsize=9.5)

# (c) Trend Over Time
ax3 = fig.add_subplot(gs[1, 0])
q_e = df.groupby('quarter')['E_raw'].agg(['mean', 'count'])
q_e = q_e[q_e['count'] >= 50]
x_q = range(len(q_e))
ax3.plot(x_q, q_e['mean'], color='#2166ac', marker='o', linewidth=2, markersize=5, label='Quarterly Mean Score')
z = np.polyfit(list(x_q), q_e['mean'], 1)
ax3.plot(x_q, np.poly1d(z)(list(x_q)), color='#d73027', linestyle='--', linewidth=1.8, label=f'Linear Trend (+{z[0]*4:.2f}/yr)')
step = 4
ax3.set_xticks(range(0, len(q_e), step))
ax3.set_xticklabels([q_e.index[i] for i in range(0, len(q_e), step)], fontsize=9)
ax3.set_ylabel('Average Education Score')
ax3.set_ylim(0.95, 1.65)
ax3.legend(loc='lower right', frameon=True, fontsize=9.5)
ax3.set_title('(c)  Education Demand Over Time (FY2021–FY2027)', fontweight='bold', pad=10)

# (d) Role Comparison
ax4 = fig.add_subplot(gs[1, 1])
role_e = df_roles.groupby('mapped_role')['E_raw'].mean()
plot_roles_e = pd.concat([role_e.sort_values().head(4), role_e.sort_values().tail(4)])
bars4 = ax4.barh(range(len(plot_roles_e)), plot_roles_e.values, color=['#f4a582']*4 + ['#2166ac']*4, alpha=0.85, edgecolor='white', height=0.65)
ax4.set_yticks(range(len(plot_roles_e)))
ax4.set_yticklabels(plot_roles_e.index, fontsize=9)
ax4.set_xlabel('Average Education Score')
ax4.set_xlim(0, 2.1)
ax4.set_title('(d)  Education Requirements: Traditional Finance vs Tech/Sales', fontweight='bold', pad=10)
for bar, val in zip(bars4, plot_roles_e.values):
    ax4.text(bar.get_width() + 0.03, bar.get_y() + bar.get_height()/2, f'{val:.2f}', ha='left', va='center', fontsize=9, fontweight='semibold')
ax4.legend(handles=[Patch(facecolor='#2166ac', alpha=0.85, label='Traditional Banking / Risk Roles'),
                    Patch(facecolor='#f4a582', alpha=0.85, label='Tech & Frontline Sales Roles')],
           loc='lower right', frameon=True, fontsize=9)

fig.savefig('cii_output/slide_component_education.png', dpi=200, bbox_inches='tight', facecolor='#fcfcfc')
plt.close()

# ═══════════════════════════════════════════════════════════════════════
# 2. SLIDE: EXPERIENCE REQUIRED (X)
# ═══════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(22, 13))
gs = GridSpec(2, 2, hspace=0.42, wspace=0.28, left=0.07, right=0.95, top=0.835, bottom=0.075)

fig.suptitle('Experience Required (X)', fontsize=22, fontweight='bold', y=0.965)
fig.text(0.5, 0.932, sample_str, ha='center', fontsize=11, color='#4a4a4a', fontweight='medium')

fig.text(0.5, 0.885,
         r'Formula:   $X = X_{\mathrm{req}} + 0.5 \times X_{\mathrm{pref}}$'
         r'     |     Unit: Years of Experience (Stated numeric requirement, capped at 40 years)',
         ha='center', va='center', fontsize=11.5, fontweight='medium', color='#1a2a40',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='#eef4fc', edgecolor='#4393c3', linewidth=1.2))

# (a) Dist
ax1 = fig.add_subplot(gs[0, 0])
exp_bins = {
    '0\nNone': (df['X_raw'] == 0).sum(),
    '1–2\nEntry': ((df['X_raw'] >= 1) & (df['X_raw'] <= 2)).sum(),
    '3–5\nJunior': ((df['X_raw'] >= 3) & (df['X_raw'] <= 5)).sum(),
    '6–10\nMid': ((df['X_raw'] >= 6) & (df['X_raw'] <= 10)).sum(),
    '11–15\nSenior': ((df['X_raw'] >= 11) & (df['X_raw'] <= 15)).sum(),
    '16–20\nVP/Lead': ((df['X_raw'] >= 16) & (df['X_raw'] <= 20)).sum(),
    '21+\nExecutive': (df['X_raw'] >= 21).sum(),
}
bars1 = ax1.bar(range(len(exp_bins)), list(exp_bins.values()), color='#4393c3', alpha=0.85, edgecolor='white', label='Job Ad Count')
ax1.set_xticks(range(len(exp_bins)))
ax1.set_xticklabels(list(exp_bins.keys()), fontsize=9)
ax1.set_ylabel('Number of Job Advertisements')
ax1.set_ylim(0, 12800)
ax1.set_title('(a)  Experience Requirement Distribution', fontweight='bold', pad=10)
for bar, val in zip(bars1, exp_bins.values()):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 150, f'{val:,}', ha='center', va='bottom', fontsize=9, fontweight='semibold')
ax1.legend(loc='upper right', frameon=True, fontsize=9.5)

# (b) Seniority
ax2 = fig.add_subplot(gs[0, 1])
sen_x = df.groupby('sen_cat')['X_raw'].mean().reindex(cats)
bars2 = ax2.bar(range(len(cats)), sen_x, color='#4393c3', alpha=0.85, edgecolor='white', label='Mean Experience Required (Years)')
ax2.set_xticks(range(len(cats)))
ax2.set_xticklabels(cats, fontsize=9.5)
ax2.set_ylabel('Required Experience (Years)')
ax2.set_ylim(0, 8.5)
ax2.set_title('(b)  Experience Gradient Across Job Hierarchy', fontweight='bold', pad=10)
for bar, val in zip(bars2, sen_x):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.12, f'{val:.1f}y', ha='center', va='bottom', fontsize=9.5, fontweight='semibold')
ax2.legend(loc='upper left', frameon=True, fontsize=9.5)

# (c) Time Trend
ax3 = fig.add_subplot(gs[1, 0])
q_x = df.groupby('quarter')['X_raw'].agg(['mean', 'count'])
q_x = q_x[q_x['count'] >= 50]
x_q = range(len(q_x))
ax3.plot(x_q, q_x['mean'], color='#4393c3', marker='o', linewidth=2, markersize=5, label='Quarterly Mean (Years)')
z = np.polyfit(list(x_q), q_x['mean'], 1)
ax3.plot(x_q, np.poly1d(z)(list(x_q)), color='#d73027', linestyle='--', linewidth=1.8, label=f'Linear Trend (+{z[0]*4:.2f}y/yr)')
step = 4
ax3.set_xticks(range(0, len(q_x), step))
ax3.set_xticklabels([q_x.index[i] for i in range(0, len(q_x), step)], fontsize=9)
ax3.set_ylabel('Mean Experience (Years)')
ax3.set_ylim(2.5, 6.2)
ax3.legend(loc='upper left', frameon=True, fontsize=9.5)
ax3.set_title('(c)  Experience Requirements Over Time (FY2021–FY2027)', fontweight='bold', pad=10)

# (d) Role Split
ax4 = fig.add_subplot(gs[1, 1])
role_x = df_roles.groupby('mapped_role')['X_raw'].mean()
plot_roles_x = pd.concat([role_x.sort_values().head(4), role_x.sort_values().tail(4)])
bars4 = ax4.barh(range(len(plot_roles_x)), plot_roles_x.values, color=['#92c5de']*4 + ['#2166ac']*4, alpha=0.85, edgecolor='white', height=0.65)
ax4.set_yticks(range(len(plot_roles_x)))
ax4.set_yticklabels(plot_roles_x.index, fontsize=9)
ax4.set_xlabel('Average Experience Required (Years)')
ax4.set_xlim(0, 9.0)
ax4.set_title('(d)  Experience Demands: Tech Leads & Risk vs Sales Roles', fontweight='bold', pad=10)
for bar, val in zip(bars4, plot_roles_x.values):
    ax4.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2, f'{val:.1f}y', ha='left', va='center', fontsize=9, fontweight='semibold')
ax4.legend(handles=[Patch(facecolor='#2166ac', alpha=0.85, label='Senior Tech / Risk Roles (High Experience)'),
                    Patch(facecolor='#92c5de', alpha=0.85, label='Frontline Sales / Collections (Low Experience)')],
           loc='lower right', frameon=True, fontsize=9)

fig.savefig('cii_output/slide_component_experience.png', dpi=200, bbox_inches='tight', facecolor='#fcfcfc')
plt.close()

# ═══════════════════════════════════════════════════════════════════════
# 3. SLIDE: SKILL COUNT (S)
# ═══════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(22, 13))
gs = GridSpec(2, 2, hspace=0.42, wspace=0.28, left=0.07, right=0.95, top=0.835, bottom=0.075)

fig.suptitle('Skill Count (S)', fontsize=22, fontweight='bold', y=0.965)
fig.text(0.5, 0.932, sample_str, ha='center', fontsize=11, color='#4a4a4a', fontweight='medium')

fig.text(0.5, 0.885,
         r'Formula:   $S = S_{\mathrm{req}} + 0.5 \times S_{\mathrm{pref}}$'
         r'     |     Measurement: Count of distinct skills extracted from 247 finance-domain taxonomy',
         ha='center', va='center', fontsize=11.5, fontweight='medium', color='#1a2a40',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='#eef4fc', edgecolor='#4393c3', linewidth=1.2))

# (a) Dist
ax1 = fig.add_subplot(gs[0, 0])
skill_bins = {
    '0\nNone': (df['S_raw'] == 0).sum(),
    '1–2\nFew': ((df['S_raw'] >= 1) & (df['S_raw'] <= 2)).sum(),
    '3–5\nModerate': ((df['S_raw'] >= 3) & (df['S_raw'] <= 5)).sum(),
    '6–8\nMany': ((df['S_raw'] >= 6) & (df['S_raw'] <= 8)).sum(),
    '9–12\nHigh': ((df['S_raw'] >= 9) & (df['S_raw'] <= 12)).sum(),
    '13+\nVery High': (df['S_raw'] >= 13).sum(),
}
bars1 = ax1.bar(range(len(skill_bins)), list(skill_bins.values()), color='#92c5de', alpha=0.85, edgecolor='white', label='Job Ad Count')
ax1.set_xticks(range(len(skill_bins)))
ax1.set_xticklabels(list(skill_bins.keys()), fontsize=9)
ax1.set_ylabel('Number of Job Advertisements')
ax1.set_ylim(0, 8800)
ax1.set_title('(a)  Skill Count Distribution Across Job Postings', fontweight='bold', pad=10)
for bar, val in zip(bars1, skill_bins.values()):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 100, f'{val:,}', ha='center', va='bottom', fontsize=9, fontweight='semibold')
ax1.legend(loc='upper right', frameon=True, fontsize=9.5)

# (b) Seniority
ax2 = fig.add_subplot(gs[0, 1])
sen_s = df.groupby('sen_cat')['S_raw'].mean().reindex(cats)
bars2 = ax2.bar(range(len(cats)), sen_s, color='#92c5de', alpha=0.85, edgecolor='white', label='Mean Distinct Skills Demanded')
ax2.set_xticks(range(len(cats)))
ax2.set_xticklabels(cats, fontsize=9.5)
ax2.set_ylabel('Distinct Skills Demanded')
ax2.set_ylim(0, 6.2)
ax2.set_title('(b)  Skill Count Across Job Hierarchy', fontweight='bold', pad=10)
for bar, val in zip(bars2, sen_s):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.09, f'{val:.1f}', ha='center', va='bottom', fontsize=9.5, fontweight='semibold')
ax2.legend(loc='upper left', frameon=True, fontsize=9.5)

# (c) Time Trend
ax3 = fig.add_subplot(gs[1, 0])
q_s = df.groupby('quarter')['S_raw'].agg(['mean', 'count'])
q_s = q_s[q_s['count'] >= 50]
x_q = range(len(q_s))
ax3.plot(x_q, q_s['mean'], color='#2166ac', marker='o', linewidth=2, markersize=5, label='Quarterly Mean Skills')
z = np.polyfit(list(x_q), q_s['mean'], 1)
ax3.plot(x_q, np.poly1d(z)(list(x_q)), color='#d73027', linestyle='--', linewidth=1.8, label=f'Linear Trend ({z[0]*4:.2f}/yr)')
step = 4
ax3.set_xticks(range(0, len(q_s), step))
ax3.set_xticklabels([q_s.index[i] for i in range(0, len(q_s), step)], fontsize=9)
ax3.set_ylabel('Mean Skill Count')
ax3.set_ylim(2.5, 6.5)
ax3.legend(loc='upper right', frameon=True, fontsize=9.5)
ax3.set_title('(c)  Skill Demands Over Time (FY2021–FY2027)', fontweight='bold', pad=10)

# (d) Role Split
ax4 = fig.add_subplot(gs[1, 1])
role_s = df_roles.groupby('mapped_role')['S_raw'].mean()
plot_roles_s = pd.concat([role_s.sort_values().head(4), role_s.sort_values().tail(4)])
bars4 = ax4.barh(range(len(plot_roles_s)), plot_roles_s.values, color=['#f4a582']*4 + ['#2166ac']*4, alpha=0.85, edgecolor='white', height=0.65)
ax4.set_yticks(range(len(plot_roles_s)))
ax4.set_yticklabels(plot_roles_s.index, fontsize=9)
ax4.set_xlabel('Average Skill Count per Job Ad')
ax4.set_xlim(0, 11.8)
ax4.set_title('(d)  The Two-Tier Skill Market: Tech vs Frontline Sales', fontweight='bold', pad=10)
for bar, val in zip(bars4, plot_roles_s.values):
    ax4.text(bar.get_width() + 0.15, bar.get_y() + bar.get_height()/2, f'{val:.1f}', ha='left', va='center', fontsize=9, fontweight='semibold')
ax4.legend(handles=[Patch(facecolor='#2166ac', alpha=0.85, label='Tech & Data Engineering (8–10 Skills)'),
                    Patch(facecolor='#f4a582', alpha=0.85, label='Frontline Sales & BD (1–2 Skills)')],
           loc='lower right', frameon=True, fontsize=9)

fig.savefig('cii_output/slide_component_skills.png', dpi=200, bbox_inches='tight', facecolor='#fcfcfc')
plt.close()

# ═══════════════════════════════════════════════════════════════════════
# 4. SLIDE: SKILL DIFFICULTY (D)
# ═══════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(22, 13))
gs = GridSpec(2, 2, hspace=0.42, wspace=0.28, left=0.07, right=0.95, top=0.835, bottom=0.075)

fig.suptitle('Skill Difficulty (D)', fontsize=22, fontweight='bold', y=0.965)
fig.text(0.5, 0.932, sample_str, ha='center', fontsize=11, color='#4a4a4a', fontweight='medium')

fig.text(0.5, 0.885,
         r'Formula:   $D = \frac{1}{|S_{\mathrm{req}}|} \sum_{s \in S_{\mathrm{req}}} d_s$'
         r'     |     Taxonomy Tiers: 1 = Basic,  2 = Intermediate,  3 = Specialist,  4 = Advanced,  5 = Expert',
         ha='center', va='center', fontsize=11.5, fontweight='medium', color='#1a2a40',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='#fde8e8', edgecolor='#d6604d', linewidth=1.2))

# (a) Dist
ax1 = fig.add_subplot(gs[0, 0])
d_valid = df['D_raw'].dropna()
diff_bins = {
    '1.0–1.5\nBasic': ((d_valid >= 1.0) & (d_valid < 1.5)).sum(),
    '1.5–2.0\nBasic–\nIntermed.': ((d_valid >= 1.5) & (d_valid < 2.0)).sum(),
    '2.0–2.5\nIntermed.': ((d_valid >= 2.0) & (d_valid < 2.5)).sum(),
    '2.5–3.0\nIntermed.–\nSpecialist': ((d_valid >= 2.5) & (d_valid < 3.0)).sum(),
    '3.0–3.5\nSpecialist': ((d_valid >= 3.0) & (d_valid < 3.5)).sum(),
    '3.5–4.0\nAdvanced': ((d_valid >= 3.5) & (d_valid < 4.0)).sum(),
    '4.0+\nExpert': (d_valid >= 4.0).sum(),
}
bars1 = ax1.bar(range(len(diff_bins)), list(diff_bins.values()), color='#d6604d', alpha=0.85, edgecolor='white', label='Job Ad Count')
ax1.set_xticks(range(len(diff_bins)))
ax1.set_xticklabels(list(diff_bins.keys()), fontsize=8)
ax1.set_ylabel('Number of Job Advertisements')
ax1.set_ylim(0, 10800)
ax1.set_title('(a)  Skill Difficulty Distribution', fontweight='bold', pad=10)
for bar, val in zip(bars1, diff_bins.values()):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 120, f'{val:,}', ha='center', va='bottom', fontsize=9, fontweight='semibold')
ax1.legend(loc='upper right', frameon=True, fontsize=9.5)

# (b) Seniority
ax2 = fig.add_subplot(gs[0, 1])
sen_d = df.groupby('sen_cat')['D_raw'].mean().reindex(cats)
bars2 = ax2.bar(range(len(cats)), sen_d, color='#d6604d', alpha=0.85, edgecolor='white', label='Mean Skill Difficulty (1–5 scale)')
ax2.set_xticks(range(len(cats)))
ax2.set_xticklabels(cats, fontsize=9.5)
ax2.set_ylabel('Average Skill Difficulty (1–5 scale)')
ax2.set_ylim(0, 3.6)
ax2.set_title('(b)  Skill Complexity Across Job Hierarchy', fontweight='bold', pad=10)
for bar, val in zip(bars2, sen_d):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05, f'{val:.2f}', ha='center', va='bottom', fontsize=9.5, fontweight='semibold')
ax2.legend(loc='upper left', frameon=True, fontsize=9.5)

# (c) Time Trend
ax3 = fig.add_subplot(gs[1, 0])
q_d = df.groupby('quarter')['D_raw'].agg(['mean', 'count'])
q_d = q_d[q_d['count'] >= 50]
x_q = range(len(q_d))
ax3.plot(x_q, q_d['mean'], color='#d6604d', marker='o', linewidth=2, markersize=5, label='Quarterly Mean Difficulty')
z = np.polyfit(list(x_q), q_d['mean'], 1)
ax3.plot(x_q, np.poly1d(z)(list(x_q)), color='#2166ac', linestyle='--', linewidth=1.8, label=f'Linear Trend ({z[0]*4:.2f}/yr)')
step = 4
ax3.set_xticks(range(0, len(q_d), step))
ax3.set_xticklabels([q_d.index[i] for i in range(0, len(q_d), step)], fontsize=9)
ax3.set_ylabel('Mean Skill Difficulty')
ax3.set_ylim(2.1, 2.85)
ax3.legend(loc='upper right', frameon=True, fontsize=9.5)
ax3.set_title('(c)  Skill Difficulty Over Time (FY2021–FY2027)', fontweight='bold', pad=10)

# (d) Role Split
ax4 = fig.add_subplot(gs[1, 1])
role_d = df_roles.groupby('mapped_role')['D_raw'].mean()
plot_roles_d = pd.concat([role_d.sort_values().head(4), role_d.sort_values().tail(4)])
bars4 = ax4.barh(range(len(plot_roles_d)), plot_roles_d.values, color=['#f4a582']*4 + ['#d6604d']*4, alpha=0.85, edgecolor='white', height=0.65)
ax4.set_yticks(range(len(plot_roles_d)))
ax4.set_yticklabels(plot_roles_d.index, fontsize=9)
ax4.set_xlabel('Average Skill Difficulty (1–5 scale)')
ax4.set_xlim(0, 3.8)
ax4.set_title('(d)  Cognitive Complexity: Quants & Software vs Retail Sales', fontweight='bold', pad=10)
for bar, val in zip(bars4, plot_roles_d.values):
    ax4.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2, f'{val:.2f}', ha='left', va='center', fontsize=9, fontweight='semibold')
ax4.legend(handles=[Patch(facecolor='#d6604d', alpha=0.85, label='Quants, Systems & Data Leads (~3.0 Specialist)'),
                    Patch(facecolor='#f4a582', alpha=0.85, label='Frontline & Relationship Sales (~2.0 Basic-Intermed)')],
           loc='lower right', frameon=True, fontsize=9)

fig.savefig('cii_output/slide_component_difficulty.png', dpi=200, bbox_inches='tight', facecolor='#fcfcfc')
plt.close()

# ═══════════════════════════════════════════════════════════════════════
# 5. SLIDE: SKILL BREADTH (B)
# ═══════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(22, 13))
gs = GridSpec(2, 2, hspace=0.42, wspace=0.28, left=0.07, right=0.95, top=0.835, bottom=0.075)

fig.suptitle('Skill Breadth (B)', fontsize=22, fontweight='bold', y=0.965)
fig.text(0.5, 0.932, sample_str, ha='center', fontsize=11, color='#4a4a4a', fontweight='medium')

fig.text(0.5, 0.885,
         r'Formula:   $B = |\mathrm{Categories}(S_{\mathrm{req}})|$'
         r'     |     Measurement: Count of distinct domains out of 7 categories (Tech, Finance, Quant, Compliance, Ops, Mgmt, Soft Skills)',
         ha='center', va='center', fontsize=11.5, fontweight='medium', color='#1a2a40',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='#fef3e8', edgecolor='#f4a582', linewidth=1.2))

# (a) Dist
ax1 = fig.add_subplot(gs[0, 0])
b_counts = df['B_raw'].value_counts().sort_index()
breadth_labels = {0: '0\nNone', 1: '1', 2: '2', 3: '3', 4: '4', 5: '5', 6: '6', 7: '7'}
bars1 = ax1.bar(range(len(b_counts)), b_counts.values, color='#f4a582', alpha=0.85, edgecolor='white', label='Job Ad Count')
ax1.set_xticks(range(len(b_counts)))
ax1.set_xticklabels([breadth_labels.get(k, str(k)) for k in b_counts.index], fontsize=9)
ax1.set_ylabel('Number of Job Advertisements')
ax1.set_xlabel('Distinct Skill Categories')
ax1.set_ylim(0, 7500)
ax1.set_title('(a)  Skill Breadth Distribution', fontweight='bold', pad=10)
for bar, val in zip(bars1, b_counts.values):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 90, f'{val:,}', ha='center', va='bottom', fontsize=9, fontweight='semibold')
ax1.legend(loc='upper right', frameon=True, fontsize=9.5)

# (b) Seniority
ax2 = fig.add_subplot(gs[0, 1])
sen_b = df.groupby('sen_cat')['B_raw'].mean().reindex(cats)
bars2 = ax2.bar(range(len(cats)), sen_b, color='#f4a582', alpha=0.85, edgecolor='white', label='Mean Skill Categories (out of 7)')
ax2.set_xticks(range(len(cats)))
ax2.set_xticklabels(cats, fontsize=9.5)
ax2.set_ylabel('Skill Categories (out of 7)')
ax2.set_ylim(0, 3.4)
ax2.set_title('(b)  Skill Breadth Across Job Hierarchy', fontweight='bold', pad=10)
for bar, val in zip(bars2, sen_b):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05, f'{val:.2f}', ha='center', va='bottom', fontsize=9.5, fontweight='semibold')
ax2.legend(loc='upper left', frameon=True, fontsize=9.5)

# (c) Time Trend
ax3 = fig.add_subplot(gs[1, 0])
q_b = df.groupby('quarter')['B_raw'].agg(['mean', 'count'])
q_b = q_b[q_b['count'] >= 50]
x_q = range(len(q_b))
ax3.plot(x_q, q_b['mean'], color='#d6604d', marker='o', linewidth=2, markersize=5, label='Quarterly Mean Breadth')
z = np.polyfit(list(x_q), q_b['mean'], 1)
ax3.plot(x_q, np.poly1d(z)(list(x_q)), color='#2166ac', linestyle='--', linewidth=1.8, label=f'Linear Trend ({z[0]*4:.2f}/yr)')
step = 4
ax3.set_xticks(range(0, len(q_b), step))
ax3.set_xticklabels([q_b.index[i] for i in range(0, len(q_b), step)], fontsize=9)
ax3.set_ylabel('Mean Category Breadth')
ax3.set_ylim(1.5, 2.75)
ax3.legend(loc='upper right', frameon=True, fontsize=9.5)
ax3.set_title('(c)  Multi-Disciplinary Demand Over Time (FY2021–FY2027)', fontweight='bold', pad=10)

# (d) Role Split
ax4 = fig.add_subplot(gs[1, 1])
role_b = df_roles.groupby('mapped_role')['B_raw'].mean()
plot_roles_b = pd.concat([role_b.sort_values().head(4), role_b.sort_values().tail(4)])
bars4 = ax4.barh(range(len(plot_roles_b)), plot_roles_b.values, color=['#fed976']*4 + ['#f4a582']*4, alpha=0.85, edgecolor='white', height=0.65)
ax4.set_yticks(range(len(plot_roles_b)))
ax4.set_yticklabels(plot_roles_b.index, fontsize=9)
ax4.set_xlabel('Average Skill Breadth (Categories out of 7)')
ax4.set_xlim(0, 3.5)
ax4.set_title('(d)  Multi-Domain Roles: Risk & Tech Leads vs Single-Domain Sales', fontweight='bold', pad=10)
for bar, val in zip(bars4, plot_roles_b.values):
    ax4.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2, f'{val:.2f}', ha='left', va='center', fontsize=9, fontweight='semibold')
ax4.legend(handles=[Patch(facecolor='#f4a582', alpha=0.85, label='Cross-Domain Roles (Risk, Data, Leads ~2.7)'),
                    Patch(facecolor='#fed976', alpha=0.85, label='Single-Domain Roles (Sales & Collections ~0.8)')],
           loc='lower right', frameon=True, fontsize=9)

fig.savefig('cii_output/slide_component_breadth.png', dpi=200, bbox_inches='tight', facecolor='#fcfcfc')
plt.close()

# Synchronize with ppt_package/charts/
for name in ['education', 'experience', 'skills', 'difficulty', 'breadth']:
    src = f'cii_output/slide_component_{name}.png'
    dst = f'ppt_package/charts/slide_deepdive_{name}.png'
    shutil.copy2(src, dst)
    print(f"Copied → {dst}")

print("All 5 slides updated with dataset metadata banner!")
