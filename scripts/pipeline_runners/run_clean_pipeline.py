"""
Clean End-to-End Pipeline:
1. Target ONLY the 123 verified common firms.
2. Stream job ads from india_financial_services.csv (balanced cap per firm-quarter).
3. Extract 5 Extrinsic features (E, S, D, B, X) + Intrinsic Motivation score.
4. Standardize within-role and compute firm-quarter CII and Intrinsic indices.
5. Merge with AmbitionBox reviews using the 100% verified ISIN dictionary across Lags 1-4.
6. Run Two-Way Fixed Effects (TWFE) and Pooled OLS regressions with BH correction.
7. Generate publication-ready figures and tables.
"""

import re, html, json, math, warnings
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
warnings.filterwarnings("ignore")

BASE = Path("/Users/harkiratsingh/Downloads/personal_econ")
REV_DIR = BASE / "Dataset for PE - Employee Reviews"
OUT = BASE / "regression_output"
OUT.mkdir(exist_ok=True)

# ═══════════════════════════════════════════════════════════════
# 1. LOAD VERIFIED COMMON FIRMS DICTIONARY
# ═══════════════════════════════════════════════════════════════
print("=" * 65)
print("STEP 1: Loading 100% Verified Common Firms Dictionary")
print("=" * 65)

dict_file = OUT / "clean_matched_firms_dictionary.csv"
firm_dict = pd.read_csv(dict_file)
verified_rcids = set(firm_dict["rc_id"].unique())
rcid_to_cid = dict(zip(firm_dict["rc_id"], firm_dict["company_id"]))
print(f"Loaded {len(firm_dict)} verified firms.")
print(f"Total job postings represented: {firm_dict['total_job_postings'].sum():,}")

# ═══════════════════════════════════════════════════════════════
# 2. FEATURE EXTRACTION RULES (Extrinsic + Intrinsic)
# ═══════════════════════════════════════════════════════════════
from cii_pipeline.taxonomy import SKILL_DIFFICULTY_MAP, SKILL_CATEGORY_MAP

DEGREE_HIERARCHY = [
    (re.compile(r'\b(ph\.?d|doctor(?:ate|al)?|d\.?phil)\b', re.I), 4.0),
    (re.compile(r'\b(chartered accountant|cfa\b|cpa\b|frm\b|acca\b|cfa charter|\bc\.a\.\b|\bqualified ca\b)', re.I), 3.5),
    (re.compile(r'\b(mba|pgdm|pgdbm|post[- ]?graduate?\s+diploma)\b', re.I), 3.0),
    (re.compile(r'\b(master\'?s?|m\.tech|m\.sc|m\.com|m\.phil|post[- ]?graduate)\b', re.I), 3.0),
    (re.compile(r'\b(bachelor\'?s?|b\.tech|b\.e\.|b\.sc|b\.com|bca\b|graduate|graduation|undergraduate)\b', re.I), 2.0),
    (re.compile(r'\b(diploma|polytechnic|10\+2|hsc|higher secondary|12th|intermediate)\b', re.I), 1.0),
]

REQ_SIGNALS = re.compile(r'\b(required|must have|mandatory|essential|minimum|should have|shall have|eligibility)\b', re.I)
PREF_SIGNALS = re.compile(r'\b(preferred|desirable|plus|advantage|good to have|ideal|bonus|preferably)\b', re.I)
EXP_REGEX = re.compile(
    r'(?:min(?:imum)?\.?\s*)?(\d+)(?:\s*(?:[-–to]+|\+)\s*(\d+))?\s*(?:\+)?\s*(?:years?|yrs?|yr)[’\']*\s*(?:of\s*)?(?:relevant\s+|hands[- ]on\s+|work\s+|professional\s+|industry\s+|total\s+)?(?:experience|exp\b)?',
    re.I
)

SORTED_SKILLS = sorted(SKILL_DIFFICULTY_MAP.keys(), key=lambda s: -len(s))
SKILL_PATTERNS = [(re.compile(r'\b' + re.escape(s) + r'\b', re.I), s) for s in SORTED_SKILLS]

# Intrinsic Motivation Signals (Self-Determination Theory: Growth, Autonomy, Purpose)
INTRINSIC_PATTERNS = re.compile(
    r'\b(mentorship|coaching|upskilling|learning curve|professional development|continuous learning|growth opportunity|'
    r'autonomy|ownership|empowerment|self-driven|innovative thinking|creative freedom|initiative|'
    r'mission-driven|purpose|societal impact|collaborative culture|inclusive workplace|team spirit)\b',
    re.I
)

def clean_html(text: str) -> str:
    if not isinstance(text, str): return ""
    text = html.unescape(text)
    text = re.sub(r'<br\s*/?>', '\n', text)
    text = re.sub(r'<[^>]+>', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()

def extract_features(text: str) -> dict:
    if not isinstance(text, str) or len(text) < 50:
        return {'E_raw': 0.0, 'S_raw': 0.0, 'D_raw': np.nan, 'B_raw': 0, 'X_raw': 0.0, 'Intrinsic_raw': 0}
    
    sentences = re.split(r'[\.\n•●\|\*;]', text)
    
    # 1. Education
    edu_req, edu_pref = 0.0, 0.0
    for pat, score in DEGREE_HIERARCHY:
        for s in sentences:
            if pat.search(s):
                if PREF_SIGNALS.search(s) and not REQ_SIGNALS.search(s):
                    edu_pref = max(edu_pref, score)
                else:
                    edu_req = max(edu_req, score)
    E_raw = edu_req + 0.5 * edu_pref
    
    # 2. Experience
    exp_req, exp_pref = 0.0, 0.0
    for s in sentences:
        m = EXP_REGEX.search(s)
        if m:
            val = float(m.group(1))
            if val <= 40:
                if PREF_SIGNALS.search(s) and not REQ_SIGNALS.search(s):
                    exp_pref = max(exp_pref, val)
                else:
                    exp_req = max(exp_req, val)
    X_raw = exp_req + 0.5 * exp_pref
    
    # 3. Skills
    text_lower = text.lower()
    found_req, found_pref = [], []
    for pat, cname in SKILL_PATTERNS:
        if pat.search(text_lower):
            is_pref = any(pat.search(s) and PREF_SIGNALS.search(s) and not REQ_SIGNALS.search(s) for s in sentences)
            if is_pref:
                if cname not in found_pref: found_pref.append(cname)
            else:
                if cname not in found_req: found_req.append(cname)
    S_raw = len(found_req) + 0.5 * len(found_pref)
    diffs = [SKILL_DIFFICULTY_MAP[s] for s in found_req if s in SKILL_DIFFICULTY_MAP]
    D_raw = float(np.mean(diffs)) if diffs else np.nan
    B_raw = len(set(SKILL_CATEGORY_MAP[s] for s in found_req if s in SKILL_CATEGORY_MAP))
    
    # 4. Intrinsic Motivation Signals
    intrinsic_hits = len(INTRINSIC_PATTERNS.findall(text_lower))
    
    return {
        'E_raw': E_raw, 'S_raw': S_raw, 'D_raw': D_raw,
        'B_raw': B_raw, 'X_raw': X_raw, 'Intrinsic_raw': intrinsic_hits
    }

# ═══════════════════════════════════════════════════════════════
# 3. STREAM AND SAMPLE JOB POSTINGS FOR VERIFIED FIRMS ONLY
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("STEP 2: Streaming Job Postings for 123 Verified Firms")
print("=" * 65)

cols_needed = [
    'job_id', 'post_date', 'year', 'seniority', 'role_k50', 'mapped_role',
    'onet_title', 'onet_code', 'title_raw', 'salary', 'company',
    'state', 'rc_id', 'description'
]

raw_file = BASE / "india_financial_services.csv"
extracted_records = []
target_cap_per_fq = 80  # Keep up to 80 postings per firm-quarter to guarantee rich density without skew
fq_tracker = {}

chunk_size = 100_000
total_scanned = 0

for chunk in pd.read_csv(raw_file, usecols=cols_needed, chunksize=chunk_size, low_memory=False):
    total_scanned += len(chunk)
    # Filter strictly to verified firms
    subset = chunk[
        chunk["rc_id"].isin(verified_rcids) &
        (chunk["year"] >= 2020) &
        chunk["description"].notna() &
        chunk["seniority"].notna()
    ].copy()
    
    if len(subset) == 0:
        continue
    
    subset["post_date"] = pd.to_datetime(subset["post_date"], errors="coerce")
    subset = subset.dropna(subset=["post_date"])
    subset["quarter"] = subset["post_date"].dt.to_period("Q").astype(str)
    
    for _, row in subset.iterrows():
        key = (row["rc_id"], row["quarter"])
        cur_count = fq_tracker.get(key, 0)
        if cur_count >= target_cap_per_fq:
            continue
        
        # Clean text & extract
        clean_txt = clean_html(row["description"])
        feats = extract_features(clean_txt)
        
        rec = {
            'job_id': row['job_id'],
            'rc_id': row['rc_id'],
            'company': row['company'],
            'quarter': row['quarter'],
            'year': row['year'],
            'seniority': row['seniority'],
            'mapped_role': row['mapped_role'],
            'onet_code': row['onet_code'],
            'salary': row['salary'],
            **feats
        }
        extracted_records.append(rec)
        fq_tracker[key] = cur_count + 1

    print(f"  Scanned {total_scanned:>9,} JDs | Collected {len(extracted_records):>6,} balanced postings...", end="\r")

print(f"\nCompleted! Total balanced postings collected for verified firms: {len(extracted_records):,}")
df_jobs = pd.DataFrame(extracted_records)

# ═══════════════════════════════════════════════════════════════
# 4. WITHIN-ROLE STANDARDIZATION & CII COMPUTATION
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("STEP 3: Within-Role Z-Score Standardization & CII Construction")
print("=" * 65)

# Grouping for Z-scores
onet_counts = df_jobs.groupby('onet_code').size()
small_onet = set(onet_counts[onet_counts < 15].index)
df_jobs['z_group'] = df_jobs['onet_code']
mask_small = df_jobs['onet_code'].isin(small_onet) | df_jobs['onet_code'].isna()
df_jobs.loc[mask_small, 'z_group'] = 'role_' + df_jobs.loc[mask_small, 'mapped_role'].fillna('Unknown')

# Impute D_raw if missing
df_jobs['D_raw'] = df_jobs.groupby('z_group')['D_raw'].transform(lambda x: x.fillna(x.median()))
df_jobs['D_raw'] = df_jobs['D_raw'].fillna(df_jobs['D_raw'].median())

# Standardize E, S, D, B, X
comp_raw = ['E_raw', 'S_raw', 'D_raw', 'B_raw', 'X_raw']
comp_z = ['Z_E', 'Z_S', 'Z_D', 'Z_B', 'Z_X']

for raw, z in zip(comp_raw, comp_z):
    df_jobs[z] = df_jobs.groupby('z_group')[raw].transform(
        lambda x: (x - x.mean()) / x.std() if x.std() > 0 else 0
    ).clip(-3.0, 3.0)

# Compute Job-Level CII
df_jobs['CII'] = df_jobs[comp_z].mean(axis=1)

# Standardize Intrinsic Motivation
df_jobs['Z_Intrinsic'] = df_jobs.groupby('z_group')['Intrinsic_raw'].transform(
    lambda x: (x - x.mean()) / x.std() if x.std() > 0 else 0
).clip(-3.0, 3.0)

print(f"  Job-level CII: mean={df_jobs['CII'].mean():.3f}, std={df_jobs['CII'].std():.3f}")
print(f"  Job-level Z_Intrinsic: mean={df_jobs['Z_Intrinsic'].mean():.3f}, std={df_jobs['Z_Intrinsic'].std():.3f}")

# ═══════════════════════════════════════════════════════════════
# 5. AGGREGATE TO FIRM × QUARTER
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("STEP 4: Aggregating to Firm × Quarter")
print("=" * 65)

df_jobs['log_salary'] = np.log(df_jobs['salary'].clip(lower=1))

clean_cii_fq = df_jobs.groupby(['rc_id', 'quarter']).agg(
    CII_mean=('CII', 'mean'),
    CII_std=('CII', 'std'),
    Intrinsic_mean=('Z_Intrinsic', 'mean'),
    LogSalary_mean=('log_salary', 'mean'),
    seniority_mean=('seniority', 'mean'),
    n_postings=('CII', 'count'),
    E_mean=('E_raw', 'mean'),
    S_mean=('S_raw', 'mean'),
    D_mean=('D_raw', 'mean'),
    B_mean=('B_raw', 'mean'),
    X_mean=('X_raw', 'mean')
).reset_index()

clean_cii_fq['CII_std'] = clean_cii_fq['CII_std'].fillna(0)
print(f"Clean CII firm-quarters computed: {len(clean_cii_fq):,} cells across {clean_cii_fq['rc_id'].nunique()} firms")
print(f"Mean postings per firm-quarter: {clean_cii_fq['n_postings'].mean():.1f} (Median: {clean_cii_fq['n_postings'].median():.0f})")

# ═══════════════════════════════════════════════════════════════
# 6. TIME ALIGNMENT & LAGGED MERGE WITH AMBITIONBOX REVIEWS
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("STEP 5: Merging with AmbitionBox Quarterly Panel")
print("=" * 65)

def cal_to_fy(cq: str) -> str:
    y, q = int(cq[:4]), int(cq[-1])
    m = {1:(y-1,4), 2:(y,1), 3:(y,2), 4:(y,3)}
    s, fq = m[q]
    return f"FY{s}-{str(s+1)[-2:]} Q{fq}"

clean_cii_fq['fy_quarter'] = clean_cii_fq['quarter'].apply(cal_to_fy)
clean_cii_fq['company_id'] = clean_cii_fq['rc_id'].map(rcid_to_cid)

# Load Reviews
rev_qtr = pd.read_csv(REV_DIR / "balanced_panel_quarterly.csv")
OUTCOMES_8 = [
    "overall_rating", "rating_skill_development", "rating_work_satisfaction",
    "rating_promotions", "rating_salary", "rating_company_culture",
    "rating_work_life_balance", "rating_job_security"
]

all_q = sorted(set(list(clean_cii_fq['fy_quarter'].unique()) + list(rev_qtr['quarter'].unique())))
q2i = {q: i for i, q in enumerate(all_q)}

clean_cii_fq['qi'] = clean_cii_fq['fy_quarter'].map(q2i)
rev_qtr['qi'] = rev_qtr['quarter'].map(q2i)

rev_slim = rev_qtr[['company_id', 'quarter', 'qi', 'review_count_in_period'] + OUTCOMES_8].copy()
rev_slim = rev_slim[rev_slim['review_count_in_period'] > 0]

panels = {}
for lag in [1, 2, 3, 4]:
    tmp = rev_slim.copy()
    tmp['cii_qi'] = tmp['qi'] - lag
    mg = tmp.merge(clean_cii_fq, left_on=['company_id', 'cii_qi'],
                   right_on=['company_id', 'qi'], how='inner',
                   suffixes=('_rev', '_cii'))
    panels[lag] = mg
    print(f"  Lag {lag}: {len(mg):>5,} firm-quarter obs | {mg['company_id'].nunique():>3} verified firms")

# ═══════════════════════════════════════════════════════════════
# 7. TWO-WAY FIXED EFFECTS & POOLED OLS REGRESSIONS
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("STEP 6: Estimating Empirical Models")
print("=" * 65)

def run_twfe(pdf, xvar, yvar, ctrls):
    time_col = "quarter_rev" if "quarter_rev" in pdf.columns else "quarter"
    cols = [yvar, xvar, "company_id", time_col] + [c for c in ctrls if c in pdf.columns]
    cols = list(dict.fromkeys(cols))
    df = pdf[cols].dropna().copy()
    if len(df) < 30 or df["company_id"].nunique() < 5: return None
    
    xcols = [xvar] + [c for c in ctrls if c in df.columns and c != xvar]
    all_vars = [yvar] + xcols
    gm = {v: df[v].mean() for v in all_vars}
    fm = df.groupby("company_id")[all_vars].transform("mean")
    tm = df.groupby(time_col)[all_vars].transform("mean")
    for v in all_vars:
        df[v + "_dm"] = df[v] - fm[v] - tm[v] + gm[v]
        
    y = df[yvar + "_dm"].values
    X = df[[c + "_dm" for c in xcols]].values
    n, k = X.shape
    G = df["company_id"].nunique()
    
    try:
        XtX_inv = np.linalg.inv(X.T @ X)
    except np.linalg.LinAlgError:
        return None
    beta = XtX_inv @ (X.T @ y)
    resid = y - X @ beta
    
    # Clustered SE by firm
    firms = df["company_id"].values
    unique_firms = np.unique(firms)
    meat = np.zeros((k, k))
    for f in unique_firms:
        mask = firms == f
        Xg = X[mask]
        eg = resid[mask]
        score = Xg.T @ eg
        meat += np.outer(score, score)
    correction = (G / (G - 1)) * ((n - 1) / (n - k))
    V = correction * XtX_inv @ meat @ XtX_inv
    se = np.sqrt(np.diag(V))
    
    tss = np.sum((y - y.mean())**2)
    rss = np.sum(resid**2)
    r2w = 1 - rss / tss if tss > 0 else 0
    
    t_stat = beta[0] / se[0] if se[0] > 0 else 0
    p_val = math.erfc(abs(t_stat) / math.sqrt(2))
    
    return {
        "outcome": yvar, "x_var": xvar, "beta": float(beta[0]),
        "se": float(se[0]), "t": float(t_stat), "p": float(p_val),
        "n": int(n), "firms": int(G), "r2w": float(r2w)
    }

def run_pooled_ols(pdf, xvar, yvar, ctrls):
    cols = [yvar, xvar, "company_id"] + [c for c in ctrls if c in pdf.columns]
    cols = list(dict.fromkeys(cols))
    df = pdf[cols].dropna().copy()
    if len(df) < 30: return None
    
    xcols = [xvar] + [c for c in ctrls if c in df.columns and c != xvar]
    df["const"] = 1.0
    all_x = ["const"] + xcols
    y = df[yvar].values
    X = df[all_x].values
    n, k = X.shape
    G = df["company_id"].nunique()
    
    try:
        XtX_inv = np.linalg.inv(X.T @ X)
    except np.linalg.LinAlgError:
        return None
    beta = XtX_inv @ (X.T @ y)
    resid = y - X @ beta
    
    firms = df["company_id"].values
    unique_firms = np.unique(firms)
    meat = np.zeros((k, k))
    for f in unique_firms:
        mask = firms == f
        Xg = X[mask]
        eg = resid[mask]
        score = Xg.T @ eg
        meat += np.outer(score, score)
    V = (G / (G - 1)) * ((n - 1) / (n - k)) * XtX_inv @ meat @ XtX_inv
    se = np.sqrt(np.diag(V))
    
    tss = np.sum((y - y.mean())**2)
    rss = np.sum(resid**2)
    r2 = 1 - rss / tss if tss > 0 else 0
    
    idx = 1 # xvar
    t_stat = beta[idx] / se[idx] if se[idx] > 0 else 0
    p_val = math.erfc(abs(t_stat) / math.sqrt(2))
    
    return {
        "outcome": yvar, "x_var": xvar, "beta": float(beta[idx]),
        "se": float(se[idx]), "t": float(t_stat), "p": float(p_val),
        "n": int(n), "firms": int(G), "r2": float(r2)
    }

# Choose primary panel
best_lag = 1
P = panels[best_lag]

ctrls_cii = ["LogSalary_mean", "seniority_mean", "n_postings"]
ctrls_sal = ["seniority_mean", "n_postings"]
ctrls_int = ["LogSalary_mean", "seniority_mean", "n_postings"]

print(f"\n--- Model 1: TWFE Channel 1 (CII -> Ratings, Lag={best_lag}) ---")
r_twfe_cii = []
for o in OUTCOMES_8:
    res = run_twfe(P, "CII_mean", o, ctrls_cii)
    if res:
        res["lag"] = best_lag; res["model"] = "TWFE"
        r_twfe_cii.append(res)
        s = "***" if res["p"] < .01 else "**" if res["p"] < .05 else "*" if res["p"] < .1 else ""
        print(f"  {o:<28s} β={res['beta']:>7.4f}  se={res['se']:.4f}  p={res['p']:.4f} {s:>3s}")

print(f"\n--- Model 2: TWFE Channel 2 (LogSalary -> Ratings, Lag={best_lag}) ---")
r_twfe_sal = []
for o in OUTCOMES_8:
    res = run_twfe(P, "LogSalary_mean", o, ctrls_sal)
    if res:
        res["lag"] = best_lag; res["model"] = "TWFE"
        r_twfe_sal.append(res)
        s = "***" if res["p"] < .01 else "**" if res["p"] < .05 else "*" if res["p"] < .1 else ""
        print(f"  {o:<28s} β={res['beta']:>7.4f}  se={res['se']:.4f}  p={res['p']:.4f} {s:>3s}")

print(f"\n--- Model 3: TWFE Channel 3 (Intrinsic -> Ratings, Lag={best_lag}) ---")
r_twfe_int = []
for o in OUTCOMES_8:
    res = run_twfe(P, "Intrinsic_mean", o, ctrls_int)
    if res:
        res["lag"] = best_lag; res["model"] = "TWFE"
        r_twfe_int.append(res)
        s = "***" if res["p"] < .01 else "**" if res["p"] < .05 else "*" if res["p"] < .1 else ""
        print(f"  {o:<28s} β={res['beta']:>7.4f}  se={res['se']:.4f}  p={res['p']:.4f} {s:>3s}")

print(f"\n--- Model 4: Cross-Sectional Pooled OLS (CII -> Ratings, Lag={best_lag}) ---")
r_pool_cii = []
for o in OUTCOMES_8:
    res = run_pooled_ols(P, "CII_mean", o, ctrls_cii)
    if res:
        res["lag"] = best_lag; res["model"] = "Pooled_OLS"
        r_pool_cii.append(res)
        s = "***" if res["p"] < .01 else "**" if res["p"] < .05 else "*" if res["p"] < .1 else ""
        print(f"  {o:<28s} β={res['beta']:>7.4f}  se={res['se']:.4f}  p={res['p']:.4f} {s:>3s}")

# Lag sensitivity for CII -> overall_rating
print("\n--- Lag Sensitivity for CII -> Overall Rating ---")
lag_evals = []
for lag_k in sorted(panels.keys()):
    res = run_twfe(panels[lag_k], "CII_mean", "overall_rating", ctrls_cii)
    if res:
        res["lag"] = lag_k
        lag_evals.append(res)
        s = "***" if res["p"] < .01 else "**" if res["p"] < .05 else "*" if res["p"] < .1 else ""
        print(f"  Lag {lag_k} (N={res['n']}): β={res['beta']:>7.4f}  se={res['se']:.4f}  p={res['p']:.4f} {s:>3s}")

# ═══════════════════════════════════════════════════════════════
# 8. BENJAMINI-HOCHBERG FDR CORRECTION
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("STEP 7: Benjamini-Hochberg Multiple-Testing Correction")
print("=" * 65)

def apply_bh(res_list):
    if not res_list: return
    n = len(res_list)
    pvals = np.array([r["p"] for r in res_list])
    order = np.argsort(pvals)
    adj = np.ones(n)
    for rank, idx in enumerate(order, 1):
        adj[idx] = pvals[idx] * n / rank
    # enforce backward monotonicity
    for i in range(n - 2, -1, -1):
        adj[order[i]] = min(adj[order[i]], adj[order[i+1]])
    for i, r in enumerate(res_list):
        r["p_bh"] = min(adj[i], 1.0)

for rl in [r_twfe_cii, r_twfe_sal, r_twfe_int, r_pool_cii]:
    apply_bh(rl)

# Save combined regression results
all_reg_df = pd.DataFrame(r_twfe_cii + r_twfe_sal + r_twfe_int + r_pool_cii)
all_reg_df.to_csv(OUT / "clean_regression_results.csv", index=False)
P.to_csv(OUT / "clean_merged_panel.csv", index=False)
print("Saved clean_regression_results.csv and clean_merged_panel.csv")

# ═══════════════════════════════════════════════════════════════
# 9. PUBLICATION CHARTS
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("STEP 8: Generating Clean Publication Figures")
print("=" * 65)

# Figure 1: Three-Channel TWFE Coefficient Plot
fig, axes = plt.subplots(1, 3, figsize=(18, 6), sharey=True)
configs = [
    (r_twfe_cii, "Channel 1: Credential Intensity (CII)", axes[0]),
    (r_twfe_sal, "Channel 2: Log Advertised Salary", axes[1]),
    (r_twfe_int, "Channel 3: Intrinsic Motivation Signals", axes[2])
]

labels_clean = [o.replace("rating_", "").replace("_", " ").title() for o in OUTCOMES_8]

for r_list, title, ax in configs:
    bs = [r["beta"] for r in r_list]
    ses = [r["se"] for r in r_list]
    ps = [r["p_bh"] for r in r_list]
    cols = ["#d32f2f" if p < 0.05 else "#1976d2" if p < 0.10 else "#757575" for p in ps]
    
    y_pos = range(len(labels_clean))
    ax.barh(y_pos, bs, xerr=[1.96 * s for s in ses], color=cols, edgecolor="black", height=0.6, capsize=3)
    ax.axvline(0, color="black", linestyle="--", linewidth=0.8)
    ax.set_title(title, fontweight="bold", fontsize=11)
    ax.set_xlabel("TWFE Coefficient (β)", fontsize=10)
    ax.invert_yaxis()

axes[0].set_yticks(range(len(labels_clean)))
axes[0].set_yticklabels(labels_clean, fontsize=10)

plt.tight_layout()
fig.savefig(OUT / "clean_three_channel_coefficients.png", dpi=200, bbox_inches="tight")
plt.close()
print("  Generated clean_three_channel_coefficients.png")

# Figure 2: Lag Sensitivity Comparison
fig, ax = plt.subplots(figsize=(8, 5))
lags_x = [r["lag"] for r in lag_evals]
betas_y = [r["beta"] for r in lag_evals]
ses_y = [r["se"] for r in lag_evals]
pvals_y = [r["p"] for r in lag_evals]
cols = ["#d32f2f" if p < 0.05 else "#1976d2" if p < 0.10 else "#9e9e9e" for p in pvals_y]

ax.bar(lags_x, betas_y, yerr=[1.96 * s for s in ses_y], color=cols, edgecolor="black", capsize=5, width=0.5)
ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
ax.set_xlabel("Lag Structure (Quarters)", fontsize=11)
ax.set_ylabel("CII Coefficient on Overall Rating (β)", fontsize=11)
ax.set_title("CII Effect on Employee Rating Across Lag Windows", fontweight="bold", fontsize=12)
ax.set_xticks(lags_x)
for l, b, s, p in zip(lags_x, betas_y, ses_y, pvals_y):
    txt = "p<0.01***" if p < .01 else f"p={p:.3f}"
    ax.annotate(txt, (l, b + (1.96 * s if b >= 0 else -1.96 * s - 0.02)), ha="center", fontsize=9)

plt.tight_layout()
fig.savefig(OUT / "clean_lag_sensitivity.png", dpi=200, bbox_inches="tight")
plt.close()
print("  Generated clean_lag_sensitivity.png")

# Figure 3: Cross-Sectional Scatter (Firm Means)
fm = P.groupby("company_id").agg(cii=("CII_mean", "mean"), rating=("overall_rating", "mean"), n=("overall_rating", "count")).reset_index()
fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(fm["cii"], fm["rating"], s=fm["n"] * 8, alpha=0.6, edgecolors="black", color="#1976d2")
z = np.polyfit(fm["cii"], fm["rating"], 1)
xl = np.linspace(fm["cii"].min(), fm["cii"].max(), 100)
ax.plot(xl, np.polyval(z, xl), "r--", linewidth=2, label=f"Fit Slope: {z[0]:.3f}")
r_val = fm["cii"].corr(fm["rating"])
ax.set_xlabel("Firm Mean Credential Intensity Index (CII)", fontsize=11)
ax.set_ylabel("Firm Mean Overall Rating (AmbitionBox)", fontsize=11)
ax.set_title(f"Cross-Sectional Firm Correlation: CII vs Rating (r = {r_val:.3f})", fontweight="bold", fontsize=12)
ax.legend(frameon=True)
plt.tight_layout()
fig.savefig(OUT / "clean_firm_scatter.png", dpi=200, bbox_inches="tight")
plt.close()
print("  Generated clean_firm_scatter.png")

print("\n" + "=" * 65)
print("CLEAN PIPELINE EXECUTION FINISHED SUCCESSFULLY!")
print("=" * 65)

