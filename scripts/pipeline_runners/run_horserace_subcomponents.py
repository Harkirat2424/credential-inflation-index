"""
Horse-Race Regression: CII Sub-Components + Log Salary
Professor's Request: Decompose CII into individual credential dimensions
and race them against each other (plus Salary) in a single TWFE regression.

Sub-components:
  E_mean  = Education Level (degree hierarchy score)
  X_mean  = Experience Years (required years of experience)
  S_mean  = Skill Count (number of distinct certifications/skills)
  D_mean  = Skill Difficulty (rarity of required skills, from O*NET)
  B_mean  = Skill Breadth (number of distinct skill categories)

We run TWO specifications:
  Spec A: All 5 sub-components + LogSalary (full decomposition)
  Spec B: 3 sub-components (E, X, S) + LogSalary (dropping B to avoid multicollinearity with S)
"""
import math
import numpy as np
import pandas as pd

# Load panel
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
    'rating_promotions': 'Promotions',
    'rating_company_culture': 'Company Culture',
    'rating_work_satisfaction': 'Work Satisfaction',
    'rating_work_life_balance': 'Work-Life Balance',
    'rating_salary': 'Salary & Benefits',
    'rating_skill_development': 'Skill Development'
}

def run_weighted_twfe(pdf, yvar, xcols, wcol='w_reviews'):
    """Exact iterative Frisch-Waugh-Lovell TWFE with WLS and firm-clustered SE."""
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
        return val, it+1

    y_dm, iters = demean_twfe(df[yvar].values, w, firm_ids, quarter_ids, G, T)
    X_dm = np.zeros((n, len(xcols)))
    for j, c in enumerate(xcols):
        X_dm[:, j], _ = demean_twfe(df[c].values, w, firm_ids, quarter_ids, G, T)
        
    W = np.diag(w)
    XtWX = X_dm.T @ W @ X_dm
    try:
        XtWX_inv = np.linalg.inv(XtWX)
    except np.linalg.LinAlgError:
        print(f"  WARNING: Singular matrix for {yvar}. Skipping.")
        return None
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
    
    results = {}
    for j, c in enumerate(xcols):
        t = beta[j] / se[j] if se[j] > 0 else 0
        p = math.erfc(abs(t) / math.sqrt(2))
        results[c] = {'beta': float(beta[j]), 'se': float(se[j]), 't': float(t), 'p': float(p)}
    results['_meta'] = {'r2w': r2w, 'n': n, 'G': G, 'T': T, 'iters': iters}
    return results


# ═══════════════════════════════════════════════════════════════
# SPECIFICATION A: All 5 Sub-Components + LogSalary + Controls
# ═══════════════════════════════════════════════════════════════
print("=" * 80)
print("SPEC A: Full Decomposition — All 5 CII Sub-Components + LogSalary")
print("  Regressors: E_mean, X_mean, S_mean, D_mean, B_mean, LogSalary_mean")
print("  Controls: seniority_mean, n_postings")
print("=" * 80)

xcols_A = ['E_mean', 'X_mean', 'S_mean', 'D_mean', 'B_mean', 'LogSalary_mean', 'seniority_mean', 'n_postings']
results_A = {}

for o in outcomes:
    res = run_weighted_twfe(P, o, xcols_A)
    if res:
        results_A[o] = res
        print(f"\n  {outcome_labels[o]}:")
        for xv in ['E_mean', 'X_mean', 'S_mean', 'D_mean', 'B_mean', 'LogSalary_mean']:
            d = res[xv]
            s = "***" if d['p'] < .01 else "**" if d['p'] < .05 else "*" if d['p'] < .1 else ""
            print(f"    {xv:18s}  β={d['beta']:+.4f}  se={d['se']:.4f}  p={d['p']:.4f} {s}")
        print(f"    R²w={res['_meta']['r2w']:.4f}  N={res['_meta']['n']}  G={res['_meta']['G']}")


# ═══════════════════════════════════════════════════════════════
# SPECIFICATION B: 3 Key Sub-Components + LogSalary + Controls
# (Drop B_mean due to collinearity with S_mean, r=0.852)
# ═══════════════════════════════════════════════════════════════
print("\n\n" + "=" * 80)
print("SPEC B: Parsimonious — Education + Experience + Skills + Difficulty + LogSalary")
print("  Regressors: E_mean, X_mean, S_mean, D_mean, LogSalary_mean")
print("  Controls: seniority_mean, n_postings")
print("  (B_mean dropped due to r=0.852 with S_mean)")
print("=" * 80)

xcols_B = ['E_mean', 'X_mean', 'S_mean', 'D_mean', 'LogSalary_mean', 'seniority_mean', 'n_postings']
results_B = {}

for o in outcomes:
    res = run_weighted_twfe(P, o, xcols_B)
    if res:
        results_B[o] = res
        print(f"\n  {outcome_labels[o]}:")
        for xv in ['E_mean', 'X_mean', 'S_mean', 'D_mean', 'LogSalary_mean']:
            d = res[xv]
            s = "***" if d['p'] < .01 else "**" if d['p'] < .05 else "*" if d['p'] < .1 else ""
            print(f"    {xv:18s}  β={d['beta']:+.4f}  se={d['se']:.4f}  p={d['p']:.4f} {s}")
        print(f"    R²w={res['_meta']['r2w']:.4f}  N={res['_meta']['n']}  G={res['_meta']['G']}")


# ═══════════════════════════════════════════════════════════════
# SPECIFICATION C: Original CII_mean + LogSalary (2-channel horse race, no Intrinsic)
# ═══════════════════════════════════════════════════════════════
print("\n\n" + "=" * 80)
print("SPEC C: Composite CII + LogSalary Horse-Race (2-Hypothesis Model)")
print("  Regressors: CII_mean, LogSalary_mean")
print("  Controls: seniority_mean, n_postings")
print("=" * 80)

xcols_C = ['CII_mean', 'LogSalary_mean', 'seniority_mean', 'n_postings']
results_C = {}

for o in outcomes:
    res = run_weighted_twfe(P, o, xcols_C)
    if res:
        results_C[o] = res
        print(f"\n  {outcome_labels[o]}:")
        for xv in ['CII_mean', 'LogSalary_mean']:
            d = res[xv]
            s = "***" if d['p'] < .01 else "**" if d['p'] < .05 else "*" if d['p'] < .1 else ""
            print(f"    {xv:18s}  β={d['beta']:+.4f}  se={d['se']:.4f}  p={d['p']:.4f} {s}")
        print(f"    R²w={res['_meta']['r2w']:.4f}  N={res['_meta']['n']}  G={res['_meta']['G']}")

# Save all results
import json
all_results = {'spec_A': {}, 'spec_B': {}, 'spec_C': {}}
for spec_name, spec_res in [('spec_A', results_A), ('spec_B', results_B), ('spec_C', results_C)]:
    for o, res in spec_res.items():
        all_results[spec_name][o] = {}
        for k, v in res.items():
            if k == '_meta':
                all_results[spec_name][o]['_meta'] = v
            else:
                all_results[spec_name][o][k] = v

with open('regression_output/horserace_subcomponents_results.json', 'w') as f:
    json.dump(all_results, f, indent=2)
print("\n\nSaved all results to regression_output/horserace_subcomponents_results.json")
