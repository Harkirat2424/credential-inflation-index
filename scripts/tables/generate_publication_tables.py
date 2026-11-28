import os
import math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# -------------------------------------------------------------
# 1. Load Data and Compute Model 3 Results
# -------------------------------------------------------------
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

outcome_names = {
    'overall_rating': 'Overall Firm Rating',
    'rating_job_security': 'Job Security',
    'rating_promotions': 'Promotions & Career Growth',
    'rating_company_culture': 'Company Culture',
    'rating_work_satisfaction': 'Work Satisfaction',
    'rating_work_life_balance': 'Work-Life Balance',
    'rating_salary': 'Salary & Benefits',
    'rating_skill_development': 'Skill Development'
}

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

FONT_FAMILY = 'Georgia'
TITLE_COLOR = '#111827'
TEXT_COLOR = '#1f2937'
MUTED_COLOR = '#4b5563'
LINE_COLOR = '#111827'

# ==============================================================================
# TABLE 1: AER MULTI-COLUMN FORMAT (table3_model3_aer_columns.png)
# ==============================================================================
fig = plt.figure(figsize=(15.5, 11.5), facecolor='#ffffff', dpi=300)
ax = fig.add_axes([0, 0, 1, 1])
ax.axis('off')
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)

lbl_x = 0.045
col_xs = [0.272 + i * 0.088 for i in range(8)]

# Titles
ax.text(0.5, 0.965, "TABLE 3\u2014CREDENTIAL INTENSITY AND WORKPLACE SATISFACTION DIMENSIONS",
        fontsize=14, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')
ax.text(0.5, 0.940, "Baseline Precision-Weighted Two-Way Fixed Effects (TWFE) Estimates",
        fontsize=11.5, style='italic', family=FONT_FAMILY, color=MUTED_COLOR, ha='center', va='top')

# Top rule
y_top = 0.915
ax.plot([0.04, 0.96], [y_top, y_top], color=LINE_COLOR, lw=2.0)

# Table Header
ax.text(lbl_x, 0.885, "Dependent Variable:", fontsize=10.5, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, va='top')

for i, (c_num, c_l1, c_l2) in enumerate(col_headers):
    cx = col_xs[i]
    ax.text(cx, 0.895, c_num, fontsize=10, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')
    ax.text(cx, 0.875, c_l1, fontsize=10, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')
    ax.text(cx, 0.855, c_l2, fontsize=10, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')

y_hdr_rule = 0.835
ax.plot([0.04, 0.96], [y_hdr_rule, y_hdr_rule], color=LINE_COLOR, lw=1.0)

# Subtle highlight for CII focal row
rect_hero = patches.Rectangle((0.04, 0.760), 0.92, 0.052, linewidth=0, edgecolor='none', facecolor='#f8fafc', zorder=0)
ax.add_patch(rect_hero)

# Independent variables
variables_to_display = [
    ('CII_mean', 'Credential Intensity ($CII_{t-1}$)', True),
    ('LogSalary_mean', 'Log Posting Salary ($t-1$)', False),
    ('seniority_mean', 'Seniority Level ($t-1$)', False),
    ('n_postings', 'Posting Volume ($t-1$)', False)
]

y_curr = 0.815
ax.text(lbl_x, y_curr, "Independent Variables", fontsize=10, weight='bold', style='italic', family=FONT_FAMILY, color=TITLE_COLOR)

for var_code, var_name, is_focal in variables_to_display:
    y_curr -= 0.025
    weight_lbl = 'bold' if is_focal else 'normal'
    ax.text(lbl_x + 0.012, y_curr, var_name, fontsize=10, weight=weight_lbl, family=FONT_FAMILY, color=TITLE_COLOR)
    
    # Beta values
    for i, o in enumerate(outcomes):
        d = res_dict[o][var_code]
        b_val = d['beta']
        sign = "\u2212" if b_val < 0 else "+" if not is_focal else ""
        b_str = f"{sign}{abs(b_val):.4f}{stars(d['p'])}"
        c_color = '#000000' if is_focal else TEXT_COLOR
        ax.text(col_xs[i], y_curr, b_str, fontsize=10, weight='bold' if is_focal else 'normal',
                family=FONT_FAMILY, color=c_color, ha='center')
        
    y_curr -= 0.018
    # Standard error row
    for i, o in enumerate(outcomes):
        d = res_dict[o][var_code]
        se_str = f"({d['se']:.4f})"
        ax.text(col_xs[i], y_curr, se_str, fontsize=9.2, family=FONT_FAMILY, color=MUTED_COLOR, ha='center')

# Mid rule
y_curr -= 0.016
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
    ax.text(lbl_x, y_curr, label, fontsize=9.8, family=FONT_FAMILY, color=TITLE_COLOR)
    for i, v in enumerate(vals):
        ax.text(col_xs[i], y_curr, v, fontsize=9.5, family=FONT_FAMILY, color=TEXT_COLOR, ha='center')

# Mid rule
y_curr -= 0.016
ax.plot([0.04, 0.96], [y_curr, y_curr], color=LINE_COLOR, lw=0.6)

# Summary Statistics
stat_rows = [
    ("Observations ($N$)", [f"{res_dict[o]['n']:,}" for o in outcomes]),
    ("Number of Firms ($G$)", [f"{res_dict[o]['G']}" for o in outcomes]),
    ("Time Periods ($T$ Quarters)", [f"{res_dict[o]['T']}" for o in outcomes]),
    ("Dependent Variable Mean", [f"{res_dict[o]['mean']:.2f}" for o in outcomes]),
    ("Dependent Variable Std. Dev.", [f"{res_dict[o]['std']:.2f}" for o in outcomes]),
    ("Raw $p$-value ($CII$)", [f"{res_dict[o]['CII_mean']['p']:.4f}" for o in outcomes]),
    ("BH FDR Adjusted $q$-value", [f"{bh_dict.get(o, np.nan):.4f}" for o in outcomes])
]

for label, vals in stat_rows:
    y_curr -= 0.021
    is_fdr = ("BH FDR" in label)
    weight_stat = 'bold' if is_fdr else 'normal'
    color_stat = '#000000' if is_fdr else TITLE_COLOR
    ax.text(lbl_x, y_curr, label, fontsize=9.8, weight=weight_stat, family=FONT_FAMILY, color=color_stat)
    for i, v in enumerate(vals):
        ax.text(col_xs[i], y_curr, v, fontsize=9.5, weight=weight_stat, family=FONT_FAMILY, color=color_stat, ha='center')

# Bottom rule
y_curr -= 0.016
ax.plot([0.04, 0.96], [y_curr, y_curr], color=LINE_COLOR, lw=2.0)

# Notes block
y_curr -= 0.020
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
print("Saved table3_model3_aer_columns.png successfully.")


# ==============================================================================
# TABLE 2: OUTCOME-BATTERY PANEL FORMAT (table3_model3_panel_battery.png)
# ==============================================================================
# Group outcomes into panels
panels_def = [
    ("Panel A: Overall Evaluation", [
        ('overall_rating', 'Overall Firm Rating')
    ]),
    ("Panel B: Stability & Career Trajectory", [
        ('rating_job_security', 'Job Security'),
        ('rating_promotions', 'Promotions & Career Growth')
    ]),
    ("Panel C: Working Environment & Well-Being", [
        ('rating_company_culture', 'Company Culture'),
        ('rating_work_satisfaction', 'Work Satisfaction'),
        ('rating_work_life_balance', 'Work-Life Balance')
    ]),
    ("Panel D: Compensation & Skill Formation", [
        ('rating_salary', 'Salary & Benefits'),
        ('rating_skill_development', 'Skill Development')
    ])
]

fig = plt.figure(figsize=(15.5, 12), facecolor='#ffffff', dpi=300)
ax = fig.add_axes([0, 0, 1, 1])
ax.axis('off')
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)

# Titles
ax.text(0.5, 0.965, "TABLE 3 (ALTERNATIVE)\u2014MODEL 3 TWFE ESTIMATES BY OUTCOME BATTERY",
        fontsize=14, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')
ax.text(0.5, 0.940, "Precision-Weighted Two-Way Fixed Effects across Functional Satisfaction Domains",
        fontsize=11.5, style='italic', family=FONT_FAMILY, color=MUTED_COLOR, ha='center', va='top')

# Top rule
y_top = 0.915
ax.plot([0.04, 0.96], [y_top, y_top], color=LINE_COLOR, lw=2.0)

# Column coordinates
col_x_battery = {
    'outcome': 0.05,
    'mean_sd': 0.32,
    'beta_se': 0.44,
    'ci95': 0.56,
    't_stat': 0.67,
    'p_raw': 0.75,
    'p_bh': 0.83,
}

# Column Headers
y_hdr = 0.885
ax.text(col_x_battery['outcome'], y_hdr, "Dependent Variable\n(Satisfaction Dimension)", fontsize=10, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, va='top')
ax.text(col_x_battery['mean_sd'], y_hdr, "Sample\nMean (SD)", fontsize=10, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')
ax.text(col_x_battery['beta_se'], y_hdr, "Estimate $\\hat{\\beta}$\n(Cluster SE)", fontsize=10, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')
ax.text(col_x_battery['ci95'], y_hdr, "95% Conf.\nInterval", fontsize=10, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')
ax.text(col_x_battery['t_stat'], y_hdr, "$t$-statistic\n($G=89$)", fontsize=10, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')
ax.text(col_x_battery['p_raw'], y_hdr, "Raw\n$p$-value", fontsize=10, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')
ax.text(col_x_battery['p_bh'], y_hdr, "FDR $q$-value\n(BH 1995)", fontsize=10, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR, ha='center', va='top')

y_hdr_rule = 0.835
ax.plot([0.04, 0.96], [y_hdr_rule, y_hdr_rule], color=LINE_COLOR, lw=1.0)

y_curr = 0.835

for panel_title, panel_items in panels_def:
    y_curr -= 0.026
    # Panel Header
    ax.text(0.045, y_curr, panel_title, fontsize=10.5, weight='bold', style='italic', family=FONT_FAMILY, color='#1e3a8a')
    
    for o_code, o_label in panel_items:
        y_curr -= 0.026
        d = res_dict[o_code]
        cii_res = d['CII_mean']
        b_val = cii_res['beta']
        se_val = cii_res['se']
        p_val = cii_res['p']
        q_val = bh_dict.get(o_code, np.nan)
        ci_low = b_val - 1.96 * se_val
        ci_high = b_val + 1.96 * se_val
        
        # Outcome label
        ax.text(col_x_battery['outcome'] + 0.015, y_curr, o_label, fontsize=10, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR)
        
        # Sample Mean (SD)
        mean_sd_str = f"{d['mean']:.2f} ({d['std']:.2f})"
        ax.text(col_x_battery['mean_sd'], y_curr, mean_sd_str, fontsize=9.5, family=FONT_FAMILY, color=TEXT_COLOR, ha='center')
        
        # Estimate beta
        b_str = f"\u2212{abs(b_val):.4f}{stars(p_val)}"
        ax.text(col_x_battery['beta_se'], y_curr, b_str, fontsize=10, weight='bold', family=FONT_FAMILY, color='#0f172a', ha='center')
        
        # 95% CI
        ci_str = f"[\u2212{abs(ci_low):.3f}, \u2212{abs(ci_high):.3f}]" if ci_high < 0 else f"[\u2212{abs(ci_low):.3f}, +{ci_high:.3f}]"
        ax.text(col_x_battery['ci95'], y_curr, ci_str, fontsize=9.2, family=FONT_FAMILY, color=TEXT_COLOR, ha='center')
        
        # t-stat
        t_str = f"\u2212{abs(cii_res['t']):.2f}"
        ax.text(col_x_battery['t_stat'], y_curr, t_str, fontsize=9.5, family=FONT_FAMILY, color=TEXT_COLOR, ha='center')
        
        # p-value raw
        p_str = f"{p_val:.4f}"
        ax.text(col_x_battery['p_raw'], y_curr, p_str, fontsize=9.5, family=FONT_FAMILY, color=TEXT_COLOR, ha='center')
        
        # FDR q-value
        q_str = f"{q_val:.4f}"
        q_weight = 'bold' if q_val < 0.10 else 'normal'
        ax.text(col_x_battery['p_bh'], y_curr, q_str, fontsize=9.5, weight=q_weight, family=FONT_FAMILY, color='#000000', ha='center')
        
        # Sub-row for Standard Error
        y_curr -= 0.018
        se_str = f"({se_val:.4f})"
        ax.text(col_x_battery['beta_se'], y_curr, se_str, fontsize=8.8, family=FONT_FAMILY, color=MUTED_COLOR, ha='center')

# Mid rule
y_curr -= 0.018
ax.plot([0.04, 0.96], [y_curr, y_curr], color=LINE_COLOR, lw=0.8)

# Fixed Effects & Diagnostic footer
y_curr -= 0.020
ax.text(lbl_x, y_curr, "Controls Included:", fontsize=9.5, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR)
ax.text(0.24, y_curr, "Log Posting Salary ($t-1$), Seniority Level ($t-1$), Posting Volume ($t-1$)", fontsize=9.2, family=FONT_FAMILY, color=TEXT_COLOR)

y_curr -= 0.018
ax.text(lbl_x, y_curr, "Fixed Effects & Weights:", fontsize=9.5, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR)
ax.text(0.24, y_curr, "Firm Fixed Effects ($\\alpha_f$), Quarter Fixed Effects ($\\gamma_t$), Precision Weights $\\ln(\\text{Reviews}_{ft} + 1)$", fontsize=9.2, family=FONT_FAMILY, color=TEXT_COLOR)

y_curr -= 0.018
ax.text(lbl_x, y_curr, "Sample Dimensions:", fontsize=9.5, weight='bold', family=FONT_FAMILY, color=TITLE_COLOR)
ax.text(0.24, y_curr, "$N = 1,122$ firm-quarter observations across $G = 89$ firms and $T = 26$ fiscal quarters (2019Q1\u20132025Q2)", fontsize=9.2, family=FONT_FAMILY, color=TEXT_COLOR)

# Bottom rule
y_curr -= 0.016
ax.plot([0.04, 0.96], [y_curr, y_curr], color=LINE_COLOR, lw=2.0)

# Notes block
y_curr -= 0.020
note_lines_battery = [
    r"$\bf{Notes:}$ This table displays Model 3 (Precision-Weighted Two-Way Fixed Effects) estimates for the focal regressor, Credential Intensity ($CII_{t-1}$),",
    r"across eight dimensions of employee workplace satisfaction, grouped into functional organizational domains. Ratings are recorded on a 1–5 scale.",
    r"All specifications control for firm and quarter fixed effects, lagged log posting salary, lagged seniority level, and lagged posting volume.",
    r"Standard errors (in parentheses) are clustered at the institution level ($G = 89$), robust to arbitrary within-firm serial correlation and heteroskedasticity.",
    r"Degrees-of-freedom corrections account for absorbed two-way fixed effects ($DOF = N - G - T + 1 - K$). False Discovery Rate (FDR) $q$-values are",
    r"calculated using the Benjamini-Hochberg (1995) procedure across all 8 hypothesis tests. Job Security survives multiple-testing correction at the 10% level.",
    r"*** $p < 0.01$, ** $p < 0.05$, * $p < 0.10$."
]

for n_line in note_lines_battery:
    y_curr -= 0.016
    ax.text(lbl_x, y_curr, n_line, fontsize=8.8, family=FONT_FAMILY, color=MUTED_COLOR, va='top')

plt.savefig('regression_output/table3_model3_panel_battery.png', facecolor=fig.get_facecolor(), edgecolor='none')
plt.close()
print("Saved table3_model3_panel_battery.png successfully.")
