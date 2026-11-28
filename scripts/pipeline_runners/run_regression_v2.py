"""
CII Regression Pipeline v2 (lean)
===================================
Uses pre-aggregated cii_firm_quarter.csv (already has LogSalary, seniority,
n_postings) so we skip re-reading the 3M-row raw file.
"""

import pandas as pd, numpy as np, re, json
from pathlib import Path
from rapidfuzz import fuzz, process
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import warnings
warnings.filterwarnings("ignore")

BASE    = Path("/Users/harkiratsingh/Downloads/personal_econ")
REV_DIR = BASE / "Dataset for PE - Employee Reviews"
CII_DIR = BASE / "cii_output"
OUT     = BASE / "regression_output"
OUT.mkdir(exist_ok=True)

OUTCOMES = [
    "overall_rating", "rating_skill_development", "rating_work_satisfaction",
    "rating_career_growth", "rating_promotions", "rating_management",
    "rating_salary", "rating_company_culture", "rating_work_life_balance",
    "rating_job_security",
]

# ═══════════════════════════════════════════════
# 1. LOAD
# ═══════════════════════════════════════════════
print("=" * 60)
print("1. Loading data")
print("=" * 60)

cii_fq   = pd.read_csv(CII_DIR / "cii_firm_quarter.csv")
rev_qtr  = pd.read_csv(REV_DIR / "balanced_panel_quarterly.csv")
comp_ref = pd.read_csv(BASE / "financial_company_reference.csv", low_memory=False)

print(f"   CII firm-qtr : {len(cii_fq):>7,} rows | {cii_fq['rc_id'].nunique():,} firms")
print(f"   Reviews qtr  : {len(rev_qtr):>7,} rows | {rev_qtr['company_id'].nunique():,} firms")

# ═══════════════════════════════════════════════
# 2. QUARTER ALIGNMENT
# ═══════════════════════════════════════════════
print("\n" + "=" * 60)
print("2. Quarter alignment  (calendar → Indian FY)")
print("=" * 60)

def cal_to_fy(cq):
    y, q = int(cq[:4]), int(cq[-1])
    m = {1:(y-1,4), 2:(y,1), 3:(y,2), 4:(y,3)}
    s,fq = m[q]
    return f"FY{s}-{str(s+1)[-2:]} Q{fq}"

cii_fq["fy_quarter"] = cii_fq["quarter"].apply(cal_to_fy)
sample = {cq: cal_to_fy(cq) for cq in sorted(cii_fq["quarter"].unique())[:4]}
for k,v in sample.items():
    print(f"   {k} → {v}")

# ═══════════════════════════════════════════════
# 3. FIRM MATCHING
# ═══════════════════════════════════════════════
print("\n" + "=" * 60)
print("3. Firm matching  (job-ads ↔ reviews)")
print("=" * 60)

def norm(name):
    if pd.isna(name): return ""
    s = str(name).lower().strip()
    for t in ["private limited","pvt. ltd.","pvt ltd.","pvt ltd","pvt. ltd",
              "limited","ltd.","ltd","inc.","inc","corporation","corp.","corp",
              "co.","llc","llp","(india)","india"]:
        s = s.replace(t, "")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()

cii_firms = cii_fq[["rc_id","company"]].drop_duplicates()
cii_firms["n"] = cii_firms["company"].apply(norm)

rev_firms = rev_qtr[["company_id","company_name"]].drop_duplicates()
rev_firms["n"] = rev_firms["company_name"].apply(norm)

# Also use reference names
ref = comp_ref[["rcid","company","primary_name"]].drop_duplicates()
ref["n1"] = ref["company"].apply(norm)
ref["n2"] = ref["primary_name"].apply(norm)

rev_dict = dict(zip(rev_firms["n"], rev_firms["company_id"]))
matches, done = [], set()

# Exact
for _, r in cii_firms.iterrows():
    for candidate in [r["n"]]:
        if candidate in rev_dict:
            matches.append({"rc_id":r["rc_id"],"company_id":rev_dict[candidate],
                           "method":"exact","score":100})
            done.add(r["rc_id"]); break
    if r["rc_id"] not in done:
        rr = ref[ref["rcid"]==r["rc_id"]]
        for _,row in rr.iterrows():
            for c in [row["n1"],row["n2"]]:
                if c in rev_dict:
                    matches.append({"rc_id":r["rc_id"],"company_id":rev_dict[c],
                                   "method":"exact_ref","score":100})
                    done.add(r["rc_id"]); break
            if r["rc_id"] in done: break

print(f"   Exact: {len(done)}")

# Fuzzy
choices = list(rev_firms["n"].unique())
for _, r in cii_firms[~cii_firms["rc_id"].isin(done)].iterrows():
    if not r["n"]: continue
    res = process.extractOne(r["n"], choices, scorer=fuzz.token_sort_ratio,
                             score_cutoff=85)
    if res:
        matches.append({"rc_id":r["rc_id"],"company_id":rev_dict[res[0]],
                       "method":"fuzzy","score":res[1]})
        done.add(r["rc_id"])

print(f"   Fuzzy (>=85): {len(done) - sum(1 for m in matches if m['method'].startswith('exact'))}")
print(f"   Total matched: {len(done)} / {len(cii_firms)}")

mdf = pd.DataFrame(matches).drop_duplicates("rc_id", keep="first")
mdf = mdf.merge(rev_firms[["company_id","company_name"]].drop_duplicates(), on="company_id", how="left")
mdf = mdf.merge(cii_firms[["rc_id","company"]].drop_duplicates(), on="rc_id", how="left")
mdf.to_csv(OUT / "firm_matching.csv", index=False)

# ═══════════════════════════════════════════════
# 4. BUILD MERGED PANEL WITH LAGS
# ═══════════════════════════════════════════════
print("\n" + "=" * 60)
print("4. Merging panels with lags")
print("=" * 60)

# Attach company_id to CII panel
cii_m = cii_fq[cii_fq["rc_id"].isin(mdf["rc_id"])].copy()
cii_m = cii_m.merge(mdf[["rc_id","company_id"]], on="rc_id", how="left")
print(f"   CII obs (matched): {len(cii_m):,}  |  {cii_m['rc_id'].nunique()} firms")

# Build quarter ordering
all_q = sorted(set(list(cii_m["fy_quarter"].unique()) +
                   list(rev_qtr["quarter"].unique())))
q2i = {q:i for i,q in enumerate(all_q)}

cii_m["qi"]   = cii_m["fy_quarter"].map(q2i)
rev_qtr["qi"] = rev_qtr["quarter"].map(q2i)

# Slim reviews
rev_slim = rev_qtr[["company_id","quarter","qi","review_count_in_period"]+OUTCOMES].copy()
rev_slim = rev_slim[rev_slim["review_count_in_period"] > 0]
print(f"   Review obs (>0 reviews): {len(rev_slim):,}")

panels = {}
for lag in [1,2,3,4]:
    tmp = rev_slim.copy()
    tmp["cii_qi"] = tmp["qi"] - lag
    mg = tmp.merge(cii_m, left_on=["company_id","cii_qi"],
                   right_on=["company_id","qi"], how="inner",
                   suffixes=("_rev","_cii"))
    panels[lag] = mg
    print(f"   Lag {lag}: {len(mg):>5,} obs | {mg['company_id'].nunique():>3} firms")

# ═══════════════════════════════════════════════
# 5. TWO-WAY FE REGRESSIONS
# ═══════════════════════════════════════════════
print("\n" + "=" * 60)
print("5. Two-way FE regressions")
print("=" * 60)

# Manual two-way FE via demeaning (pure numpy, no scipy)
import math

CTRLS_CII = ["LogSalary_mean","seniority_mean","n_postings"]
CTRLS_SAL = ["seniority_mean","n_postings"]

def t_cdf_approx(t_val, dof):
    """Approximate two-tailed p-value from t-distribution using normal for large dof."""
    # For dof > 30, t ~ N(0,1) is a good approximation
    # Use the complementary error function
    from math import erfc, sqrt
    z = abs(t_val)
    p = erfc(z / sqrt(2))  # two-tailed p from normal approx
    return p

def run_fe(pdf, xvar, yvar, ctrls):
    """Two-way FE via within-estimator (double demean) with clustered SE."""
    # Identify the time column (quarter_rev or quarter)
    time_col = "quarter_rev" if "quarter_rev" in pdf.columns else "quarter"
    cols = [yvar,xvar,"company_id",time_col]+[c for c in ctrls if c in pdf.columns]
    cols = list(dict.fromkeys(cols))  # dedupe
    df = pdf[cols].dropna().copy()
    if len(df) < 30 or df["company_id"].nunique() < 5:
        return None

    xcols = [xvar]+[c for c in ctrls if c in df.columns and c!=xvar]

    # Double demean: subtract firm means, time means, add grand mean
    all_vars = [yvar] + xcols
    gm = {v: df[v].mean() for v in all_vars}
    fm = df.groupby("company_id")[all_vars].transform("mean")
    tm = df.groupby(time_col)[all_vars].transform("mean")
    for v in all_vars:
        df[v+"_dm"] = df[v] - fm[v] - tm[v] + gm[v]

    y = df[yvar+"_dm"].values
    X = df[[c+"_dm" for c in xcols]].values
    n, k = X.shape
    n_firms = df["company_id"].nunique()

    # OLS on demeaned data
    try:
        XtX_inv = np.linalg.inv(X.T @ X)
    except np.linalg.LinAlgError:
        return None
    beta = XtX_inv @ (X.T @ y)
    resid = y - X @ beta

    # Clustered standard errors (by firm)
    firms = df["company_id"].values
    unique_firms = np.unique(firms)
    G = len(unique_firms)
    meat = np.zeros((k, k))
    for f in unique_firms:
        mask = firms == f
        Xg = X[mask]
        eg = resid[mask]
        score = Xg.T @ eg  # k x 1
        meat += np.outer(score, score)
    # finite-sample correction: G/(G-1) * (n-1)/(n-k)
    correction = (G/(G-1)) * ((n-1)/(n-k))
    V = correction * XtX_inv @ meat @ XtX_inv
    se = np.sqrt(np.diag(V))

    # R-squared within
    tss = np.sum((y - y.mean())**2)
    rss = np.sum(resid**2)
    r2w = 1 - rss/tss if tss > 0 else 0

    idx = 0  # xvar is first in xcols
    t_stat = beta[idx] / se[idx] if se[idx] > 0 else 0
    dof = G - 1  # cluster-robust dof
    p_val = t_cdf_approx(t_stat, dof)

    return {"outcome":yvar, "x_var":xvar,
            "beta":float(beta[idx]), "se":float(se[idx]),
            "t":float(t_stat), "p":float(p_val),
            "n":int(n), "firms":int(n_firms),
            "r2w":float(r2w)}

# Pick best lag (most obs)
best_lag = max(panels, key=lambda L: len(panels[L]))
P = panels[best_lag]
print(f"   Best lag: {best_lag} ({len(P):,} obs, {P['company_id'].nunique()} firms)\n")

# Channel 1: CII → ratings
print("   Channel 1: CII → Employee Ratings")
print("   " + "-"*50)
r1 = []
for o in OUTCOMES:
    r = run_fe(P, "CII_mean", o, CTRLS_CII)
    if r:
        r["lag"], r["ch"] = best_lag, 1
        r1.append(r)
        s = "***" if r["p"]<.01 else "**" if r["p"]<.05 else "*" if r["p"]<.1 else ""
        print(f"   {o:<35s} β={r['beta']:>8.4f}  se={r['se']:.4f}  p={r['p']:.4f} {s:>3s}  N={r['n']}")

# Channel 2: LogSalary → ratings
print(f"\n   Channel 2: LogSalary → Employee Ratings")
print("   " + "-"*50)
r2 = []
for o in OUTCOMES:
    r = run_fe(P, "LogSalary_mean", o, CTRLS_SAL)
    if r:
        r["lag"], r["ch"] = best_lag, 2
        r2.append(r)
        s = "***" if r["p"]<.01 else "**" if r["p"]<.05 else "*" if r["p"]<.1 else ""
        print(f"   {o:<35s} β={r['beta']:>8.4f}  se={r['se']:.4f}  p={r['p']:.4f} {s:>3s}  N={r['n']}")

# Lag sensitivity
print(f"\n   Lag sensitivity (overall_rating, CII):")
print("   " + "-"*50)
lag_results = []
for L in sorted(panels):
    r = run_fe(panels[L], "CII_mean", "overall_rating", CTRLS_CII)
    if r:
        r["lag"] = L
        lag_results.append(r)
        s = "***" if r["p"]<.01 else "**" if r["p"]<.05 else "*" if r["p"]<.1 else ""
        print(f"   Lag {L}: β={r['beta']:>8.4f}  p={r['p']:.4f} {s:>3s}  N={r['n']}")

# ═══════════════════════════════════════════════
# 6. BENJAMINI-HOCHBERG
# ═══════════════════════════════════════════════
print("\n" + "=" * 60)
print("6. Benjamini-Hochberg correction")
print("=" * 60)

def bh_correct(results):
    if not results: return
    n = len(results)
    pvals = np.array([r["p"] for r in results])
    order = np.argsort(pvals)
    adj = np.ones(n)
    for rank, idx in enumerate(order, 1):
        adj[idx] = pvals[idx] * n / rank
    # enforce monotonicity
    for i in range(n-2, -1, -1):
        adj[order[i]] = min(adj[order[i]], adj[order[i+1]] if i+1 < n else 1.0)
    # Correction: enforce monotonicity using sorted order
    sorted_adj = adj[order]
    for i in range(1, n):
        sorted_adj[i] = min(sorted_adj[i], 1.0)
        if sorted_adj[i] < sorted_adj[i-1]:
            pass  # already smaller, fine
    # actually, proper BH monotonicity: go backwards
    for i in range(n-2, -1, -1):
        sorted_adj[i] = min(sorted_adj[i], sorted_adj[i+1])
    for i, idx in enumerate(order):
        adj[idx] = min(sorted_adj[i], 1.0)
    for i, r in enumerate(results):
        r["p_bh"] = adj[i]

bh_correct(r1)
bh_correct(r2)

for ch, rl, nm in [(1,r1,"CII"),(2,r2,"LogSalary")]:
    if not rl: continue
    print(f"\n   Channel {ch} ({nm}):")
    for r in rl:
        sr = "***" if r["p"]<.01 else "**" if r["p"]<.05 else "*" if r["p"]<.1 else ""
        sb = "***" if r["p_bh"]<.01 else "**" if r["p_bh"]<.05 else "*" if r["p_bh"]<.1 else ""
        print(f"   {r['outcome']:<35s} p_raw={r['p']:.4f}{sr:>4s}  p_BH={r['p_bh']:.4f}{sb:>4s}")

# ═══════════════════════════════════════════════
# 7. SAVE
# ═══════════════════════════════════════════════
print("\n" + "=" * 60)
print("7. Saving outputs")
print("=" * 60)

all_r = pd.DataFrame(r1 + r2)
all_r.to_csv(OUT / "regression_results.csv", index=False)
P.to_csv(OUT / "merged_panel.csv", index=False)
print(f"   regression_results.csv  ({len(all_r)} rows)")
print(f"   merged_panel.csv        ({len(P):,} rows)")

# Summary stats
scols = ["CII_mean","LogSalary_mean","seniority_mean","n_postings"]+OUTCOMES
ss = P[[c for c in scols if c in P.columns]].describe().T
ss = ss[["count","mean","std","min","25%","50%","75%","max"]]
ss.to_csv(OUT / "summary_statistics.csv")
print(f"   summary_statistics.csv")
print(ss.round(3).to_string())

# ═══════════════════════════════════════════════
# 8. CHARTS
# ═══════════════════════════════════════════════
print("\n" + "=" * 60)
print("8. Charts")
print("=" * 60)

# A. Coefficient plot
fig, axes = plt.subplots(1, 2, figsize=(16, 8))
for ax, (rl, title) in zip(axes, [(r1,"Channel 1: CII → Ratings"),
                                   (r2,"Channel 2: LogSalary → Ratings")]):
    if not rl:
        ax.set_title(title+" (no results)"); continue
    labs = [r["outcome"].replace("rating_","").replace("_"," ").title() for r in rl]
    bs = [r["beta"] for r in rl]
    ss = [r["se"] for r in rl]
    ps = [r.get("p_bh",r["p"]) for r in rl]
    cols = ["#d32f2f" if p<.05 else "#1976d2" if p<.1 else "#9e9e9e" for p in ps]
    yp = range(len(labs))
    ax.barh(yp, bs, xerr=[1.96*s for s in ss], color=cols, edgecolor="k",
            linewidth=.5, height=.6, capsize=3)
    ax.axvline(0, color="k", lw=.8, ls="--")
    ax.set_yticks(yp); ax.set_yticklabels(labs, fontsize=10)
    ax.set_xlabel("β coefficient"); ax.set_title(title, fontweight="bold")
    ax.invert_yaxis()
    ax.legend(handles=[Patch(fc="#d32f2f",label="p<0.05 (BH)"),
                       Patch(fc="#1976d2",label="p<0.10 (BH)"),
                       Patch(fc="#9e9e9e",label="n.s.")], loc="lower right", fontsize=9)
plt.tight_layout()
fig.savefig(OUT/"coefficient_plot.png", dpi=150, bbox_inches="tight"); plt.close()
print("   coefficient_plot.png")

# B. Lag sensitivity
if lag_results:
    fig, ax = plt.subplots(figsize=(8,5))
    lx = [r["lag"] for r in lag_results]
    by = [r["beta"] for r in lag_results]
    sy = [r["se"] for r in lag_results]
    py = [r["p"] for r in lag_results]
    cs = ["#d32f2f" if p<.05 else "#1976d2" if p<.1 else "#9e9e9e" for p in py]
    ax.bar(lx, by, yerr=[1.96*s for s in sy], color=cs, edgecolor="k", lw=.5,
           capsize=5, width=.5)
    ax.axhline(0, color="k", lw=.8, ls="--")
    ax.set_xlabel("Lag (quarters)"); ax.set_ylabel("β (CII → Overall Rating)")
    ax.set_title("Lag Sensitivity: CII Effect on Overall Rating", fontweight="bold")
    ax.set_xticks(lx)
    for l,b,s,p in zip(lx,by,sy,py):
        sig = "***" if p<.01 else "**" if p<.05 else "*" if p<.1 else "n.s."
        ax.annotate(f"{sig}", (l, b + 1.96*s + 0.002), ha="center", fontsize=10)
    fig.savefig(OUT/"lag_sensitivity.png", dpi=150, bbox_inches="tight"); plt.close()
    print("   lag_sensitivity.png")

# C. Scatter: CII vs overall rating (firm means)
fm = P.groupby("company_id").agg(cii=("CII_mean","mean"),
                                  rating=("overall_rating","mean"),
                                  n=("overall_rating","count")).reset_index()
fig, ax = plt.subplots(figsize=(8,6))
ax.scatter(fm["cii"], fm["rating"], s=fm["n"]*8, alpha=.5, edgecolors="k", lw=.3)
z = np.polyfit(fm["cii"], fm["rating"], 1)
xl = np.linspace(fm["cii"].min(), fm["cii"].max(), 100)
ax.plot(xl, np.polyval(z, xl), "r--", lw=2, label=f"slope={z[0]:.3f}")
corr = fm["cii"].corr(fm["rating"])
ax.set_xlabel("Mean CII (firm)"); ax.set_ylabel("Mean Overall Rating")
ax.set_title(f"CII vs Overall Rating  (r = {corr:.3f})", fontweight="bold")
ax.legend()
fig.savefig(OUT/"cii_vs_rating_scatter.png", dpi=150, bbox_inches="tight"); plt.close()
print("   cii_vs_rating_scatter.png")

# D. Panel distributions
fig, axes = plt.subplots(1,3, figsize=(15,5))
axes[0].hist(P["CII_mean"].dropna(), bins=50, color="#1976d2", edgecolor="k", lw=.3)
axes[0].set_title("CII (matched panel)", fontweight="bold"); axes[0].set_xlabel("CII")
axes[1].hist(P["LogSalary_mean"].dropna(), bins=50, color="#388e3c", edgecolor="k", lw=.3)
axes[1].set_title("LogSalary", fontweight="bold"); axes[1].set_xlabel("LogSalary")
axes[2].hist(P["overall_rating"].dropna(), bins=30, color="#f57c00", edgecolor="k", lw=.3)
axes[2].set_title("Overall Rating", fontweight="bold"); axes[2].set_xlabel("Rating (1-5)")
plt.tight_layout()
fig.savefig(OUT/"panel_distributions.png", dpi=150, bbox_inches="tight"); plt.close()
print("   panel_distributions.png")

# E. Heatmap: all outcomes correlation
outcome_data = P[OUTCOMES].dropna()
if len(outcome_data) > 10:
    corr_mat = outcome_data.corr()
    fig, ax = plt.subplots(figsize=(10,8))
    im = ax.imshow(corr_mat, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    labs = [o.replace("rating_","").replace("_"," ").title() for o in OUTCOMES]
    ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs, rotation=45, ha="right")
    ax.set_yticks(range(len(labs))); ax.set_yticklabels(labs)
    for i in range(len(labs)):
        for j in range(len(labs)):
            ax.text(j, i, f"{corr_mat.iloc[i,j]:.2f}", ha="center", va="center", fontsize=8)
    plt.colorbar(im, ax=ax, shrink=.8)
    ax.set_title("Outcome Correlation Matrix (Review Ratings)", fontweight="bold")
    plt.tight_layout()
    fig.savefig(OUT/"outcome_correlations.png", dpi=150, bbox_inches="tight"); plt.close()
    print("   outcome_correlations.png")

print("\n" + "=" * 60)
print("PIPELINE COMPLETE")
print("=" * 60)
for f in sorted(OUT.iterdir()):
    print(f"   {f.name:40s} {f.stat().st_size/1024:>8.0f} KB")
