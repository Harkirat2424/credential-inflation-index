"""
Complete CII Regression Pipeline
=================================
1. Firm matching  (job-ads rc_id  ↔  review company_id)
2. Quarter alignment  (calendar → Indian FY quarters)
3. Panel merge with lags
4. Two-way FE regressions  (Channel 1: CII, Channel 2: LogSalary)
5. Benjamini-Hochberg correction
6. Export tables & charts
"""

import pandas as pd
import numpy as np
from pathlib import Path
from rapidfuzz import fuzz, process
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import warnings, re, json
warnings.filterwarnings("ignore")

# ── paths ──
BASE     = Path("/Users/harkiratsingh/Downloads/personal_econ")
REV_DIR  = BASE / "Dataset for PE - Employee Reviews"
CII_DIR  = BASE / "cii_output"
OUT      = BASE / "regression_output"
OUT.mkdir(exist_ok=True)

OUTCOMES = [
    "overall_rating",
    "rating_skill_development",
    "rating_work_satisfaction",
    "rating_career_growth",
    "rating_promotions",
    "rating_management",
    "rating_salary",
    "rating_company_culture",
    "rating_work_life_balance",
    "rating_job_security",
]

# ═══════════════════════════════════════════════════════════════
# PART 1 — LOAD DATA
# ═══════════════════════════════════════════════════════════════
print("=" * 65)
print("PART 1: Loading data")
print("=" * 65)

cii_fq   = pd.read_csv(CII_DIR / "cii_firm_quarter.csv")
rev_qtr  = pd.read_csv(REV_DIR / "balanced_panel_quarterly.csv")
comp_bse = pd.read_csv(REV_DIR / "Company_List_with_BSE_Code.csv")
comp_ref = pd.read_csv(BASE / "financial_company_reference.csv", low_memory=False)

print(f"  CII firm-quarter   : {len(cii_fq):>8,} rows  |  {cii_fq['rc_id'].nunique():,} firms")
print(f"  Reviews quarterly  : {len(rev_qtr):>8,} rows  |  {rev_qtr['company_id'].nunique():,} firms")
print(f"  Company BSE list   : {len(comp_bse):>8,} rows")
print(f"  Company reference  : {len(comp_ref):>8,} rows")

# ═══════════════════════════════════════════════════════════════
# PART 2 — QUARTER ALIGNMENT
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PART 2: Quarter alignment (calendar → Indian FY)")
print("=" * 65)

def cal_quarter_to_fy(cal_q: str) -> str:
    """Convert '2020Q1' → 'FY2019-20 Q4' etc.
    Calendar Q1=Jan-Mar → FY Q4;  Q2=Apr-Jun → FY Q1; etc."""
    year = int(cal_q[:4])
    q    = int(cal_q[-1])
    mapping = {1: (year - 1, 4),   # Jan-Mar  → previous FY, Q4
               2: (year,     1),   # Apr-Jun  → current  FY, Q1
               3: (year,     2),   # Jul-Sep  → current  FY, Q2
               4: (year,     3)}   # Oct-Dec  → current  FY, Q3
    fy_start, fy_q = mapping[q]
    fy_end = fy_start + 1
    return f"FY{fy_start}-{str(fy_end)[-2:]} Q{fy_q}"

cii_fq["fy_quarter"] = cii_fq["quarter"].apply(cal_quarter_to_fy)
print("  Sample mapping:")
for cq in sorted(cii_fq["quarter"].unique())[:6]:
    print(f"    {cq}  →  {cal_quarter_to_fy(cq)}")

# ═══════════════════════════════════════════════════════════════
# PART 3 — FIRM MATCHING
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PART 3: Firm matching (job-ads ↔ reviews)")
print("=" * 65)

def normalize(name: str) -> str:
    """Lowercase, strip suffixes, collapse whitespace."""
    if pd.isna(name):
        return ""
    s = str(name).lower().strip()
    for tok in ["private limited", "pvt. ltd.", "pvt ltd.", "pvt ltd",
                "pvt. ltd", "limited", "ltd.", "ltd", "inc.", "inc",
                "corporation", "corp.", "corp", "co.", "llc", "llp",
                "(india)", "india"]:
        s = s.replace(tok, "")
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

# Build lookup tables
cii_firms = cii_fq[["rc_id", "company"]].drop_duplicates()
cii_firms["norm"] = cii_firms["company"].apply(normalize)

rev_firms = rev_qtr[["company_id", "company_name"]].drop_duplicates()
rev_firms["norm"] = rev_firms["company_name"].apply(normalize)

# Also use company_ref for additional name variants
ref_names = comp_ref[["rcid", "company", "primary_name"]].drop_duplicates()
ref_names["norm_company"] = ref_names["company"].apply(normalize)
ref_names["norm_primary"] = ref_names["primary_name"].apply(normalize)

# Strategy 1: Exact normalized-name match
rev_norm_dict = dict(zip(rev_firms["norm"], rev_firms["company_id"]))
matches = []
matched_rc_ids = set()

for _, row in cii_firms.iterrows():
    if row["norm"] in rev_norm_dict:
        matches.append({
            "rc_id": row["rc_id"],
            "company_job": row["company"],
            "company_id": rev_norm_dict[row["norm"]],
            "method": "exact_norm",
            "score": 100,
        })
        matched_rc_ids.add(row["rc_id"])

    # Also try primary_name from reference
    ref_row = ref_names[ref_names["rcid"] == row["rc_id"]]
    if len(ref_row) > 0 and row["rc_id"] not in matched_rc_ids:
        for _, rr in ref_row.iterrows():
            for col in ["norm_company", "norm_primary"]:
                if rr[col] in rev_norm_dict:
                    matches.append({
                        "rc_id": row["rc_id"],
                        "company_job": row["company"],
                        "company_id": rev_norm_dict[rr[col]],
                        "method": "exact_ref",
                        "score": 100,
                    })
                    matched_rc_ids.add(row["rc_id"])
                    break
            if row["rc_id"] in matched_rc_ids:
                break

print(f"  Exact matches: {len(matched_rc_ids)}")

# Strategy 2: Fuzzy match remaining
unmatched = cii_firms[~cii_firms["rc_id"].isin(matched_rc_ids)]
rev_choices = list(rev_firms["norm"].unique())

fuzzy_count = 0
for _, row in unmatched.iterrows():
    if not row["norm"]:
        continue
    result = process.extractOne(row["norm"], rev_choices,
                                scorer=fuzz.token_sort_ratio,
                                score_cutoff=88)
    if result:
        best_name, score, _ = result
        cid = rev_norm_dict[best_name]
        matches.append({
            "rc_id": row["rc_id"],
            "company_job": row["company"],
            "company_id": cid,
            "method": "fuzzy",
            "score": score,
        })
        matched_rc_ids.add(row["rc_id"])
        fuzzy_count += 1

print(f"  Fuzzy matches (>=88): {fuzzy_count}")
print(f"  Total matched firms: {len(matched_rc_ids)} / {len(cii_firms)}")

match_df = pd.DataFrame(matches).drop_duplicates(subset=["rc_id"], keep="first")
# Add review company_name
match_df = match_df.merge(
    rev_firms[["company_id", "company_name"]].drop_duplicates(),
    on="company_id", how="left"
)
match_df.to_csv(OUT / "firm_matching.csv", index=False)
print(f"  Saved firm_matching.csv ({len(match_df)} rows)")

# ═══════════════════════════════════════════════════════════════
# PART 4 — BUILD CONTROLS ON JOB-ADS SIDE
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PART 4: Building control variables at firm-quarter")
print("=" * 65)

# cii_fq already has: CII_mean, LogSalary_mean, seniority_mean, n_postings
# We need additional controls from the raw job ads for matched firms only

# Only load matched rc_ids to avoid groupby on 3M+ rows
matched_rc_ids_set = set(match_df["rc_id"].unique())
print(f"  Loading job ads for {len(matched_rc_ids_set)} matched firms only...")

jobs = pd.read_csv(BASE / "india_financial_services.csv",
                   usecols=["post_date", "remote_type", "seniority", "role_k50",
                            "mapped_role", "salary", "company", "state", "rc_id"],
                   low_memory=False)

# Filter to matched firms FIRST (huge speedup)
jobs = jobs[jobs["rc_id"].isin(matched_rc_ids_set)].copy()
print(f"  Filtered job ads: {len(jobs):,} rows for matched firms")

# Build calendar quarter
jobs["post_date"] = pd.to_datetime(jobs["post_date"], errors="coerce")
jobs = jobs.dropna(subset=["post_date"])
jobs["cal_quarter"] = jobs["post_date"].dt.to_period("Q").astype(str)
jobs["fy_quarter"]  = jobs["cal_quarter"].apply(cal_quarter_to_fy)

# Vectorized control computation (much faster than apply)
jobs["is_remote"] = jobs["remote_type"].isin(["Remote", "Hybrid"]).astype(int)

controls = jobs.groupby(["rc_id", "fy_quarter"]).agg(
    remote_share=("is_remote", "mean"),
    n_roles=("mapped_role", "nunique"),
    n_states=("state", "nunique"),
    avg_seniority_ctrl=("seniority", "mean"),
    posting_count=("rc_id", "count"),
).reset_index()
print(f"  Controls computed: {len(controls):,} firm-quarter obs")

# Merge controls into cii_fq
cii_panel = cii_fq.merge(controls, left_on=["rc_id", "fy_quarter"],
                          right_on=["rc_id", "fy_quarter"], how="left")

# Fill missing controls with 0 / medians
for c in ["remote_share", "n_roles", "n_states", "avg_seniority_ctrl", "posting_count"]:
    if c in cii_panel.columns:
        cii_panel[c] = cii_panel[c].fillna(0)

# Add firm age from company reference
ref_age = comp_ref[["rcid", "year_founded"]].drop_duplicates()
ref_age = ref_age.rename(columns={"rcid": "rc_id"})
ref_age = ref_age.dropna(subset=["year_founded"])
ref_age["year_founded"] = pd.to_numeric(ref_age["year_founded"], errors="coerce")
# Keep first if duplicate
ref_age = ref_age.groupby("rc_id")["year_founded"].first().reset_index()

cii_panel = cii_panel.merge(ref_age, on="rc_id", how="left")

# Extract year from fy_quarter for firm_age calc
def fy_quarter_to_year(fq):
    """'FY2020-21 Q1' -> 2020"""
    try:
        return int(fq[2:6])
    except:
        return np.nan

cii_panel["_fy_year"] = cii_panel["fy_quarter"].apply(fy_quarter_to_year)
cii_panel["firm_age"] = cii_panel["_fy_year"] - cii_panel["year_founded"]
cii_panel["firm_age"] = cii_panel["firm_age"].clip(lower=0)
cii_panel.drop(columns=["_fy_year"], inplace=True)

print(f"  CII panel with controls: {len(cii_panel):,} rows, {cii_panel['rc_id'].nunique()} firms")

# ═══════════════════════════════════════════════════════════════
# PART 5 — MERGE JOB-ADS PANEL WITH REVIEW PANEL (LAGGED)
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PART 5: Merging panels with lags")
print("=" * 65)

# Keep only matched firms
cii_matched = cii_panel[cii_panel["rc_id"].isin(match_df["rc_id"])].copy()
cii_matched = cii_matched.merge(match_df[["rc_id", "company_id"]], on="rc_id", how="left")

print(f"  CII obs for matched firms: {len(cii_matched):,}")

# Build a quarter ordering for lag computation
all_fy_quarters = sorted(set(
    list(cii_matched["fy_quarter"].unique()) +
    list(rev_qtr["quarter"].unique())
))

# Create a numeric index for each quarter
q_to_idx = {q: i for i, q in enumerate(all_fy_quarters)}
idx_to_q = {i: q for q, i in q_to_idx.items()}

cii_matched["q_idx"] = cii_matched["fy_quarter"].map(q_to_idx)
rev_qtr["q_idx"] = rev_qtr["quarter"].map(q_to_idx)

# For the review side, keep only the 10 outcomes + identifiers
rev_cols = ["company_id", "quarter", "q_idx", "review_count_in_period"] + OUTCOMES
rev_slim = rev_qtr[rev_cols].copy()

# Filter: only quarters with actual reviews
rev_slim = rev_slim[rev_slim["review_count_in_period"] > 0]
print(f"  Review obs with >0 reviews: {len(rev_slim):,}")

# Build merged panels for different lags (L=1,2,3,4 quarters)
panels = {}
for lag in [1, 2, 3, 4]:
    # For each review observation (company_id, quarter t),
    # we want the CII from quarter t-L
    rev_tmp = rev_slim.copy()
    rev_tmp["cii_q_idx"] = rev_tmp["q_idx"] - lag

    merged = rev_tmp.merge(
        cii_matched,
        left_on=["company_id", "cii_q_idx"],
        right_on=["company_id", "q_idx"],
        how="inner",
        suffixes=("_rev", "_cii"),
    )

    panels[lag] = merged
    print(f"  Lag {lag}: {len(merged):>6,} obs  |  {merged['company_id'].nunique():>4} firms")

# ═══════════════════════════════════════════════════════════════
# PART 6 — TWO-WAY FIXED EFFECTS REGRESSIONS
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PART 6: Two-way FE regressions")
print("=" * 65)

from linearmodels.panel import PanelOLS

CONTROLS = ["LogSalary_mean", "seniority_mean", "n_postings",
            "remote_share", "n_roles", "firm_age"]

def run_panel_regression(panel_df, x_var, y_var, controls_list):
    """Run two-way FE panel regression. Returns dict with results."""
    df = panel_df.copy()

    # Prepare
    keep_cols = [y_var, x_var, "company_id", "quarter"] + controls_list
    keep_cols = [c for c in keep_cols if c in df.columns]
    df = df[keep_cols].dropna()

    if len(df) < 20 or df["company_id"].nunique() < 5:
        return None

    # Set panel index
    df = df.set_index(["company_id", "quarter"])

    y = df[y_var]
    exog_cols = [x_var] + [c for c in controls_list if c in df.columns and c != x_var]
    X = df[exog_cols]

    try:
        mod = PanelOLS(y, X, entity_effects=True, time_effects=True,
                       check_rank=False)
        res = mod.fit(cov_type="clustered", cluster_entity=True)

        return {
            "outcome": y_var,
            "x_var": x_var,
            "beta": res.params[x_var],
            "se": res.std_errors[x_var],
            "t_stat": res.tstats[x_var],
            "p_value": res.pvalues[x_var],
            "n_obs": int(res.nobs),
            "n_firms": df.index.get_level_values(0).nunique(),
            "r2_within": res.rsquared_within,
        }
    except Exception as e:
        print(f"    [WARN] {y_var} / {x_var}: {e}")
        return None


# Determine best lag by maximizing matched obs
best_lag = max(panels, key=lambda L: len(panels[L]))
print(f"  Using lag = {best_lag} quarter(s) ({len(panels[best_lag]):,} obs)")

panel = panels[best_lag]

# Also prepare a control list that excludes LogSalary when LogSalary is the IV
controls_for_cii    = CONTROLS  # includes LogSalary as control
controls_for_salary = [c for c in CONTROLS if c != "LogSalary_mean"]

# ── Channel 1: CII → Ratings ──
print("\n  Channel 1: CII → Employee Ratings")
print("  " + "-" * 45)
results_ch1 = []
for outcome in OUTCOMES:
    r = run_panel_regression(panel, "CII_mean", outcome, controls_for_cii)
    if r:
        r["lag"] = best_lag
        r["channel"] = 1
        results_ch1.append(r)
        sig = "***" if r["p_value"] < 0.01 else ("**" if r["p_value"] < 0.05 else ("*" if r["p_value"] < 0.10 else ""))
        print(f"    {outcome:<35s}  β={r['beta']:>8.4f}  se={r['se']:.4f}  p={r['p_value']:.4f} {sig}  N={r['n_obs']}")

# ── Channel 2: LogSalary → Ratings ──
print("\n  Channel 2: LogSalary → Employee Ratings")
print("  " + "-" * 45)
results_ch2 = []
for outcome in OUTCOMES:
    r = run_panel_regression(panel, "LogSalary_mean", outcome, controls_for_salary)
    if r:
        r["lag"] = best_lag
        r["channel"] = 2
        results_ch2.append(r)
        sig = "***" if r["p_value"] < 0.01 else ("**" if r["p_value"] < 0.05 else ("*" if r["p_value"] < 0.10 else ""))
        print(f"    {outcome:<35s}  β={r['beta']:>8.4f}  se={r['se']:.4f}  p={r['p_value']:.4f} {sig}  N={r['n_obs']}")

all_results = results_ch1 + results_ch2

# ── Also run regressions for all lags to find optimal ──
print("\n  Lag sensitivity analysis (overall_rating only):")
print("  " + "-" * 45)
for lag_l in sorted(panels.keys()):
    p = panels[lag_l]
    r = run_panel_regression(p, "CII_mean", "overall_rating", controls_for_cii)
    if r:
        sig = "***" if r["p_value"] < 0.01 else ("**" if r["p_value"] < 0.05 else ("*" if r["p_value"] < 0.10 else ""))
        print(f"    Lag {lag_l}:  β={r['beta']:>8.4f}  p={r['p_value']:.4f} {sig}  N={r['n_obs']}")

# ═══════════════════════════════════════════════════════════════
# PART 7 — BENJAMINI-HOCHBERG CORRECTION
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PART 7: Benjamini-Hochberg correction")
print("=" * 65)

from scipy.stats import false_discovery_control

for ch, res_list in [(1, results_ch1), (2, results_ch2)]:
    if not res_list:
        continue
    pvals = [r["p_value"] for r in res_list]
    # scipy's false_discovery_control returns adjusted p-values (Benjamini/Yekutieli by default)
    # Use BH method
    n = len(pvals)
    sorted_indices = np.argsort(pvals)
    sorted_pvals = np.array(pvals)[sorted_indices]
    bh_adjusted = np.zeros(n)
    for i, idx in enumerate(sorted_indices):
        bh_adjusted[idx] = min(sorted_pvals[i] * n / (i + 1), 1.0)
    # Enforce monotonicity (from largest rank down)
    for i in range(n - 2, -1, -1):
        idx = np.argsort(pvals)[i]
        next_idx = np.argsort(pvals)[i + 1]
        bh_adjusted[idx] = min(bh_adjusted[idx], bh_adjusted[next_idx])

    for i, r in enumerate(res_list):
        r["p_bh"] = bh_adjusted[i]

    ch_name = "CII" if ch == 1 else "LogSalary"
    print(f"\n  Channel {ch} ({ch_name}):")
    for r in res_list:
        sig_raw = "***" if r["p_value"] < 0.01 else ("**" if r["p_value"] < 0.05 else ("*" if r["p_value"] < 0.10 else ""))
        sig_bh  = "***" if r["p_bh"] < 0.01 else ("**" if r["p_bh"] < 0.05 else ("*" if r["p_bh"] < 0.10 else ""))
        print(f"    {r['outcome']:<35s}  p_raw={r['p_value']:.4f}{sig_raw:>4s}  p_BH={r['p_bh']:.4f}{sig_bh:>4s}")

# ═══════════════════════════════════════════════════════════════
# PART 8 — EXPORT RESULTS
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PART 8: Exporting results")
print("=" * 65)

results_df = pd.DataFrame(all_results)
results_df.to_csv(OUT / "regression_results.csv", index=False)
print(f"  Saved regression_results.csv")

# Save the merged panel
panel.to_csv(OUT / "merged_panel.csv", index=False)
print(f"  Saved merged_panel.csv ({len(panel):,} rows)")

# ═══════════════════════════════════════════════════════════════
# PART 9 — VISUALIZATIONS
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PART 9: Generating charts")
print("=" * 65)

# ── Chart A: Coefficient Plot (both channels) ──
fig, axes = plt.subplots(1, 2, figsize=(16, 8))

for ax, (ch, res_list, title) in zip(
    axes,
    [(1, results_ch1, "Channel 1: CII → Employee Ratings"),
     (2, results_ch2, "Channel 2: LogSalary → Employee Ratings")]
):
    if not res_list:
        ax.set_title(title + "\n(no results)")
        continue
    outcomes_short = [r["outcome"].replace("rating_", "").replace("_", " ").title()
                      for r in res_list]
    betas = [r["beta"] for r in res_list]
    ses   = [r["se"] for r in res_list]
    pvals = [r.get("p_bh", r["p_value"]) for r in res_list]

    colors = ["#d32f2f" if p < 0.05 else "#1976d2" if p < 0.10 else "#9e9e9e"
              for p in pvals]

    y_pos = range(len(outcomes_short))
    ax.barh(y_pos, betas, xerr=[1.96 * s for s in ses],
            color=colors, edgecolor="black", linewidth=0.5, height=0.6,
            capsize=3)
    ax.axvline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(outcomes_short, fontsize=10)
    ax.set_xlabel("Coefficient (β)", fontsize=11)
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.invert_yaxis()

    # Legend
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor="#d32f2f", label="p < 0.05 (BH)"),
                       Patch(facecolor="#1976d2", label="p < 0.10 (BH)"),
                       Patch(facecolor="#9e9e9e", label="Not significant")]
    ax.legend(handles=legend_elements, loc="lower right", fontsize=9)

plt.tight_layout()
fig.savefig(OUT / "coefficient_plot.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Saved coefficient_plot.png")

# ── Chart B: Lag Sensitivity ──
fig, ax = plt.subplots(figsize=(8, 5))
lag_betas = []
lag_cis = []
for lag_l in sorted(panels.keys()):
    r = run_panel_regression(panels[lag_l], "CII_mean", "overall_rating", controls_for_cii)
    if r:
        lag_betas.append((lag_l, r["beta"], r["se"], r["p_value"], r["n_obs"]))

if lag_betas:
    lags_x  = [x[0] for x in lag_betas]
    betas_y = [x[1] for x in lag_betas]
    ses_y   = [x[2] for x in lag_betas]
    pvals_y = [x[3] for x in lag_betas]

    colors = ["#d32f2f" if p < 0.05 else "#1976d2" if p < 0.10 else "#9e9e9e" for p in pvals_y]
    ax.bar(lags_x, betas_y, yerr=[1.96*s for s in ses_y], color=colors,
           edgecolor="black", linewidth=0.5, capsize=5, width=0.5)
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_xlabel("Lag (quarters)", fontsize=12)
    ax.set_ylabel("β (CII → Overall Rating)", fontsize=12)
    ax.set_title("Lag Sensitivity: CII Effect on Overall Rating", fontsize=13, fontweight="bold")
    ax.set_xticks(lags_x)
    for i, (l, b, s, p, n) in enumerate(lag_betas):
        sig = "***" if p < 0.01 else ("**" if p < 0.05 else ("*" if p < 0.10 else ""))
        ax.annotate(f"N={n}\n{sig}", (l, b + 1.96*s + 0.005),
                    ha="center", fontsize=9)

fig.savefig(OUT / "lag_sensitivity.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Saved lag_sensitivity.png")

# ── Chart C: Scatter of CII vs Overall Rating (firm means) ──
firm_means = panel.groupby("company_id").agg(
    cii=("CII_mean", "mean"),
    rating=("overall_rating", "mean"),
    n=("overall_rating", "count"),
).reset_index()

fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(firm_means["cii"], firm_means["rating"],
           s=firm_means["n"] * 5, alpha=0.5, edgecolors="black", linewidth=0.3)
# Fit line
z = np.polyfit(firm_means["cii"], firm_means["rating"], 1)
x_line = np.linspace(firm_means["cii"].min(), firm_means["cii"].max(), 100)
ax.plot(x_line, np.polyval(z, x_line), "r--", linewidth=2,
        label=f"slope={z[0]:.3f}")
corr = firm_means["cii"].corr(firm_means["rating"])
ax.set_xlabel("Mean CII (firm)", fontsize=12)
ax.set_ylabel("Mean Overall Rating (firm)", fontsize=12)
ax.set_title(f"CII vs Overall Rating (r = {corr:.3f})", fontsize=13, fontweight="bold")
ax.legend()
fig.savefig(OUT / "cii_vs_rating_scatter.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Saved cii_vs_rating_scatter.png")

# ── Chart D: Distribution of matched panel ──
fig, axes = plt.subplots(1, 3, figsize=(15, 5))
axes[0].hist(panel["CII_mean"].dropna(), bins=50, color="#1976d2", edgecolor="black", linewidth=0.3)
axes[0].set_title("CII Distribution (matched panel)", fontweight="bold")
axes[0].set_xlabel("CII")

axes[1].hist(panel["LogSalary_mean"].dropna(), bins=50, color="#388e3c", edgecolor="black", linewidth=0.3)
axes[1].set_title("LogSalary Distribution", fontweight="bold")
axes[1].set_xlabel("LogSalary")

axes[2].hist(panel["overall_rating"].dropna(), bins=30, color="#f57c00", edgecolor="black", linewidth=0.3)
axes[2].set_title("Overall Rating Distribution", fontweight="bold")
axes[2].set_xlabel("Rating (1-5)")

plt.tight_layout()
fig.savefig(OUT / "panel_distributions.png", dpi=150, bbox_inches="tight")
plt.close()
print("  Saved panel_distributions.png")

# ═══════════════════════════════════════════════════════════════
# PART 10 — SUMMARY STATISTICS
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PART 10: Summary statistics")
print("=" * 65)

summary_cols = ["CII_mean", "LogSalary_mean", "seniority_mean", "n_postings",
                "remote_share", "firm_age"] + OUTCOMES
summary = panel[[c for c in summary_cols if c in panel.columns]].describe().T
summary = summary[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]]
summary.to_csv(OUT / "summary_statistics.csv")
print(summary.round(3).to_string())
print(f"\n  Saved summary_statistics.csv")

# ═══════════════════════════════════════════════════════════════
# DONE
# ═══════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PIPELINE COMPLETE")
print("=" * 65)
print(f"\n  All outputs saved to: {OUT}")
print(f"  Files:")
for f in sorted(OUT.iterdir()):
    print(f"    {f.name:40s}  {f.stat().st_size/1024:.0f} KB")

