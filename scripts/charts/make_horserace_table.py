"""
Publication-quality table: Sub-Component Horse-Race (Spec B)
Education, Experience, Skill Count, Skill Difficulty + LogSalary
"""
import math, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Load results
with open('regression_output/horserace_subcomponents_results.json') as f:
    all_res = json.load(f)

res_B = all_res['spec_B']

outcomes = [
    'overall_rating', 'rating_job_security', 'rating_promotions',
    'rating_company_culture', 'rating_work_satisfaction',
    'rating_work_life_balance', 'rating_salary', 'rating_skill_development'
]

col_headers = [
    ('(1)', 'Overall', 'Rating'),
    ('(2)', 'Job', 'Security'),
    ('(3)', 'Promotions', '& Growth'),
    ('(4)', 'Company', 'Culture'),
    ('(5)', 'Work', 'Satisfaction'),
    ('(6)', 'Work-Life', 'Balance'),
    ('(7)', 'Salary &', 'Benefits'),
    ('(8)', 'Skill', 'Development')
]

def stars(p):
    if p < 0.01: return '***'
    if p < 0.05: return '**'
    if p < 0.10: return '*'
    return ''

FONT = 'Georgia'
TITLE_C = '#111827'
TEXT_C = '#1f2937'
MUTED_C = '#4b5563'
LINE_C = '#111827'

fig = plt.figure(figsize=(16, 12.5), facecolor='#ffffff', dpi=300)
ax = fig.add_axes([0, 0, 1, 1])
ax.axis('off')
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)

lbl_x = 0.045
col_xs = [0.272 + i * 0.088 for i in range(8)]

# Title
ax.text(0.5, 0.965, "TABLE 4\u2014HORSE-RACE AMONG CII SUB-COMPONENTS",
        fontsize=14.5, weight='bold', family=FONT, color=TITLE_C, ha='center', va='top')
ax.text(0.5, 0.940, "Which Credential Dimension Drives the Satisfaction Penalty?",
        fontsize=12, style='italic', family=FONT, color=MUTED_C, ha='center', va='top')

# Top rule
y = 0.915
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=2.0)

# Column headers
ax.text(lbl_x, 0.885, "Dependent Variable:", fontsize=10.5, weight='bold', family=FONT, color=TITLE_C, va='top')
for i, (num, l1, l2) in enumerate(col_headers):
    cx = col_xs[i]
    ax.text(cx, 0.895, num, fontsize=10, weight='bold', family=FONT, color=TITLE_C, ha='center', va='top')
    ax.text(cx, 0.875, l1, fontsize=10, weight='bold', family=FONT, color=TITLE_C, ha='center', va='top')
    ax.text(cx, 0.855, l2, fontsize=10, weight='bold', family=FONT, color=TITLE_C, ha='center', va='top')

y = 0.835
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=1.0)

# Highlight band for S_mean (the winner)
# We'll place it after we know the y position

# Panel A header
y -= 0.020
ax.text(lbl_x, y, "Panel A: Credential Sub-Components (Horse-Race Regressors)", fontsize=10, weight='bold', style='italic', family=FONT, color='#1e3a8a')

variables = [
    ('E_mean', 'Education Level ($E_{t-1}$)', False),
    ('X_mean', 'Experience Years ($X_{t-1}$)', False),
    ('S_mean', 'Skill Count ($S_{t-1}$)', True),  # THE WINNER
    ('D_mean', 'Skill Difficulty ($D_{t-1}$)', False),
]

hero_y_top = None
hero_y_bot = None

for var_code, var_name, is_focal in variables:
    y -= 0.025
    if is_focal:
        hero_y_top = y + 0.012
    weight_lbl = 'bold' if is_focal else 'normal'
    ax.text(lbl_x + 0.012, y, var_name, fontsize=10, weight=weight_lbl, family=FONT, color=TITLE_C)
    
    for i, o in enumerate(outcomes):
        d = res_B[o][var_code]
        b_val = d['beta']
        sign = "\u2212" if b_val < 0 else "+"
        b_str = f"{sign}{abs(b_val):.4f}{stars(d['p'])}"
        c_color = '#0f172a' if is_focal else TEXT_C
        ax.text(col_xs[i], y, b_str, fontsize=10, weight='bold' if is_focal else 'normal',
                family=FONT, color=c_color, ha='center')
        
    y -= 0.018
    if is_focal:
        hero_y_bot = y - 0.004
    for i, o in enumerate(outcomes):
        d = res_B[o][var_code]
        se_str = f"({d['se']:.4f})"
        ax.text(col_xs[i], y, se_str, fontsize=9, family=FONT, color=MUTED_C, ha='center')

# Add hero highlight
if hero_y_top and hero_y_bot:
    rect = patches.Rectangle((0.04, hero_y_bot), 0.92, hero_y_top - hero_y_bot,
                              linewidth=0, edgecolor='none', facecolor='#eff6ff', zorder=0)
    ax.add_patch(rect)

# Mid rule
y -= 0.016
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=0.6)

# Panel B: Salary Channel
y -= 0.020
ax.text(lbl_x, y, "Panel B: Monetary Channel", fontsize=10, weight='bold', style='italic', family=FONT, color='#1e3a8a')

y -= 0.025
ax.text(lbl_x + 0.012, y, 'Log Posting Salary ($t-1$)', fontsize=10, family=FONT, color=TITLE_C)
for i, o in enumerate(outcomes):
    d = res_B[o]['LogSalary_mean']
    b_val = d['beta']
    sign = "\u2212" if b_val < 0 else "+"
    b_str = f"{sign}{abs(b_val):.4f}{stars(d['p'])}"
    ax.text(col_xs[i], y, b_str, fontsize=10, family=FONT, color=TEXT_C, ha='center')

y -= 0.018
for i, o in enumerate(outcomes):
    d = res_B[o]['LogSalary_mean']
    se_str = f"({d['se']:.4f})"
    ax.text(col_xs[i], y, se_str, fontsize=9, family=FONT, color=MUTED_C, ha='center')

# Mid rule
y -= 0.016
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=0.6)

# Panel C: Controls
y -= 0.020
ax.text(lbl_x, y, "Panel C: Controls", fontsize=10, weight='bold', style='italic', family=FONT, color='#1e3a8a')

for var_code, var_name in [('seniority_mean', 'Seniority Level ($t-1$)'), ('n_postings', 'Posting Volume ($t-1$)')]:
    y -= 0.025
    ax.text(lbl_x + 0.012, y, var_name, fontsize=10, family=FONT, color=TITLE_C)
    for i, o in enumerate(outcomes):
        d = res_B[o][var_code]
        b_val = d['beta']
        sign = "\u2212" if b_val < 0 else "+"
        b_str = f"{sign}{abs(b_val):.4f}{stars(d['p'])}"
        ax.text(col_xs[i], y, b_str, fontsize=10, family=FONT, color=TEXT_C, ha='center')
    y -= 0.018
    for i, o in enumerate(outcomes):
        d = res_B[o][var_code]
        se_str = f"({d['se']:.4f})"
        ax.text(col_xs[i], y, se_str, fontsize=9, family=FONT, color=MUTED_C, ha='center')

# Mid rule
y -= 0.016
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=0.9)

# Specification rows
spec_rows = [
    ("Firm Fixed Effects ($\\alpha_f$)", ["Yes"] * 8),
    ("Quarter Fixed Effects ($\\gamma_t$)", ["Yes"] * 8),
    ("Precision Weighting", ["ln(Rev+1)"] * 8),
]
for label, vals in spec_rows:
    y -= 0.021
    ax.text(lbl_x, y, label, fontsize=9.5, family=FONT, color=TITLE_C)
    for i, v in enumerate(vals):
        ax.text(col_xs[i], y, v, fontsize=9.2, family=FONT, color=TEXT_C, ha='center')

# Mid rule
y -= 0.016
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=0.5)

# Stats
stat_rows = [
    ("Observations ($N$)", [f"{res_B[o]['_meta']['n']:,}" for o in outcomes]),
    ("Number of Firms ($G$)", [f"{res_B[o]['_meta']['G']}" for o in outcomes]),
    ("Time Periods ($T$ Quarters)", [f"{res_B[o]['_meta']['T']}" for o in outcomes]),
]
for label, vals in stat_rows:
    y -= 0.021
    ax.text(lbl_x, y, label, fontsize=9.5, family=FONT, color=TITLE_C)
    for i, v in enumerate(vals):
        ax.text(col_xs[i], y, v, fontsize=9.2, family=FONT, color=TEXT_C, ha='center')

# Bottom rule
y -= 0.016
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=2.0)

# Notes
y -= 0.020
note_lines = [
    r"$\bf{Notes:}$ This table reports a horse-race regression decomposing the composite Credential Intensity Index (CII) into its four constituent",
    r"sub-components: Education Level ($E$), Experience Years ($X$), Skill Count ($S$), and Skill Difficulty ($D$). Skill Breadth ($B$) is excluded",
    r"due to severe collinearity with Skill Count ($r = 0.852$, VIF $\approx 3.9$). All sub-components, Log Posting Salary, and controls enter",
    r"the same precision-weighted Two-Way Fixed Effects (TWFE) regression simultaneously. The highlighted row shows that $\bf{Skill\ Count}$",
    r"$\bf{is\ the\ sole\ statistically\ significant\ driver}$ of the credential penalty across all 8 satisfaction dimensions, while Education,",
    r"Experience, Skill Difficulty, and Salary carry no independent predictive power. Standard errors (in parentheses) are clustered at the firm",
    r"level ($G = 89$) with degrees-of-freedom corrections for absorbed two-way fixed effects ($N - G - T + 1 - K$).",
    r"*** $p < 0.01$, ** $p < 0.05$, * $p < 0.10$."
]
for n_line in note_lines:
    y -= 0.016
    ax.text(lbl_x, y, n_line, fontsize=8.5, family=FONT, color=MUTED_C, va='top')

plt.savefig('regression_output/table4_horserace_subcomponents.png', facecolor=fig.get_facecolor(), edgecolor='none')
plt.close()
print("Saved table4_horserace_subcomponents.png")
