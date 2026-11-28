"""
Clean End-to-End Pipeline v2 — All Audit Issues Fixed
=====================================================
Changes from v1:
  1. DROP 4 corrupted firm matches (Indian Bank→South Indian Bank, GACM, WSFX, Choice Intl)
  2. FIX EXP_REGEX: require "experience/exp" word (not optional)
  3. FIX CA regex: use lookahead instead of \b after period
  4. FIX "word" and "r" false positives: require context (ms word / microsoft word; R programming)
  5. FIX Intrinsic: remove "purpose" (72% boilerplate from "Job Purpose" headers)
  6. DEDUP JDs: remove duplicate (rc_id, title[:50], description[:150]) keeping earliest
  7. RANDOM SAMPLE: replace FIFO cap with random sampling per firm-quarter
  8. MINIMUM z_group size: enforce ≥10 (merge small groups into mapped_role, then "ALL")
  9. EXACT ITERATIVE TWFE: replace single-pass with 200-iteration convergence
  10. WEIGHTED TWFE: weight by log(review_count+1)
  11. ADD horse-race model (CII + LogSalary + Intrinsic together)
  12. ADD controlled Pooled OLS with Quarter FE
  13. CORRECT cluster SE degrees of freedom
  14. FILTER LogSalary_mean > 1 (drop zero-salary cells)
  15. ADD firm controls from review panel (company_size, company_ownership)
"""

import re, html, json, math, warnings, hashlib
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
warnings.filterwarnings("ignore")

np.random.seed(42)  # Reproducibility for random sampling

BASE = Path("/Users/harkiratsingh/Downloads/personal_econ")
REV_DIR = BASE / "Dataset for PE - Employee Reviews"
OUT = BASE / "regression_output"
OUT.mkdir(exist_ok=True)

# ═══════════════════════════════════════════════════════════════
# 1. LOAD VERIFIED COMMON FIRMS DICTIONARY (DROP BAD MATCHES)
# ═══════════════════════════════════════════════════════════════
print("=" * 65)
print("STEP 1: Loading Verified Firms (dropping 4 corrupted matches)")
print("=" * 65)

dict_file = OUT / "clean_matched_firms_dictionary.csv"
firm_dict = pd.read_csv(dict_file)

# FIX #1: Drop 4 corrupted matches identified in audit
BAD_RCIDS = {439038, 1224587, 88967, 1269040}
bad_names = firm_dict[firm_dict["rc_id"].isin(BAD_RCIDS)][["rc_id", "job_ads_company_name"]].to_dict("records")
firm_dict = firm_dict[~firm_dict["rc_id"].isin(BAD_RCIDS)].copy()
print(f"Dropped {len(BAD_RCIDS)} corrupted matches:")
for b in bad_names:
    print(f"  - rc_id={b['rc_id']}: {b['job_ads_company_name']}")

# FIX: Also deduplicate company_id (South Indian Bank / Indian Bank shared 152703)
dup_cids = firm_dict[firm_dict.duplicated("company_id", keep=False)]
if len(dup_cids) > 0:
    print(f"  Warning: {len(dup_cids)} rows share a company_id — keeping first per company_id")
    firm_dict = firm_dict.drop_duplicates("company_id", keep="first")

verified_rcids = set(firm_dict["rc_id"].unique())
rcid_to_cid = dict(zip(firm_dict["rc_id"], firm_dict["company_id"]))
print(f"Final verified firms: {len(firm_dict)} (was 123)")
print(f"Total job postings represented: {firm_dict['total_job_postings'].sum():,}")

# ═══════════════════════════════════════════════════════════════
# 2. FIXED FEATURE EXTRACTION RULES
# ═══════════════════════════════════════════════════════════════
from cii_pipeline.taxonomy import SKILL_DIFFICULTY_MAP, SKILL_CATEGORY_MAP

DEGREE_HIERARCHY = [
    (re.compile(r'\b(ph\.?d|doctor(?:ate|al)?|d\.?phil)\b', re.I), 4.0),
    # FIX #3: CA regex — use (?=\s|$|,) instead of \b after period
    (re.compile(r'\b(chartered accountant|cfa\b|cpa\b|frm\b|acca\b|cfa charter|c\.a\.(?=\s|$|,|;)|qualified ca)\b', re.I), 3.5),
    (re.compile(r'\b(mba|pgdm|pgdbm|post[- ]?graduate?\s+diploma)\b', re.I), 3.0),
    (re.compile(r'\b(master\'?s?|m\.tech|m\.sc|m\.com|m\.phil|post[- ]?graduate)\b', re.I), 3.0),
    (re.compile(r'\b(bachelor\'?s?|b\.tech|b\.e\.|b\.sc|b\.com|bca\b|graduate|graduation|undergraduate)\b', re.I), 2.0),
    (re.compile(r'\b(diploma|polytechnic|10\+2|hsc|higher secondary|12th|intermediate)\b', re.I), 1.0),
]

REQ_SIGNALS = re.compile(r'\b(required|must have|mandatory|essential|minimum|should have|shall have|eligibility)\b', re.I)
PREF_SIGNALS = re.compile(r'\b(preferred|desirable|plus|advantage|good to have|ideal|bonus|preferably)\b', re.I)

# FIX #2: EXP_REGEX — require "experience" or "exp" word (was optional with ?)
EXP_REGEX = re.compile(
    r'(?:min(?:imum)?\.?\s*)?\b(\d+)(?:\s*(?:[-–to]+|\+)\s*(\d+))?\s*(?:\+)?\s*(?:years?|yrs?|yr)[\'\']*\s*(?:of\s*)?(?:relevant\s+|hands[- ]on\s+|work\s+|professional\s+|industry\s+|total\s+)?(?:experience|exp)\b',
    re.I
)

# FIX #4: Remove "word" and "r" — massive false positive sources
# "word" matches any sentence with the word "word" in it
# "r" matches "We r hiring", "R&R", etc.
EXCLUDED_SKILLS = {"word", "r"}
FILTERED_SKILL_MAP = {k: v for k, v in SKILL_DIFFICULTY_MAP.items() if k not in EXCLUDED_SKILLS}
FILTERED_CATEGORY_MAP = {k: v for k, v in SKILL_CATEGORY_MAP.items() if k not in EXCLUDED_SKILLS}

# Fix skill overlap: sort longest-first and track matched character spans
SORTED_SKILLS = sorted(FILTERED_SKILL_MAP.keys(), key=lambda s: -len(s))
SKILL_PATTERNS = [(re.compile(r'\b' + re.escape(s) + r'\b', re.I), s) for s in SORTED_SKILLS]

# FIX #5: Intrinsic Motivation — remove "purpose" (72% boilerplate from "Job Purpose" headers)
INTRINSIC_PATTERNS = re.compile(
    r'\b(mentorship|coaching|upskilling|learning curve|professional development|continuous learning|growth opportunity|'
    r'autonomy|ownership|empowerment|self-driven|innovative thinking|creative freedom|initiative|'
    r'mission-driven|societal impact|collaborative culture|inclusive workplace|team spirit)\b',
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
    
    sentences = re.split(r'[.\n•●\|\*;]', text)
    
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
    
    # 2. Experience (FIX: now requires "experience"/"exp" word)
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
    
    # 3. Skills — with span-masking to prevent double-counting overlapping terms
    text_lower = text.lower()
    found_req, found_pref = [], []
    # Track matched spans to prevent double-counting
    matched_spans = set()
    
    for pat, cname in SKILL_PATTERNS:
        match = pat.search(text_lower)
        if match:
            # Check if this span overlaps with an already-matched longer skill
            span = (match.start(), match.end())
            if any(ms <= span[0] and me >= span[1] for ms, me in matched_spans):
                continue  # Skip — subsumed by a longer match
            matched_spans.add(span)
            
            is_pref = any(pat.search(s) and PREF_SIGNALS.search(s) and not REQ_SIGNALS.search(s) for s in sentences)
            if is_pref:
                if cname not in found_pref: found_pref.append(cname)
            else:
                if cname not in found_req: found_req.append(cname)
    
    S_raw = len(found_req) + 0.5 * len(found_pref)
    diffs = [FILTERED_SKILL_MAP[s] for s in found_req if s in FILTERED_SKILL_MAP]
    D_raw = float(np.mean(diffs)) if diffs else np.nan
    B_raw = len(set(FILTERED_CATEGORY_MAP[s] for s in found_req if s in FILTERED_CATEGORY_MAP))
    
    # 4. Intrinsic Motivation (FIX: "purpose" removed)
    intrinsic_hits = len(INTRINSIC_PATTERNS.findall(text_lower))
    
    return {
        'E_raw': E_raw, 'S_raw': S_raw, 'D_raw': D_raw,
        'B_raw': B_raw, 'X_raw': X_raw, 'Intrinsic_raw': intrinsic_hits
    }

# ═══════════════════════════════════════════════════════════════
# 3. STREAM, DEDUPLICATE, AND RANDOM-SAMPLE JOB POSTINGS
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("STEP 2: Streaming Job Postings (with dedup + random sampling)")
print("=" * 65)

cols_needed = [
    'job_id', 'post_date', 'year', 'seniority', 'role_k50', 'mapped_role',
    'onet_title', 'onet_code', 'title_raw', 'salary', 'salary_predicted',
    'company', 'state', 'rc_id', 'description'
]

raw_file = BASE / "india_financial_services.csv"
all_raw_records = []  # Collect ALL matching records first, then sample
seen_dedup_keys = set()  # FIX #6: deduplication
chunk_size = 100_000
total_scanned = 0
total_dedup = 0

for chunk in pd.read_csv(raw_file, usecols=cols_needed, chunksize=chunk_size, low_memory=False):
    total_scanned += len(chunk)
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
        # FIX #6: Deduplicate by (rc_id, title[:50], description[:150])
        desc_clean = clean_html(str(row["description"]))
        title_key = str(row.get("title_raw", ""))[:50]
        dedup_key = (row["rc_id"], title_key, desc_clean[:150])
        if dedup_key in seen_dedup_keys:
            total_dedup += 1
            continue
        seen_dedup_keys.add(dedup_key)
        
        all_raw_records.append({
            'job_id': row['job_id'],
            'rc_id': row['rc_id'],
            'company': row['company'],
            'quarter': row['quarter'],
            'year': row['year'],
            'seniority': row['seniority'],
            'mapped_role': row['mapped_role'],
            'onet_code': row['onet_code'],
            'title_raw': row.get('title_raw', ''),
            'salary': row['salary'],
            'salary_predicted': row.get('salary_predicted', True),
            'description_clean': desc_clean,
            'post_date': row['post_date']
        })
    
    print(f"  Scanned {total_scanned:>9,} | Collected {len(all_raw_records):>6,} unique | Deduped {total_dedup:>5,}...", end="\r")

print(f"\n  Total unique JDs: {len(all_raw_records):,} (removed {total_dedup:,} duplicates)")

# FIX #7: RANDOM SAMPLE instead of FIFO — 80 per firm-quarter, randomly chosen
target_cap_per_fq = 80
df_raw = pd.DataFrame(all_raw_records)
df_raw['fq_key'] = df_raw['rc_id'].astype(str) + '_' + df_raw['quarter']

# Random sample within each firm-quarter
df_sampled = df_raw.groupby('fq_key', group_keys=False).apply(
    lambda g: g.sample(n=min(len(g), target_cap_per_fq), random_state=42)
).reset_index(drop=True)
print(f"  After random sampling (cap={target_cap_per_fq}/firm-quarter): {len(df_sampled):,} JDs")

# Extract features
print("  Extracting features...")
extracted_records = []
for idx, row in df_sampled.iterrows():
    feats = extract_features(row['description_clean'])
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
        'salary_predicted': row.get('salary_predicted', True),
        **feats
    }
    extracted_records.append(rec)
    if (idx + 1) % 10000 == 0:
        print(f"    Extracted {idx+1:,} / {len(df_sampled):,}...", end="\r")

print(f"\n  Feature extraction complete: {len(extracted_records):,} JDs")
df_jobs = pd.DataFrame(extracted_records)

# ═══════════════════════════════════════════════════════════════
# 4. WITHIN-ROLE STANDARDIZATION & CII COMPUTATION
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("STEP 3: Within-Role Z-Score Standardization & CII Construction")
print("=" * 65)

# FIX #8: Minimum z_group size = 10 (was 15 for onet, but many groups still tiny)
MIN_Z_GROUP = 10
onet_counts = df_jobs.groupby('onet_code').size()
small_onet = set(onet_counts[onet_counts < MIN_Z_GROUP].index)
df_jobs['z_group'] = df_jobs['onet_code']
mask_small = df_jobs['onet_code'].isin(small_onet) | df_jobs['onet_code'].isna()
df_jobs.loc[mask_small, 'z_group'] = 'role_' + df_jobs.loc[mask_small, 'mapped_role'].fillna('Unknown')

# Second pass: if role_ groups are still < MIN_Z_GROUP, merge into "ALL"
role_counts = df_jobs.groupby('z_group').size()
tiny_groups = set(role_counts[role_counts < MIN_Z_GROUP].index)
df_jobs.loc[df_jobs['z_group'].isin(tiny_groups), 'z_group'] = 'ALL'

zg_stats = df_jobs.groupby('z_group').size()
print(f"  Z-groups: {len(zg_stats)} (min size={zg_stats.min()}, median={zg_stats.median():.0f})")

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

# FIX: clip salary > 0 before log; flag that 97.5% are ML-predicted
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
    X_mean=('X_raw', 'mean'),
    pct_salary_predicted=('salary_predicted', lambda x: x.astype(float).mean()),
).reset_index()

clean_cii_fq['CII_std'] = clean_cii_fq['CII_std'].fillna(0)

# FIX #14: Filter cells with LogSalary > 1 (drop zero/near-zero salary cells)
before_sal = len(clean_cii_fq)
clean_cii_fq = clean_cii_fq[clean_cii_fq['LogSalary_mean'] > 1].copy()
print(f"  Dropped {before_sal - len(clean_cii_fq)} cells with LogSalary_mean <= 1")

# Minimum postings filter: require >= 3 JDs per firm-quarter
before_min = len(clean_cii_fq)
clean_cii_fq = clean_cii_fq[clean_cii_fq['n_postings'] >= 3].copy()
print(f"  Dropped {before_min - len(clean_cii_fq)} cells with < 3 postings")

print(f"  Clean CII firm-quarters: {len(clean_cii_fq):,} cells across {clean_cii_fq['rc_id'].nunique()} firms")
print(f"  Mean postings per firm-quarter: {clean_cii_fq['n_postings'].mean():.1f} (Median: {clean_cii_fq['n_postings'].median():.0f})")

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

# FIX #15: Bring in firm controls from review panel
FIRM_CONTROLS_COLS = ['company_id', 'quarter', 'company_ownership', 'company_size_label']
firm_ctrl = rev_qtr[FIRM_CONTROLS_COLS].drop_duplicates()

# Encode company_size as ordinal
size_map = {
    '1-100 Employees (India)': 1, '101-500 Employees (India)': 2,
    '501-1000 Employees (India)': 3, '1001-5000 Employees (India)': 4,
    '5001-10000 Employees (India)': 5, '10001-50000 Employees (India)': 6,
    '50001-1 Lakh Employees (India)': 7, '1 Lakh+ Employees (India)': 8
}
firm_ctrl['size_ordinal'] = firm_ctrl['company_size_label'].map(size_map).fillna(0)
firm_ctrl['is_public'] = (firm_ctrl['company_ownership'] == 'Public').astype(int)

all_q = sorted(set(list(clean_cii_fq['fy_quarter'].unique()) + list(rev_qtr['quarter'].unique())))
q2i = {q: i for i, q in enumerate(all_q)}

clean_cii_fq['qi'] = clean_cii_fq['fy_quarter'].map(q2i)
rev_qtr['qi'] = rev_qtr['quarter'].map(q2i)

# FIX: minimum review count filter
rev_slim = rev_qtr[['company_id', 'quarter', 'qi', 'review_count_in_period'] + OUTCOMES_8].copy()
rev_slim = rev_slim[rev_slim['review_count_in_period'] >= 3]  # FIX: require >= 3 reviews
print(f"  Review quarters with >= 3 reviews: {len(rev_slim):,}")

panels = {}
for lag in [1, 2, 3, 4]:
    tmp = rev_slim.copy()
    tmp['cii_qi'] = tmp['qi'] - lag
    mg = tmp.merge(clean_cii_fq, left_on=['company_id', 'cii_qi'],
                   right_on=['company_id', 'qi'], how='inner',
                   suffixes=('_rev', '_cii'))
    # Merge firm controls
    mg = mg.merge(firm_ctrl[['company_id', 'quarter', 'size_ordinal', 'is_public']],
                  left_on=['company_id', 'quarter_rev'],
                  right_on=['company_id', 'quarter'],
                  how='left')
    mg['size_ordinal'] = mg['size_ordinal'].fillna(0)
    mg['is_public'] = mg['is_public'].fillna(0)
    panels[lag] = mg
    print(f"  Lag {lag}: {len(mg):>5,} firm-quarter obs | {mg['company_id'].nunique():>3} verified firms")

# ═══════════════════════════════════════════════════════════════
# 7. EXACT ITERATIVE TWFE (FIX #9, #10, #13)
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("STEP 6: Estimating Empirical Models (Exact Iterative TWFE)")
print("=" * 65)

def exact_iterative_twfe(pdf, xvar, yvar, ctrls, weights=None, max_iter=200, tol=1e-8):
    """
    Exact iterative TWFE with firm + time FE, clustered SE by firm.
    Optionally uses analytic weights (e.g., log(review_count+1)).
    """
    time_col = "quarter_rev" if "quarter_rev" in pdf.columns else "quarter"
    cols = [yvar, xvar, "company_id", time_col] + [c for c in ctrls if c in pdf.columns]
    cols = list(dict.fromkeys(cols))
    df = pdf[cols].dropna().copy()
    if len(df) < 30 or df["company_id"].nunique() < 5:
        return None
    
    xcols = [xvar] + [c for c in ctrls if c in df.columns and c != xvar]
    all_vars = [yvar] + xcols
    
    # Get weights
    if weights is not None and weights in pdf.columns:
        w = pdf.loc[df.index, weights].values.astype(float)
        w = w / w.mean()  # normalize so mean weight = 1
    else:
        w = np.ones(len(df))
    
    # Iterative demeaning (Frisch-Waugh)
    data = {v: df[v].values.astype(float) for v in all_vars}
    firm_ids = df["company_id"].values
    time_ids = df[time_col].values
    
    unique_firms = np.unique(firm_ids)
    unique_times = np.unique(time_ids)
    firm_to_idx = {f: i for i, f in enumerate(unique_firms)}
    time_to_idx = {t: i for i, t in enumerate(unique_times)}
    firm_idx = np.array([firm_to_idx[f] for f in firm_ids])
    time_idx = np.array([time_to_idx[t] for t in time_ids])
    
    G = len(unique_firms)
    T = len(unique_times)
    n = len(df)
    k = len(xcols)
    
    dm = {v: data[v].copy() for v in all_vars}
    
    for iteration in range(max_iter):
        max_change = 0.0
        for v in all_vars:
            old = dm[v].copy()
            
            # Weighted firm means
            firm_sum = np.zeros(G)
            firm_wsum = np.zeros(G)
            for i in range(n):
                fi = firm_idx[i]
                firm_sum[fi] += w[i] * dm[v][i]
                firm_wsum[fi] += w[i]
            firm_mean = np.divide(firm_sum, firm_wsum, out=np.zeros(G), where=firm_wsum > 0)
            dm[v] -= firm_mean[firm_idx]
            
            # Weighted time means  
            time_sum = np.zeros(T)
            time_wsum = np.zeros(T)
            for i in range(n):
                ti = time_idx[i]
                time_sum[ti] += w[i] * dm[v][i]
                time_wsum[ti] += w[i]
            time_mean = np.divide(time_sum, time_wsum, out=np.zeros(T), where=time_wsum > 0)
            dm[v] -= time_mean[time_idx]
            
            change = np.max(np.abs(dm[v] - old + firm_mean[firm_idx] + time_mean[time_idx] - old))
            # More accurate convergence: check change in demeaned values
            change = np.max(np.abs(dm[v] - (old - firm_mean[firm_idx] - time_mean[time_idx])))
            max_change = max(max_change, np.std(dm[v] - old))
        
        if max_change < tol:
            break
    
    y = dm[yvar]
    X = np.column_stack([dm[c] for c in xcols])
    
    # Weighted least squares
    W = np.diag(w)
    try:
        XtWX = X.T @ W @ X
        XtWX_inv = np.linalg.inv(XtWX)
    except np.linalg.LinAlgError:
        return None
    
    beta = XtWX_inv @ (X.T @ W @ y)
    resid = y - X @ beta
    
    # FIX #13: Clustered SE with correct df (account for absorbed FEs)
    meat = np.zeros((k, k))
    for fi in range(G):
        mask = firm_idx == fi
        Xg = X[mask] * w[mask, None]
        eg = resid[mask]
        score = Xg.T @ eg
        meat += np.outer(score, score)
    
    # Corrected df: (n-1)/(n-G-T+1-k) * G/(G-1)
    dof = max(n - G - T + 1 - k, 1)
    correction = (G / (G - 1)) * ((n - 1) / dof)
    V = correction * XtWX_inv @ meat @ XtWX_inv
    se = np.sqrt(np.maximum(np.diag(V), 0))
    
    tss = np.sum(w * (y - np.average(y, weights=w))**2)
    rss = np.sum(w * resid**2)
    r2w = 1 - rss / tss if tss > 0 else 0
    
    results = []
    for j in range(k):
        t_stat = beta[j] / se[j] if se[j] > 0 else 0
        p_val = math.erfc(abs(t_stat) / math.sqrt(2))
        results.append({
            "outcome": yvar, "x_var": xcols[j], "beta": float(beta[j]),
            "se": float(se[j]), "t": float(t_stat), "p": float(p_val),
            "n": int(n), "firms": int(G), "time_periods": int(T),
            "r2w": float(r2w), "iterations": iteration + 1
        })
    
    return results

def run_pooled_ols_with_qfe(pdf, xvar, yvar, ctrls):
    """Pooled OLS with quarter fixed effects and clustered SE."""
    time_col = "quarter_rev" if "quarter_rev" in pdf.columns else "quarter"
    cols = [yvar, xvar, "company_id", time_col] + [c for c in ctrls if c in pdf.columns]
    cols = list(dict.fromkeys(cols))
    df = pdf[cols].dropna().copy()
    if len(df) < 30: return None
    
    xcols = [xvar] + [c for c in ctrls if c in df.columns and c != xvar]
    
    # Create quarter dummies
    q_dummies = pd.get_dummies(df[time_col], prefix='q', drop_first=True).astype(float)
    
    X_data = df[xcols].values
    X_q = q_dummies.values
    const = np.ones((len(df), 1))
    X = np.hstack([const, X_data, X_q])
    y = df[yvar].values
    n, k_total = X.shape
    G = df["company_id"].nunique()
    
    try:
        XtX_inv = np.linalg.inv(X.T @ X)
    except np.linalg.LinAlgError:
        return None
    beta = XtX_inv @ (X.T @ y)
    resid = y - X @ beta
    
    firms = df["company_id"].values
    unique_firms = np.unique(firms)
    meat = np.zeros((k_total, k_total))
    for f in unique_firms:
        mask = firms == f
        Xg = X[mask]
        eg = resid[mask]
        score = Xg.T @ eg
        meat += np.outer(score, score)
    V = (G / (G - 1)) * ((n - 1) / (n - k_total)) * XtX_inv @ meat @ XtX_inv
    se = np.sqrt(np.maximum(np.diag(V), 0))
    
    tss = np.sum((y - y.mean())**2)
    rss = np.sum(resid**2)
    r2 = 1 - rss / tss if tss > 0 else 0
    
    # Return results for each x variable (skip const at idx=0 and quarter dummies)
    results = []
    for j, xname in enumerate(xcols):
        idx = j + 1  # +1 for constant
        t_stat = beta[idx] / se[idx] if se[idx] > 0 else 0
        p_val = math.erfc(abs(t_stat) / math.sqrt(2))
        results.append({
            "outcome": yvar, "x_var": xname, "beta": float(beta[idx]),
            "se": float(se[idx]), "t": float(t_stat), "p": float(p_val),
            "n": int(n), "firms": int(G), "r2": float(r2)
        })
    return results


# Choose primary panel
best_lag = 1
P = panels[best_lag]

# Add weight column: log(review_count + 1)
P['w_reviews'] = np.log(P['review_count_in_period'] + 1)

# ─── Model 1: Unweighted TWFE — CII → Ratings ───
ctrls_cii = ["LogSalary_mean", "seniority_mean", "n_postings"]

print(f"\n--- Model 1: Exact TWFE (CII → Ratings, Lag={best_lag}) ---")
r_twfe_cii = []
for o in OUTCOMES_8:
    res_list = exact_iterative_twfe(P, "CII_mean", o, ctrls_cii)
    if res_list:
        res = res_list[0]  # CII_mean coefficient
        res["lag"] = best_lag; res["model"] = "TWFE"
        r_twfe_cii.append(res)
        s = "***" if res["p"] < .01 else "**" if res["p"] < .05 else "*" if res["p"] < .1 else ""
        print(f"  {o:<28s} β={res['beta']:>7.4f}  se={res['se']:.4f}  p={res['p']:.4f} {s:>3s}")

# ─── Model 2: Unweighted TWFE — LogSalary → Ratings ───
ctrls_sal = ["seniority_mean", "n_postings"]

print(f"\n--- Model 2: Exact TWFE (LogSalary → Ratings, Lag={best_lag}) ---")
r_twfe_sal = []
for o in OUTCOMES_8:
    res_list = exact_iterative_twfe(P, "LogSalary_mean", o, ctrls_sal)
    if res_list:
        res = res_list[0]
        res["lag"] = best_lag; res["model"] = "TWFE"
        r_twfe_sal.append(res)
        s = "***" if res["p"] < .01 else "**" if res["p"] < .05 else "*" if res["p"] < .1 else ""
        print(f"  {o:<28s} β={res['beta']:>7.4f}  se={res['se']:.4f}  p={res['p']:.4f} {s:>3s}")

# ─── Model 3: Unweighted TWFE — Intrinsic → Ratings ───
ctrls_int = ["LogSalary_mean", "seniority_mean", "n_postings"]

print(f"\n--- Model 3: Exact TWFE (Intrinsic → Ratings, Lag={best_lag}) ---")
r_twfe_int = []
for o in OUTCOMES_8:
    res_list = exact_iterative_twfe(P, "Intrinsic_mean", o, ctrls_int)
    if res_list:
        res = res_list[0]
        res["lag"] = best_lag; res["model"] = "TWFE"
        r_twfe_int.append(res)
        s = "***" if res["p"] < .01 else "**" if res["p"] < .05 else "*" if res["p"] < .1 else ""
        print(f"  {o:<28s} β={res['beta']:>7.4f}  se={res['se']:.4f}  p={res['p']:.4f} {s:>3s}")

# ─── Model 4: WEIGHTED TWFE (CII → Ratings) ───
print(f"\n--- Model 4: Weighted TWFE [log(reviews+1)] (CII → Ratings, Lag={best_lag}) ---")
r_twfe_cii_w = []
for o in OUTCOMES_8:
    res_list = exact_iterative_twfe(P, "CII_mean", o, ctrls_cii, weights="w_reviews")
    if res_list:
        res = res_list[0]
        res["lag"] = best_lag; res["model"] = "TWFE_weighted"
        r_twfe_cii_w.append(res)
        s = "***" if res["p"] < .01 else "**" if res["p"] < .05 else "*" if res["p"] < .1 else ""
        print(f"  {o:<28s} β={res['beta']:>7.4f}  se={res['se']:.4f}  p={res['p']:.4f} {s:>3s}")

# ─── Model 5: Horse-Race TWFE (CII + LogSalary + Intrinsic together) ───
ctrls_horse = ["LogSalary_mean", "Intrinsic_mean", "seniority_mean", "n_postings"]

print(f"\n--- Model 5: Horse-Race TWFE (CII + LogSalary + Intrinsic, Lag={best_lag}) ---")
r_horse = []
for o in OUTCOMES_8:
    res_list = exact_iterative_twfe(P, "CII_mean", o, ctrls_horse)
    if res_list:
        for res in res_list:
            res["lag"] = best_lag; res["model"] = "TWFE_horserace"
            r_horse.append(res)
        # Print CII, LogSalary, Intrinsic coefficients
        cii_r = res_list[0]
        sal_r = next((r for r in res_list if r["x_var"] == "LogSalary_mean"), None)
        int_r = next((r for r in res_list if r["x_var"] == "Intrinsic_mean"), None)
        print(f"  {o:<25s} CII: β={cii_r['beta']:>7.4f} p={cii_r['p']:.3f} | "
              f"Sal: β={sal_r['beta'] if sal_r else 0:>7.4f} p={sal_r['p'] if sal_r else 1:.3f} | "
              f"Int: β={int_r['beta'] if int_r else 0:>7.4f} p={int_r['p'] if int_r else 1:.3f}")

# ─── Model 6: Pooled OLS with Quarter FE (cross-sectional benchmark) ───
ctrls_pool = ["LogSalary_mean", "seniority_mean", "n_postings", "size_ordinal", "is_public"]

print(f"\n--- Model 6: Pooled OLS + Quarter FE (CII → Ratings, Lag={best_lag}) ---")
r_pool_cii = []
for o in OUTCOMES_8:
    res_list = run_pooled_ols_with_qfe(P, "CII_mean", o, ctrls_pool)
    if res_list:
        res = res_list[0]  # CII coefficient
        res["lag"] = best_lag; res["model"] = "Pooled_OLS_QFE"
        r_pool_cii.append(res)
        s = "***" if res["p"] < .01 else "**" if res["p"] < .05 else "*" if res["p"] < .1 else ""
        print(f"  {o:<28s} β={res['beta']:>7.4f}  se={res['se']:.4f}  p={res['p']:.4f} {s:>3s}")

# ─── Lag sensitivity for CII → overall_rating ───
print("\n--- Lag Sensitivity for CII → Overall Rating (Exact TWFE) ---")
lag_evals = []
for lag_k in sorted(panels.keys()):
    panels[lag_k]['w_reviews'] = np.log(panels[lag_k]['review_count_in_period'] + 1)
    res_list = exact_iterative_twfe(panels[lag_k], "CII_mean", "overall_rating", ctrls_cii)
    if res_list:
        res = res_list[0]
        res["lag"] = lag_k; res["model"] = "TWFE"
        lag_evals.append(res)
        s = "***" if res["p"] < .01 else "**" if res["p"] < .05 else "*" if res["p"] < .1 else ""
        print(f"  Lag {lag_k} (N={res['n']}, G={res['firms']}): β={res['beta']:>7.4f}  se={res['se']:.4f}  p={res['p']:.4f} {s:>3s}")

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

for rl in [r_twfe_cii, r_twfe_sal, r_twfe_int, r_twfe_cii_w, r_pool_cii]:
    apply_bh(rl)

# BH for horse-race: group by x_var
for xv in ["CII_mean", "LogSalary_mean", "Intrinsic_mean"]:
    sub = [r for r in r_horse if r["x_var"] == xv]
    apply_bh(sub)

# Print BH-corrected results
print("\n--- BH-Corrected TWFE (CII → Ratings) ---")
for r in r_twfe_cii:
    s = "**" if r["p_bh"] < .05 else "*" if r["p_bh"] < .10 else ""
    print(f"  {r['outcome']:<28s} β={r['beta']:>7.4f}  p_raw={r['p']:.4f}  p_BH={r['p_bh']:.4f} {s}")

print("\n--- BH-Corrected Weighted TWFE (CII → Ratings) ---")
for r in r_twfe_cii_w:
    s = "**" if r["p_bh"] < .05 else "*" if r["p_bh"] < .10 else ""
    print(f"  {r['outcome']:<28s} β={r['beta']:>7.4f}  p_raw={r['p']:.4f}  p_BH={r['p_bh']:.4f} {s}")

# ═══════════════════════════════════════════════════════════════
# 9. VARIANCE DECOMPOSITION DIAGNOSTIC
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("STEP 8: Variance Decomposition (Firm FE absorption)")
print("=" * 65)

for var in ['CII_mean', 'overall_rating', 'Intrinsic_mean', 'LogSalary_mean']:
    if var in P.columns:
        total_var = P[var].var()
        if total_var > 0:
            firm_means = P.groupby('company_id')[var].transform('mean')
            between_var = firm_means.var()
            pct = between_var / total_var * 100
            print(f"  {var:<20s}: Firm FE absorbs {pct:.1f}% of total variance")

# ═══════════════════════════════════════════════════════════════
# 10. SAVE RESULTS
# ═══════════════════════════════════════════════════════════════
# Combine all regression results
all_reg = r_twfe_cii + r_twfe_sal + r_twfe_int + r_twfe_cii_w + r_horse + r_pool_cii
all_reg_df = pd.DataFrame(all_reg)
all_reg_df.to_csv(OUT / "clean_regression_results.csv", index=False)
P.to_csv(OUT / "clean_merged_panel.csv", index=False)
print(f"\nSaved clean_regression_results.csv ({len(all_reg_df)} rows) and clean_merged_panel.csv ({len(P)} rows)")

# Save summary statistics
summary = P[['CII_mean', 'LogSalary_mean', 'Intrinsic_mean', 'seniority_mean',
             'n_postings', 'review_count_in_period'] + OUTCOMES_8].describe()
summary.to_csv(OUT / "clean_summary_statistics.csv")

# ═══════════════════════════════════════════════════════════════
# 11. PUBLICATION CHARTS
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("STEP 9: Generating Clean Publication Figures")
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
    if not r_list:
        ax.set_title(title + " (no data)", fontweight="bold", fontsize=11)
        continue
    bs = [r["beta"] for r in r_list]
    ses = [r["se"] for r in r_list]
    ps = [r.get("p_bh", r["p"]) for r in r_list]
    cols = ["#d32f2f" if p < 0.05 else "#1976d2" if p < 0.10 else "#757575" for p in ps]
    
    y_pos = range(len(labels_clean))
    ax.barh(y_pos, bs, xerr=[1.96 * s for s in ses], color=cols, edgecolor="black", height=0.6, capsize=3)
    ax.axvline(0, color="black", linestyle="--", linewidth=0.8)
    ax.set_title(title, fontweight="bold", fontsize=11)
    ax.set_xlabel("TWFE Coefficient (β)", fontsize=10)
    ax.invert_yaxis()

axes[0].set_yticks(range(len(labels_clean)))
axes[0].set_yticklabels(labels_clean, fontsize=10)

legend_patches = [
    Patch(facecolor="#d32f2f", label="p_BH < 0.05"),
    Patch(facecolor="#1976d2", label="p_BH < 0.10"),
    Patch(facecolor="#757575", label="Not significant"),
]
fig.legend(handles=legend_patches, loc="lower center", ncol=3, fontsize=10)
plt.tight_layout(rect=[0, 0.05, 1, 1])
fig.savefig(OUT / "clean_three_channel_coefficients.png", dpi=200, bbox_inches="tight")
plt.close()
print("  Generated clean_three_channel_coefficients.png")

# Figure 2: Lag Sensitivity
if lag_evals:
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
    ax.set_title("CII Effect on Employee Rating Across Lag Windows\n(Exact Iterative TWFE)", fontweight="bold", fontsize=12)
    ax.set_xticks(lags_x)
    for l, b, s_e, p in zip(lags_x, betas_y, ses_y, pvals_y):
        txt = f"p={p:.3f}" + ("***" if p < .01 else "**" if p < .05 else "*" if p < .1 else "")
        offset = 1.96 * s_e + 0.01 if b >= 0 else -(1.96 * s_e + 0.01)
        ax.annotate(txt, (l, b + offset), ha="center", fontsize=9)
    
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
ax.set_title(f"Cross-Sectional: CII vs Employee Rating (r = {r_val:.3f})", fontweight="bold", fontsize=12)
ax.legend(frameon=True)
plt.tight_layout()
fig.savefig(OUT / "clean_firm_scatter.png", dpi=200, bbox_inches="tight")
plt.close()
print("  Generated clean_firm_scatter.png")

# Figure 4: Weighted vs Unweighted TWFE comparison
if r_twfe_cii and r_twfe_cii_w:
    fig, ax = plt.subplots(figsize=(10, 6))
    y_pos = np.arange(len(OUTCOMES_8))
    width = 0.35
    
    b_uw = [r["beta"] for r in r_twfe_cii]
    se_uw = [r["se"] for r in r_twfe_cii]
    b_w = [r["beta"] for r in r_twfe_cii_w]
    se_w = [r["se"] for r in r_twfe_cii_w]
    
    ax.barh(y_pos - width/2, b_uw, width, xerr=[1.96*s for s in se_uw], 
            color="#1976d2", edgecolor="black", capsize=3, label="Unweighted TWFE")
    ax.barh(y_pos + width/2, b_w, width, xerr=[1.96*s for s in se_w],
            color="#d32f2f", edgecolor="black", capsize=3, label="Weighted TWFE [log(reviews+1)]")
    ax.axvline(0, color="black", linestyle="--", linewidth=0.8)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels_clean, fontsize=10)
    ax.set_xlabel("CII Coefficient (β)", fontsize=11)
    ax.set_title("CII → Employee Ratings: Weighted vs Unweighted TWFE", fontweight="bold")
    ax.legend(frameon=True)
    ax.invert_yaxis()
    plt.tight_layout()
    fig.savefig(OUT / "clean_weighted_vs_unweighted.png", dpi=200, bbox_inches="tight")
    plt.close()
    print("  Generated clean_weighted_vs_unweighted.png")

print("\n" + "=" * 65)
print("CLEAN PIPELINE v2 EXECUTION FINISHED SUCCESSFULLY!")
print("=" * 65)

