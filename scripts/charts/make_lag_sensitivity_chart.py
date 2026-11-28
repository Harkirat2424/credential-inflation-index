# -*- coding: utf-8 -*-
"""
Generate Precision-Weighted Lag Sensitivity Chart (Clean Presentation Format)
- Re-estimates Model 3 across Lags 1, 2, 3, and 4 quarters using exact precision-weighted TWFE.
- Clean layout: No beta written, no number of observations (N) on x-axis. Only clean p-values.
"""
import os, math, shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# 1. Load Data and Panels
p1 = pd.read_csv('regression_output/clean_merged_panel.csv')
REV_DIR = "Dataset for PE - Employee Reviews"
rev_qtr = pd.read_csv(f"{REV_DIR}/balanced_panel_quarterly.csv")
OUTCOMES_8 = [
    "overall_rating", "rating_skill_development", "rating_work_satisfaction",
    "rating_promotions", "rating_salary", "rating_company_culture",
    "rating_work_life_balance", "rating_job_security"
]

cii_cols = ['rc_id', 'company_id', 'quarter_cii', 'CII_mean', 'CII_std', 'Intrinsic_mean', 
            'LogSalary_mean', 'seniority_mean', 'n_postings', 'E_mean', 'S_mean', 'D_mean', 
            'B_mean', 'X_mean', 'pct_salary_predicted', 'fy_quarter']
cfq_from_p = p1[cii_cols].drop_duplicates().copy()

all_q = sorted(set(list(cfq_from_p['fy_quarter'].unique()) + list(rev_qtr['quarter'].unique())))
q2i = {q: i for i, q in enumerate(all_q)}

cfq_from_p['qi'] = cfq_from_p['fy_quarter'].map(q2i)
rev_qtr['qi'] = rev_qtr['quarter'].map(q2i)

rev_slim = rev_qtr[['company_id', 'quarter', 'qi', 'review_count_in_period'] + OUTCOMES_8].copy()
rev_slim = rev_slim[rev_slim['review_count_in_period'] > 0]

panels = {}
for lag in [1, 2, 3, 4]:
    tmp = rev_slim.copy()
    tmp['cii_qi'] = tmp['qi'] - lag
    mg = tmp.merge(cfq_from_p, left_on=['company_id', 'cii_qi'],
                   right_on=['company_id', 'qi'], how='inner',
                   suffixes=('_rev', '_cii'))
    if 'quarter' in mg.columns and 'quarter_rev' not in mg.columns:
        mg['quarter_rev'] = mg['quarter']
    panels[lag] = mg

xcols = ['CII_mean', 'LogSalary_mean', 'seniority_mean', 'n_postings']

def run_twfe_exact(pdf, yvar, xcols, weighted=True):
    cols = [yvar] + xcols + ['company_id', 'quarter_rev', 'review_count_in_period']
    df = pdf[cols].dropna().copy()
    firm_ids, firm_map = pd.factorize(df['company_id'])
    quarter_ids, q_map = pd.factorize(df['quarter_rev'])
    G = len(firm_map)
    T = len(q_map)
    n = len(df)
    
    w = np.log(df['review_count_in_period'].values.astype(float) + 1)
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
    
    j = 0 # CII_mean
    t = beta[j] / se[j]
    p = math.erfc(abs(t) / math.sqrt(2))
    return {'beta': beta[j], 'se': se[j], 't': t, 'p': p, 'n': n, 'G': G, 'T': T}

lag_results = [run_twfe_exact(panels[lag], 'overall_rating', xcols, weighted=True) for lag in [1, 2, 3, 4]]

# 2. Plotting - Clean: No Beta, No N
fig, ax = plt.subplots(figsize=(8, 5), dpi=200)

lags_x = [1, 2, 3, 4]
betas_y = [r['beta'] for r in lag_results]
ses_y = [r['se'] for r in lag_results]
pvals_y = [r['p'] for r in lag_results]
cols = ["#d32f2f" if p < 0.05 else "#1976d2" if p < 0.10 else "#9e9e9e" for p in pvals_y]

bars = ax.bar(lags_x, betas_y, yerr=[1.96 * s for s in ses_y], color=cols, edgecolor="black", capsize=5, width=0.48, zorder=3)
ax.axhline(0, color="black", linestyle="--", linewidth=0.8, zorder=2)

ax.set_xlabel("Lag Structure (Quarters)", fontsize=11, fontweight="medium")
ax.set_ylabel("CII Coefficient on Overall Rating (β)", fontsize=11, fontweight="medium")
ax.set_title("CII Effect on Employee Rating Across Lag Windows\n(Exact Iterative TWFE)", fontweight="bold", fontsize=12, pad=12)
ax.set_xticks(lags_x)
# Clean X-tick labels: just 1, 2, 3, 4 (no N written)
ax.set_xticklabels(["1", "2", "3", "4"], fontsize=11)

ax.grid(axis='y', linestyle=':', alpha=0.5, zorder=0)
ax.set_ylim(-0.20, 0.15)

for l, b, s_e, p in zip(lags_x, betas_y, ses_y, pvals_y):
    # Only p-value, NO beta written
    stars = "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""
    txt = f"p={p:.3f}{stars}"
    
    if b < 0:
        y_pos = b - 1.96 * s_e - 0.012
        va = 'top'
    else:
        y_pos = b + 1.96 * s_e + 0.008
        va = 'bottom'
        
    ax.annotate(txt, (l, y_pos), ha="center", va=va, fontsize=9.5, fontweight="semibold" if p < 0.05 else "normal",
                bbox=dict(boxstyle="round,pad=0.2", facecolor="#ffffff", edgecolor="#d0d0d0", alpha=0.9, linewidth=0.8))

plt.tight_layout()

out1 = 'regression_output/clean_lag_sensitivity.png'
out2 = 'ppt_package/charts/slide16_lag_sensitivity.png'
out3 = '/Users/harkiratsingh/.gemini/antigravity/brain/e06d356d-8cda-4f5e-8afc-3bd00f78fa06/charts/slide16_lag_sensitivity.png'

fig.savefig(out1, dpi=200, bbox_inches="tight")
plt.close(fig)

shutil.copy2(out1, out2)
shutil.copy2(out1, out3)
print("Saved clean lag sensitivity script and images successfully!")
