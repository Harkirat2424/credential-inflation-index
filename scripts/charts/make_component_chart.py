"""
Generate improved CII Component Distributions chart — LANDSCAPE layout.
All 5 components, proper legends, level descriptions, formulas ONLY in boxes.
Numbers ON TOP of bars restored with clean formatting and proper headroom.
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import shutil

# ── Style ───────────────────────────────────────────────────────────────
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Georgia', 'Times New Roman'],
    'font.size': 10,
    'axes.titlesize': 12,
    'axes.labelsize': 10,
    'figure.facecolor': 'white',
    'axes.facecolor': '#fafafa',
    'axes.edgecolor': '#cccccc',
    'axes.grid': True,
    'grid.alpha': 0.3,
    'grid.linewidth': 0.5,
})

# ── Load data ───────────────────────────────────────────────────────────
df = pd.read_csv('cii_output/cii_job_level.csv')
N = len(df)

# ── Color palette ───────────────────────────────────────────────────────
colors = ['#2166ac', '#4393c3', '#92c5de', '#d6604d', '#f4a582']

# ── LANDSCAPE: 2 rows × 3 cols ─────────────────────────────────────────
fig = plt.figure(figsize=(22, 12))
gs = GridSpec(2, 3, hspace=0.40, wspace=0.26,
              left=0.05, right=0.97, top=0.90, bottom=0.07)

fig.suptitle('CII Sub-Component Distributions at the Job-Ad Level',
             fontsize=17, fontweight='bold', y=0.96)
fig.text(0.5, 0.925, f'N = {N:,} job advertisements  •  Indian Financial Services Sector  •  FY2021–FY2027',
         ha='center', fontsize=12, color='#555555')

# ═══════════════════════════════════════════════════════════════════════
# Panel (a): Education (E)
# ═══════════════════════════════════════════════════════════════════════
ax1 = fig.add_subplot(gs[0, 0])

edu_bins = {
    '0\nNone': (df['E_raw'] == 0).sum(),
    '1\nDiploma/\nHSC': ((df['E_raw'] >= 0.5) & (df['E_raw'] <= 1.5)).sum(),
    '2\nBachelor\'s': ((df['E_raw'] >= 1.75) & (df['E_raw'] <= 2.5)).sum(),
    '3\nMaster\'s/\nMBA': ((df['E_raw'] >= 2.75) & (df['E_raw'] <= 3.25)).sum(),
    '3.5\nCA/CFA/\nCPA': ((df['E_raw'] >= 3.5) & (df['E_raw'] <= 3.75)).sum(),
    '4+\nPh.D.': (df['E_raw'] >= 4.0).sum(),
}

bars1 = ax1.bar(range(len(edu_bins)), list(edu_bins.values()),
                color=colors[0], alpha=0.85, edgecolor='white', linewidth=0.8)
ax1.set_xticks(range(len(edu_bins)))
ax1.set_xticklabels(list(edu_bins.keys()), fontsize=9)
ax1.set_ylabel('Number of Job Ads')
ax1.set_ylim(0, 13500)
ax1.set_title('(a)  Education Level  (E)', fontweight='bold', pad=10)

for bar, val in zip(bars1, edu_bins.values()):
    if val > 0:
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 150,
                 f'{val:,}', ha='center', va='bottom', fontsize=8.5, color='#333333', fontweight='semibold')

ax1.text(0.97, 0.94,
         r'$E = E_{\mathrm{req}} + 0.5 \times E_{\mathrm{pref}}$',
         transform=ax1.transAxes, ha='right', va='top', fontsize=11,
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#e8f0fe', edgecolor='#aaa', alpha=0.9))

# ═══════════════════════════════════════════════════════════════════════
# Panel (b): Experience (X)
# ═══════════════════════════════════════════════════════════════════════
ax2 = fig.add_subplot(gs[0, 1])

exp_bins = {
    '0\nNone': (df['X_raw'] == 0).sum(),
    '1–2\nEntry': ((df['X_raw'] >= 1) & (df['X_raw'] <= 2)).sum(),
    '3–5\nJunior': ((df['X_raw'] >= 3) & (df['X_raw'] <= 5)).sum(),
    '6–10\nMid': ((df['X_raw'] >= 6) & (df['X_raw'] <= 10)).sum(),
    '11–15\nSenior': ((df['X_raw'] >= 11) & (df['X_raw'] <= 15)).sum(),
    '16–20\nVP/Lead': ((df['X_raw'] >= 16) & (df['X_raw'] <= 20)).sum(),
    '21+\nExecutive': (df['X_raw'] >= 21).sum(),
}

bars2 = ax2.bar(range(len(exp_bins)), list(exp_bins.values()),
                color=colors[1], alpha=0.85, edgecolor='white', linewidth=0.8)
ax2.set_xticks(range(len(exp_bins)))
ax2.set_xticklabels(list(exp_bins.keys()), fontsize=9)
ax2.set_ylabel('Number of Job Ads')
ax2.set_ylim(0, 12500)
ax2.set_title('(b)  Experience Required  (X)', fontweight='bold', pad=10)

for bar, val in zip(bars2, exp_bins.values()):
    if val > 0:
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 150,
                 f'{val:,}', ha='center', va='bottom', fontsize=8.5, color='#333333', fontweight='semibold')

ax2.text(0.97, 0.94,
         r'$X = X_{\mathrm{req}} + 0.5 \times X_{\mathrm{pref}}$',
         transform=ax2.transAxes, ha='right', va='top', fontsize=11,
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#e8f0fe', edgecolor='#aaa', alpha=0.9))

# ═══════════════════════════════════════════════════════════════════════
# Panel (c): Skill Count (S)
# ═══════════════════════════════════════════════════════════════════════
ax3 = fig.add_subplot(gs[0, 2])

skill_bins = {
    '0\nNone': (df['S_raw'] == 0).sum(),
    '1–2\nFew': ((df['S_raw'] >= 1) & (df['S_raw'] <= 2)).sum(),
    '3–5\nModerate': ((df['S_raw'] >= 3) & (df['S_raw'] <= 5)).sum(),
    '6–8\nMany': ((df['S_raw'] >= 6) & (df['S_raw'] <= 8)).sum(),
    '9–12\nHigh': ((df['S_raw'] >= 9) & (df['S_raw'] <= 12)).sum(),
    '13+\nVery High': (df['S_raw'] >= 13).sum(),
}

bars3 = ax3.bar(range(len(skill_bins)), list(skill_bins.values()),
                color=colors[2], alpha=0.85, edgecolor='white', linewidth=0.8)
ax3.set_xticks(range(len(skill_bins)))
ax3.set_xticklabels(list(skill_bins.keys()), fontsize=9)
ax3.set_ylabel('Number of Job Ads')
ax3.set_ylim(0, 8500)
ax3.set_title('(c)  Skill Count  (S)', fontweight='bold', pad=10)

for bar, val in zip(bars3, skill_bins.values()):
    if val > 0:
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 100,
                 f'{val:,}', ha='center', va='bottom', fontsize=8.5, color='#333333', fontweight='semibold')

ax3.text(0.97, 0.94,
         r'$S = S_{\mathrm{req}} + 0.5 \times S_{\mathrm{pref}}$',
         transform=ax3.transAxes, ha='right', va='top', fontsize=11,
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#e8f0fe', edgecolor='#aaa', alpha=0.9))

# ═══════════════════════════════════════════════════════════════════════
# Panel (d): Skill Difficulty (D)
# ═══════════════════════════════════════════════════════════════════════
ax4 = fig.add_subplot(gs[1, 0])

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

bars4 = ax4.bar(range(len(diff_bins)), list(diff_bins.values()),
                color=colors[3], alpha=0.85, edgecolor='white', linewidth=0.8)
ax4.set_xticks(range(len(diff_bins)))
ax4.set_xticklabels(list(diff_bins.keys()), fontsize=8)
ax4.set_ylabel('Number of Job Ads')
ax4.set_ylim(0, 10500)
ax4.set_title('(d)  Skill Difficulty  (D)', fontweight='bold', pad=10)

for bar, val in zip(bars4, diff_bins.values()):
    if val > 0:
        ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 120,
                 f'{val:,}', ha='center', va='bottom', fontsize=8.5, color='#333333', fontweight='semibold')

ax4.text(0.97, 0.94,
         r'$D = \frac{1}{|S_{\mathrm{req}}|} \sum_{s \in S_{\mathrm{req}}} d_s$',
         transform=ax4.transAxes, ha='right', va='top', fontsize=11,
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#fde8e8', edgecolor='#aaa', alpha=0.9))

# ═══════════════════════════════════════════════════════════════════════
# Panel (e): Skill Breadth (B)
# ═══════════════════════════════════════════════════════════════════════
ax5 = fig.add_subplot(gs[1, 1])

b_counts = df['B_raw'].value_counts().sort_index()
x_pos = list(range(len(b_counts)))
breadth_labels = {0: '0\nNone', 1: '1', 2: '2', 3: '3', 4: '4', 5: '5', 6: '6', 7: '7'}

bars5 = ax5.bar(x_pos, b_counts.values,
                color=colors[4], alpha=0.85, edgecolor='white', linewidth=0.8)
ax5.set_xticks(x_pos)
ax5.set_xticklabels([breadth_labels.get(k, str(k)) for k in b_counts.index], fontsize=9)
ax5.set_ylabel('Number of Job Ads')
ax5.set_xlabel('Number of Distinct Skill Categories')
ax5.set_ylim(0, 7200)
ax5.set_title('(e)  Skill Breadth  (B)', fontweight='bold', pad=10)

for bar, val in zip(bars5, b_counts.values):
    if val > 0:
        ax5.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 90,
                 f'{val:,}', ha='center', va='bottom', fontsize=8.5, color='#333333', fontweight='semibold')

ax5.text(0.97, 0.94,
         r'$B = |\mathrm{Categories}(S_{\mathrm{req}})|$',
         transform=ax5.transAxes, ha='right', va='top', fontsize=11,
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#fef3e8', edgecolor='#aaa', alpha=0.9))

# ═══════════════════════════════════════════════════════════════════════
# Panel (f): Reference Card
# ═══════════════════════════════════════════════════════════════════════
ax6 = fig.add_subplot(gs[1, 2])
ax6.axis('off')

legend_text = (
    "CII Construction Reference\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    "Education Levels (E)\n"
    "  0 = Not mentioned  │  1 = Diploma/HSC\n"
    "  2 = Bachelor's        │  3 = Master's/MBA\n"
    "  3.5 = CA/CFA/CPA  │  4 = Ph.D.\n"
    "  Formula: E_req + 0.5 × E_pref\n\n"
    "Experience (X)\n"
    "  Formula: X_req + 0.5 × X_pref\n\n"
    "Skill Count (S)\n"
    "  Formula: S_req + 0.5 × S_pref\n\n"
    "Difficulty Taxonomy (D)\n"
    "  1 = Basic  │  2 = Intermediate\n"
    "  3 = Specialist │ 4 = Advanced │ 5 = Expert\n"
    "  Formula: mean(difficulty) of req. skills\n\n"
    "Skill Breadth (B)\n"
    "  7 categories: Technical, Financial,\n"
    "  Analytical, Regulatory, Operations,\n"
    "  Management, Communication\n"
    "  Formula: count(distinct categories)\n\n"
    "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    "CII = Σ z-scores of (E, X, S, D, B)\n"
    "z-scored within seniority × year group"
)

ax6.text(0.05, 0.98, legend_text, transform=ax6.transAxes,
         fontsize=10, fontfamily='monospace', verticalalignment='top',
         bbox=dict(boxstyle='round,pad=0.6', facecolor='#f8f8f0',
                   edgecolor='#999', alpha=0.95))

# ── Save ────────────────────────────────────────────────────────────────
out_path = 'cii_output/chart_component_distributions.png'
fig.savefig(out_path, dpi=200, bbox_inches='tight', facecolor='white')
plt.close()
print(f'Saved → {out_path}')

shutil.copy2(out_path, 'ppt_package/charts/slide06_component_distributions.png')
print(f'Copied → ppt_package/charts/slide06_component_distributions.png')
