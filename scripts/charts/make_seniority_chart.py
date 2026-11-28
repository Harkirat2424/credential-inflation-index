"""
Generate improved Credential Intensity by Seniority chart — LANDSCAPE layout.
All 5 sub-components (E, X, S, D, B) + Composite CII across the job hierarchy.
Numbers ON TOP of bars restored with clean formatting and headroom.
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

def map_seniority(s):
    if s == 1: return 'Entry /\nJunior'
    elif s == 2: return 'Mid-\nLevel'
    elif s == 3: return 'Senior'
    elif s == 4: return 'Manager /\nDirector'
    elif s >= 5: return 'Executive /\nVP'
    return None

df['sen_cat'] = df['seniority'].apply(map_seniority)
cats = ['Entry /\nJunior', 'Mid-\nLevel', 'Senior', 'Manager /\nDirector', 'Executive /\nVP']

agg = df.groupby('sen_cat')[['E_raw', 'X_raw', 'S_raw', 'D_raw', 'B_raw', 'CII']].mean().reindex(cats)

# ── Color palette ───────────────────────────────────────────────────────
colors = ['#2166ac', '#4393c3', '#92c5de', '#d6604d', '#f4a582', '#2c7fb8']

# ── LANDSCAPE: 2 rows × 3 cols ─────────────────────────────────────────
fig = plt.figure(figsize=(22, 12))
gs = GridSpec(2, 3, hspace=0.40, wspace=0.26,
              left=0.05, right=0.97, top=0.90, bottom=0.07)

fig.suptitle('How Credentials Change Across the Job Hierarchy',
             fontsize=17, fontweight='bold', y=0.96)
fig.text(0.5, 0.925, f'Average Credential Requirements by Seniority Tier  •  N = {N:,} Job Ads  •  Indian Financial Services',
         ha='center', fontsize=12, color='#555555')

x_pos = range(len(cats))

# ═══════════════════════════════════════════════════════════════════════
# Panel (a): Education Level (E)
# ═══════════════════════════════════════════════════════════════════════
ax1 = fig.add_subplot(gs[0, 0])
bars1 = ax1.bar(x_pos, agg['E_raw'], color=colors[0], alpha=0.85, edgecolor='white', linewidth=0.8)
ax1.set_xticks(x_pos)
ax1.set_xticklabels(cats, fontsize=9.5)
ax1.set_ylabel('Degree Hierarchy Score (0–4)')
ax1.set_ylim(0, 1.95)
ax1.set_title('(a)  Education Level  (E)', fontweight='bold', pad=10)

for bar, val in zip(bars1, agg['E_raw']):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.03,
             f'{val:.2f}', ha='center', va='bottom', fontsize=9.5, color='#333333', fontweight='semibold')

ax1.text(0.97, 0.94,
         r'$E = E_{\mathrm{req}} + 0.5 \times E_{\mathrm{pref}}$',
         transform=ax1.transAxes, ha='right', va='top', fontsize=11,
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#e8f0fe', edgecolor='#aaa', alpha=0.9))

# ═══════════════════════════════════════════════════════════════════════
# Panel (b): Experience Required (X)
# ═══════════════════════════════════════════════════════════════════════
ax2 = fig.add_subplot(gs[0, 1])
bars2 = ax2.bar(x_pos, agg['X_raw'], color=colors[1], alpha=0.85, edgecolor='white', linewidth=0.8)
ax2.set_xticks(x_pos)
ax2.set_xticklabels(cats, fontsize=9.5)
ax2.set_ylabel('Required Experience (Years)')
ax2.set_ylim(0, 8.2)
ax2.set_title('(b)  Experience Required  (X)', fontweight='bold', pad=10)

for bar, val in zip(bars2, agg['X_raw']):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.12,
             f'{val:.1f}y', ha='center', va='bottom', fontsize=9.5, color='#333333', fontweight='semibold')

ax2.text(0.97, 0.94,
         r'$X = X_{\mathrm{req}} + 0.5 \times X_{\mathrm{pref}}$',
         transform=ax2.transAxes, ha='right', va='top', fontsize=11,
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#e8f0fe', edgecolor='#aaa', alpha=0.9))

# ═══════════════════════════════════════════════════════════════════════
# Panel (c): Skill Count (S)
# ═══════════════════════════════════════════════════════════════════════
ax3 = fig.add_subplot(gs[0, 2])
bars3 = ax3.bar(x_pos, agg['S_raw'], color=colors[2], alpha=0.85, edgecolor='white', linewidth=0.8)
ax3.set_xticks(x_pos)
ax3.set_xticklabels(cats, fontsize=9.5)
ax3.set_ylabel('Number of Distinct Skills Demanded')
ax3.set_ylim(0, 6.0)
ax3.set_title('(c)  Skill Count  (S)', fontweight='bold', pad=10)

for bar, val in zip(bars3, agg['S_raw']):
    ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.09,
             f'{val:.1f}', ha='center', va='bottom', fontsize=9.5, color='#333333', fontweight='semibold')

ax3.text(0.97, 0.94,
         r'$S = S_{\mathrm{req}} + 0.5 \times S_{\mathrm{pref}}$',
         transform=ax3.transAxes, ha='right', va='top', fontsize=11,
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#e8f0fe', edgecolor='#aaa', alpha=0.9))

# ═══════════════════════════════════════════════════════════════════════
# Panel (d): Skill Difficulty (D)
# ═══════════════════════════════════════════════════════════════════════
ax4 = fig.add_subplot(gs[1, 0])
bars4 = ax4.bar(x_pos, agg['D_raw'], color=colors[3], alpha=0.85, edgecolor='white', linewidth=0.8)
ax4.set_xticks(x_pos)
ax4.set_xticklabels(cats, fontsize=9.5)
ax4.set_ylabel('Average Skill Difficulty (1–5 scale)')
ax4.set_ylim(0, 3.4)
ax4.set_title('(d)  Skill Difficulty  (D)', fontweight='bold', pad=10)

for bar, val in zip(bars4, agg['D_raw']):
    ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
             f'{val:.2f}', ha='center', va='bottom', fontsize=9.5, color='#333333', fontweight='semibold')

ax4.text(0.97, 0.94,
         r'$D = \frac{1}{|S_{\mathrm{req}}|} \sum_{s \in S_{\mathrm{req}}} d_s$',
         transform=ax4.transAxes, ha='right', va='top', fontsize=11,
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#fde8e8', edgecolor='#aaa', alpha=0.9))

# ═══════════════════════════════════════════════════════════════════════
# Panel (e): Skill Breadth (B)
# ═══════════════════════════════════════════════════════════════════════
ax5 = fig.add_subplot(gs[1, 1])
bars5 = ax5.bar(x_pos, agg['B_raw'], color=colors[4], alpha=0.85, edgecolor='white', linewidth=0.8)
ax5.set_xticks(x_pos)
ax5.set_xticklabels(cats, fontsize=9.5)
ax5.set_ylabel('Skill Categories (out of 7)')
ax5.set_ylim(0, 3.2)
ax5.set_title('(e)  Skill Breadth  (B)', fontweight='bold', pad=10)

for bar, val in zip(bars5, agg['B_raw']):
    ax5.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
             f'{val:.2f}', ha='center', va='bottom', fontsize=9.5, color='#333333', fontweight='semibold')

ax5.text(0.97, 0.94,
         r'$B = |\mathrm{Categories}(S_{\mathrm{req}})|$',
         transform=ax5.transAxes, ha='right', va='top', fontsize=11,
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#fef3e8', edgecolor='#aaa', alpha=0.9))

# ═══════════════════════════════════════════════════════════════════════
# Panel (f): Composite Credential Intensity Index (CII)
# ═══════════════════════════════════════════════════════════════════════
ax6 = fig.add_subplot(gs[1, 2])
bar_colors = ['#d73027' if v < 0 else '#1a9850' for v in agg['CII']]
bars6 = ax6.bar(x_pos, agg['CII'], color=bar_colors, alpha=0.85, edgecolor='white', linewidth=0.8)
ax6.axhline(0, color='#666666', linestyle='--', linewidth=0.8)
ax6.set_xticks(x_pos)
ax6.set_xticklabels(cats, fontsize=9.5)
ax6.set_ylabel('Composite CII (Standardized Z-Score)')
ax6.set_ylim(-0.18, 0.24)
ax6.set_title('(f)  Overall Credential Intensity Index  (CII)', fontweight='bold', pad=10)

for bar, val in zip(bars6, agg['CII']):
    va_align = 'bottom' if val >= 0 else 'top'
    offset = 0.008 if val >= 0 else -0.008
    sign_str = f'+{val:.2f}' if val > 0 else f'{val:.2f}'
    ax6.text(bar.get_x() + bar.get_width()/2, val + offset,
             sign_str, ha='center', va=va_align, fontsize=9.5, color='#333333', fontweight='semibold')

ax6.text(0.97, 0.94,
         r'$\mathrm{CII} = \frac{1}{5} \sum Z_k$',
         transform=ax6.transAxes, ha='right', va='top', fontsize=11,
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#e8f4f8', edgecolor='#aaa', alpha=0.9))

# ── Save ────────────────────────────────────────────────────────────────
out_path = 'cii_output/chart_cii_by_seniority.png'
fig.savefig(out_path, dpi=200, bbox_inches='tight', facecolor='white')
plt.close()
print(f'Saved → {out_path}')

shutil.copy2(out_path, 'regression_output/chart_cii_by_seniority.png')
shutil.copy2(out_path, 'ppt_package/charts/slide07_cii_by_seniority.png')
print(f'Copied → ppt_package/charts/slide07_cii_by_seniority.png')
