import os
import math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# -------------------------------------------------------------
# 1. Load Data and Run Exact Model 3 Regressions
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

outcome_labels = {
    'overall_rating': 'Overall Rating',
    'rating_job_security': 'Job Security',
    'rating_promotions': 'Promotions & Growth',
    'rating_company_culture': 'Company Culture',
    'rating_work_satisfaction': 'Work Satisfaction',
    'rating_work_life_balance': 'Work-Life Balance',
    'rating_salary': 'Salary & Benefits',
    'rating_skill_development': 'Skill Development'
}

xcols = ['CII_mean', 'LogSalary_mean', 'seniority_mean', 'n_postings']
xlabels = {
    'CII_mean': 'Credential Intensity ($CII_{t-1}$)',
    'LogSalary_mean': 'Log Posting Salary',
    'seniority_mean': 'Seniority Level',
    'n_postings': 'Posting Volume (Count)'
}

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

results = {}
for o in outcomes:
    results[o] = run_model3_all(P, o, xcols)

# Load Benjamini-Hochberg FDR values from clean_regression_results.csv
r_clean = pd.read_csv('regression_output/clean_regression_results.csv')
r_m3 = r_clean[(r_clean['model'] == 'TWFE_weighted') & (r_clean['x_var'] == 'CII_mean')]
bh_dict = dict(zip(r_m3['outcome'], r_m3['p_bh']))
for o in outcomes:
    results[o]['p_bh'] = bh_dict.get(o, np.nan)

print("Data processed successfully.")
