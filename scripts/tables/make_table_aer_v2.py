import math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Load panel & compute
P = pd.read_csv('regression_output/clean_merged_panel.csv')
if 'quarter_rev' in P.columns:
    P['quarter'] = P['quarter_rev']
P['w_reviews'] = np.log(P['review_count_in_period'] + 1)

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

xcols = ['CII_mean', 'LogSalary_mean', 'seniority_mean', 'n_postings']

def run_model3_all(pdf, yvar, xcols, wcol='w_reviews'):
    cols = [yvar] + xcols + ['company_id', 'quarter', wcol]
    df = pdf[cols].dropna().copy()
    firm_ids, firm_map = pd.factorize(df['company_id'])
    quarter_ids, q_map = pd.factorize(df['quarter'])
    G = len(firm_map)
    T = len(q_map)
    n = len(df)
    
    w = df[wcol].values.astype(float)
    w = w / w.mean()
    
    def demean_twfe(v, w, f_ids, q_ids, G, T, tol=1e-8, max_iter=200):
        val = v.astype(float).copy()
        for it in range(max_iter):
            old = val.copy()
            for g in range(G):
                m = f_ids == g
                if np.any(m): val[m] -= np.average(val[m], weights=w[m])
            for t in range(T):
                m = q_ids == t
                if np.any(m): val[m] -= np.average(val[m], weights=w[m])
            if np.max(np.abs(val - old)) < tol: break
        return val, it

    y_dm, _ = demean_twfe(df[yvar].values, w, firm_ids, quarter_ids, G, T)
    X_dm = np.zeros((n, len(xcols)))
    for j, c in enumerate(xcols):
        X_dm[:, j], _ = demean_twfe(df[c].values, w, firm_ids, quarter_ids, G, T)
        
    W = np.diag(w)
    XtWX = X_dm.T @ W @ X_dm
    XtWX_inv = np.linalg.inv(XtWX)
    beta = XtWX_inv @ (X_dm.T @ W @ y_dm)
    resid = y_dm - X_dm @ beta
    
    k = len(xcols)
    meat = np.zeros((k, k))
    for g in range(G):
        m = firm_ids == g
        Xg = X_dm[m] * w[m, None]
        eg = resid[m]
        score = Xg.T @ eg
        meat += np.outer(score, score)
        
    dof = max(n - G - T + 1 - k, 1)
    correction = (G / (G - 1)) * ((n - 1) / dof)
    V = correction * XtWX_inv @ meat @ XtWX_inv
    se = np.sqrt(np.maximum(np.diag(V), 0))
    
    tss = np.sum(w * (y_dm - np.average(y_dm, weights=w))**2)
    rss = np.sum(w * resid**2)
    r2w = 1 - rss / tss if tss > 0 else 0
    
    out = {}
    for j, c in enumerate(xcols):
        t = beta[j] / se[j]
        p = math.erfc(abs(t) / math.sqrt(2))
        out[c] = {'beta': beta[j], 'se': se[j], 't': t, 'p': p}
    out['r2w'] = r2w
    out['n'] = n
    out['G'] = G
    out['T'] = T
    out['mean'] = float(df[yvar].mean())
    out['std'] = float(df[yvar].std())
    return out

res_dict = {o: run_model3_all(P, o, xcols) for o in outcomes}

# Read clean p_bh
r_clean = pd.read_csv('regression_output/clean_regression_results.csv')
r_m3 = r_clean[(r_clean['model'] == 'TWFE_weighted') & (r_clean['x_var'] == 'CII_mean')]
bh_dict = dict(zip(r_m3['outcome'], r_m3['p_bh']))

def stars(p):
    if p < 0.01: return '***'
    if p < 0.05: return '**'
    if p < 0.10: return '*'
    return ''

# Plot AER Table - Compact, ultra-crisp proportions
# 14.5 x 10 inches at 300 dpi
fig = plt.figure(figsize=(15, 10.5), facecolor='#ffffff', dpi=300)
ax = fig.add_axes([0, 0, 1, 1])
ax.axis('off')

FONT_FAMILY = 'Georgia'
TITLE_COLOR = '#111827'
TEXT_COLOR = '#1f2937'
MUTED_COLOR = '#4b5563'
LINE_COLOR = '#111827'
TINT_BG = '#f8fafc'

# Positions
lbl_x = 0.045
col_xs = [0.270 + i * 0.089 for i in range(8)]

# Subtle tint behind the hero variable row (CII)
rect_hero = patches.Rectangle((0.04, 0.706), 0.92, 0.056, linewidth=0, edgecolor='none', facecolor='#f1f5f9', zorder=0)
ax.add_patch(rect_hero)

# 1. Header Titles
ax.text(0.5, 0.965, "TABLE 3\u2014CREDENTIAL INTENSITY AND WORKPLACE SATISFACTION DIMENSIONS",
        fontsize=14.5, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')
ax.text(0.5, 0.938, "Baseline Precision-Weighted Two-Way Fixed Effects (TWFE) Estimates",
        fontsize=12, style='italic', family=FONT_FAMILY, color=MUTED_COLOR, ha='center', va='top')

# Top rule
y_top_rule = 0.912
ax.plot([0.04, 0.96], [y_top_rule, y_top_rule], color=LINE_COLOR, lw=2.0)

# Table Header
ax.text(lbl_x, 0.880, "Dependent Variable:", fontsize=11, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, va='top')

for i, (c_num, c_l1, c_l2) in enumerate(col_headers):
    cx = col_xs[i]
    ax.text(cx, 0.892, c_num, fontsize=10.5, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')
    ax.text(cx, 0.870, c_l1, fontsize=10.5, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')
    ax.text(cx, 0.850, c_l2, fontsize=10.5, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')

# Header bottom rule
y_hdr_rule = 0.832
ax.plot([0.04, 0.96], [y_hdr_rule, y_hdr_rule], color=LINE_COLOR, lw=1.0)

# Independent variables
variables_to_display = [
    ('CII_mean', 'Credential Intensity ($CII_{t-1}$)', True),
    ('LogSalary_mean', 'Log Posting Salary ($t-1$)', False),
    ('seniority_mean', 'Seniority Level ($t-1$)', False),
    ('n_postings', 'Posting Volume ($t-1$)', False)
]

y_curr = 0.812
ax.text(lbl_x, y_curr, "Independent Variables", fontsize=10.5, weight='bold', style='italic', family=FONT_FAMILY, color=TITLE_COLOR)

for var_code, var_name, is_focal in variables_to_display:
    y_curr -= 0.026
    weight_lbl = 'bold' if is_focal else 'normal'
    ax.text(lbl_x + 0.012, y_curr, var_name, fontsize=10.5, weight=weight_lbl, family=FONT_FAMILY, color=TITLE_COLOR)
    
    # Beta values
    for i, o in enumerate(outcomes):
        d = res_dict[o][var_code]
        b_val = d['beta']
        sign = "\u2212" if b_val < 0 else "+" if not is_focal else ""
        b_str = f"{sign}{abs(b_val):.4f}{stars(d['p'])}"
        c_color = '#0f172a' if is_focal else TEXT_COLOR
        ax.text(col_xs[i], y_curr, b_str, fontsize=10.5, weight='bold' if is_focal else 'normal',
                family=FONT_FAMILY, color=c_color, ha='center')
        
    y_curr -= 0.019
    # Standard error row
    for i, o in enumerate(outcomes):
        d = res_dict[o][var_code]
        se_str = f"({d['se']:.4f})"
        ax.text(col_xs[i], y_curr, se_str, fontsize=9.8, family=FONT_FAMILY, color=MUTED_COLOR, ha='center')

# Mid rule
y_curr -= 0.018
ax.plot([0.04, 0.96], [y_curr, y_curr], color=LINE_COLOR, lw=0.9)

# Fixed Effects & Specification
spec_rows = [
    ("Firm Fixed Effects ($\\alpha_f$)", ["Yes"] * 8),
    ("Quarter Fixed Effects ($\\gamma_t$)", ["Yes"] * 8),
    ("Time-Varying Controls", ["Yes"] * 8),
    ("Precision Weighting", ["ln(Rev+1)"] * 8),
]

for label, vals in spec_rows:
    y_curr -= 0.021
    ax.text(lbl_x, y_curr, label, fontsize=10, family=FONT_FAMILY, color=TITLE_COLOR)
    for i, v in enumerate(vals):
        ax.text(col_xs[i], y_curr, v, fontsize=9.8, family=FONT_FAMILY, color=TEXT_COLOR, ha='center')

# Mid rule
y_curr -= 0.018
ax.plot([0.04, 0.96], [y_curr, y_curr], color=LINE_COLOR, lw=0.6)

# Summary Statistics
stat_rows = [
    ("Observations ($N$)", [f"{res_dict[o]['n']:,}" for o in outcomes]),
    ("Number of Firms ($G$)", [f"{res_dict[o]['G']}" for o in outcomes]),
    ("Time Periods ($T$ Quarters)", [f"{res_dict[o]['T']}" for o in outcomes]),
    ("Dependent Variable Mean", [f"{res_dict[o]['mean']:.2f}" for o in outcomes]),
    ("Dependent Variable Std. Dev.", [f"{res_dict[o]['std']:.2f}" for o in outcomes]),
    ("Within $R^2$ ($R^2_{\\text{within}}$)", [f"{res_dict[o]['r2w']:.4f}" for o in outcomes]),
    ("Raw $p$-value ($CII$)", [f"{res_dict[o]['CII_mean']['p']:.4f}" for o in outcomes]),
    ("BH FDR Adjusted $q$-value", [f"{bh_dict.get(o, np.nan):.4f}" for o in outcomes])
]

for label, vals in stat_rows:
    y_curr -= 0.021
    is_fdr = ("BH FDR" in label)
    weight_stat = 'bold' if is_fdr else 'normal'
    color_stat = '#000000' if is_fdr else TITLE_COLOR
    ax.text(lbl_x, y_curr, label, fontsize=10, weight=weight_stat, family=FONT_FAMILY, color=color_stat)
    for i, v in enumerate(vals):
        ax.text(col_xs[i], y_curr, v, fontsize=9.8, weight=weight_stat, family=FONT_FAMILY, color=color_stat, ha='center')

# Bottom rule
y_curr -= 0.018
ax.plot([0.04, 0.96], [y_curr, y_curr], color=LINE_COLOR, lw=2.0)

# Notes block
y_curr -= 0.022
note_lines = [
    r"$\bf{Notes:}$ This table reports baseline precision-weighted Two-Way Fixed Effects (TWFE) estimates evaluating the impact of lagged job advertisement",
    r"credential intensity ($CII_{t-1}$) on employee workplace satisfaction across eight standardized dimensions from AmbitionBox (1–5 star rating scale).",
    r"The sample consists of an unbalanced panel of 119 verified Indian financial institutions (89 active in the regression panel) observed across",
    r"26 fiscal quarters (2019Q1–2025Q2), yielding $N = 1,122$ firm-quarter cells. All models are estimated via exact iterative Frisch-Waugh-Lovell",
    r"double-demeaning until numerical convergence (tolerance $10^{-8}$). Observations are weighted by $\ln(\text{review\_count} + 1)$ to downweight noisy,",
    r"low-volume quarters and correct for heteroskedasticity. Standard errors in parentheses are clustered at the firm level ($G = 89$) and incorporate",
    r"finite-sample degrees-of-freedom corrections ($N - G - T + 1 - K$). Benjamini-Hochberg (1995) false discovery rate (FDR) adjusted $q$-values",
    r"correct for multiple hypothesis testing across all eight satisfaction dimensions.",
    r"*** $p < 0.01$, ** $p < 0.05$, * $p < 0.10$."
]

for n_line in note_lines:
    y_curr -= 0.016
    ax.text(lbl_x, y_curr, n_line, fontsize=8.8, family=FONT_FAMILY, color=MUTED_COLOR, va='top')

plt.savefig('regression_output/table3_model3_aer_columns.png', facecolor=fig.get_facecolor(), edgecolor='none')
plt.close()
print("Saved table3_model3_aer_columns.png v2 cleanly.")
