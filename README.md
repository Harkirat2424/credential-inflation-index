# Do Job Ad Credentials Predict Employee Satisfaction? Evidence from Indian Financial Services

**Authors:** Prerit, Harkirat Singh, Devansh  
**Affiliation:** Plaksha University  
**Course:** Personnel Economics  

---

## Abstract

We construct a novel **Credential Intensity Index (CII)** — a composite z-score capturing how aggressively a firm's job postings demand education, experience, skills, and certifications — from 38,764 job advertisements across 89 BSE-listed Indian financial services firms spanning 26 quarters (FY2020–21 to FY2026–27). We merge this with 267,199 employee reviews from AmbitionBox to test whether elevated credential demands predict lower employee satisfaction.

Using a **precision-weighted two-way fixed effects (TWFE)** panel regression on 1,122 firm-quarter observations, we find:

1. **A 1-SD increase in CII predicts a 0.08–0.11 point decline in satisfaction** (on a 1–5 scale) across job security, promotions, and overall rating — with all eight satisfaction dimensions showing negative coefficients (sign-test p < 0.004).
2. **Skill Count is the sole driver.** A horse-race decomposition entering all five CII sub-components simultaneously reveals that the number of distinct skills demanded is significant in all 8 dimensions, while education, experience, and skill difficulty are significant in zero.
3. **No compensating wage effect.** Advertised salary is insignificant across all models — firms demand more but do not pay more.
4. **The effect is an acute onboarding shock.** The negative association is concentrated at a 1-quarter lag and vanishes by 2 quarters, consistent with initial expectation–reality mismatch rather than permanent confounding.

---

## Data Sources

| Dataset | Source | Raw Size | After Processing | Description |
|---------|--------|----------|------------------|-------------|
| Job Postings | Revelio Labs | 479,099 ads | 38,764 unique | Indian financial services job descriptions (2020–2026), pre-tagged with O\*NET codes |
| Employee Reviews | AmbitionBox | 267,199 reviews | 267,199 | 8-dimension satisfaction ratings (1–5 scale): Overall, Job Security, Promotions, Culture, Work Satisfaction, Work-Life Balance, Salary, Skill Development |
| Firm Universe | BSE India | 123 listed firms | 89 matched | BSE-listed financial services companies, matched via ISIN codes and stock tickers |

**Final regression panel:** N = 1,122 firm-quarter cells · G = 89 firms · T = 26 quarters · Mean 31.7 postings per cell · Mean 238.1 reviews per cell

> **Note:** Raw data files are not included in this repository due to size (>13 GB) and licensing restrictions. Contact the authors for data access.

---

## Methodology

### 1. Credential Intensity Index (CII)

Each job posting is decomposed into five credential dimensions, extracted via regex pattern matching against each job description:

| Component | Symbol | Measurement | Extraction Method |
|-----------|--------|-------------|-------------------|
| **Education** | E | Degree hierarchy score (0–4) | Regex ladder: PhD (4) → CA/CFA (3.5) → Master's/MBA (3) → Bachelor's (2) → Diploma (1) |
| **Skill Count** | S | Number of distinct skills demanded | 121-skill taxonomy compiled into regex patterns, matched longest-first |
| **Skill Difficulty** | D | Mean difficulty (1–5 scale) of required skills | Each matched skill looked up in a hand-coded difficulty map (Basic → Expert) |
| **Skill Breadth** | B | Count of distinct domain categories (out of 7) | Each skill mapped to one of 7 categories (Technical, Financial, Analytical, Communication, Regulatory, Management, Operations) |
| **Experience** | X | Years of experience required | Regex extracts "X years of experience" patterns, capped at 40 |

Each sentence in the job description is classified as **required** or **preferred** using keyword signals. Preferred items are weighted at 0.5×.

#### CII Sub-Component Distributions

<p align="center">
  <img src="figures/eda/chart_component_distributions.png" alt="CII Sub-Component Distributions" width="100%">
</p>

*Distribution of each CII component across 25,000 job advertisements. Education (E) is concentrated at Bachelor's level; Experience (X) peaks at 0 (not stated); Skill Count (S) centers around 3–5 skills; Skill Difficulty (D) averages at the Intermediate–Specialist boundary (2.4); Skill Breadth (B) peaks at 2 categories.*

#### How Credentials Vary by Seniority

<p align="center">
  <img src="figures/eda/chart_cii_by_seniority.png" alt="CII by Seniority" width="100%">
</p>

*Credential demands increase monotonically with seniority for Experience and Skill Count but are relatively flat for Skill Difficulty — a junior quant uses tools just as complex as a senior director. The composite CII (panel f) is lowest for Entry/Junior roles and highest for Executive/VP roles.*

#### Credential Trends Over Time (2020–2026)

<p align="center">
  <img src="figures/eda/chart_cii_over_time.png" alt="CII Over Time" width="85%">
</p>

*Skill Count (red) and Experience (green) have risen sharply since 2023, while Education (blue) and Skill Difficulty (orange) remain flat. This divergence suggests that the increasing credential intensity in Indian financial services is driven by firms adding more skills to job postings — not by raising degree thresholds.*

**Z-score standardization:** Each component is standardized within O\*NET occupation groups (831 distinct groups from Revelio Labs) to ensure apples-to-apples comparisons. **CII computation:** Equal-weight average of the five z-scored components. Validated against a PCA-weighted alternative (correlation r > 0.9).

#### CII Distribution at the Firm-Quarter Level

<p align="center">
  <img src="figures/eda/chart_cii_distribution.png" alt="CII Distribution" width="75%">
</p>

*The CII is approximately normally distributed across 1,122 firm-quarter cells, centered slightly below zero (panel mean = −0.064), with sufficient variance (SD = 0.305) for regression analysis.*

### 2. Firm Matching

Entity resolution between job postings (Revelio Labs) and employee reviews (AmbitionBox) is performed via **ISIN codes and BSE stock tickers** — not fuzzy name matching. A mapping dictionary (`clean_matched_firms_dictionary.csv`) maps `rc_id` (job ads) ↔ `company_id` (reviews). Four corrupted matches were identified and removed in a manual audit.

#### Cross-Sectional Relationship: CII vs. Employee Rating

<p align="center">
  <img src="figures/regression/firm_scatter.png" alt="Firm Scatter" width="70%">
</p>

*Each bubble is a firm; size proportional to observation count. The raw cross-sectional correlation is weakly positive (r = 0.13) — but this is confounded by firm-level heterogeneity. The TWFE regression below strips out this confounding.*

### 3. Econometric Specification

**Precision-weighted two-way fixed effects (TWFE) panel regression:**

$$Y_{f,t}^{(k)} = \alpha_f + \gamma_t + \beta_1 \overline{\text{CII}}_{f,t-1} + \beta_2 \ln(\text{Salary}_{f,t-1}) + \beta_3 \text{Seniority}_{f,t-1} + \beta_4 \text{Postings}_{f,t-1} + \varepsilon_{f,t}^{(k)}$$

| Element | Description |
|---------|-------------|
| $Y_{f,t}^{(k)}$ | Mean employee satisfaction for firm $f$ in quarter $t$ on dimension $k$ (1–5 scale) |
| $\alpha_f$ | Firm fixed effects (89 parameters) — absorbs time-invariant firm characteristics |
| $\gamma_t$ | Quarter fixed effects (26 parameters) — absorbs macro shocks (COVID, RBI policy, seasonality) |
| $\overline{\text{CII}}_{f,t-1}$ | Mean CII of job ads posted by firm $f$ in quarter $t-1$ (one-quarter lag) |
| $\ln(\text{Salary}_{f,t-1})$ | Log mean advertised salary — tests compensating wage differential hypothesis |
| Seniority$_{f,t-1}$ | Mean seniority level of posted roles — controls for hiring mix shifts |
| Postings$_{f,t-1}$ | Number of job ads — controls for firm growth/contraction |

**Key design choices:**
- **One-quarter lag** ensures temporal precedence (hiring decisions in $t-1$ → reviews in $t$), consistent with the 90–180 day onboarding cycle.
- **Precision weighting** by $\ln(\text{ReviewCount}_{f,t}+1)$ gives more influence to well-measured cells.
- **Firm-clustered standard errors** (G = 89 clusters) account for within-firm serial correlation.

---

## Results

### Finding 1: Higher CII Predicts Lower Satisfaction

#### Table 3 — Credential Intensity and Workplace Satisfaction Dimensions

<p align="center">
  <img src="figures/regression/table3_main_results.png" alt="Table 3 — Main Results" width="100%">
</p>

**Precision-weighted TWFE estimates — CII coefficient across 8 satisfaction dimensions:**

| Dimension | β (CII$_{t-1}$) | Std. Error | p-value | Significance |
|-----------|:---:|:---:|:---:|:---:|
| **Job Security** | −0.109 | 0.043 | 0.012 | \*\* |
| **Promotions & Career Growth** | −0.092 | 0.044 | 0.036 | \*\* |
| **Overall Rating** | −0.084 | 0.042 | 0.048 | \*\* |
| Company Culture | −0.076 | 0.040 | 0.058 | \* |
| Work Satisfaction | −0.075 | 0.044 | 0.090 | \* |
| Work-Life Balance | −0.072 | 0.041 | 0.083 | \* |
| Salary & Benefits | −0.071 | 0.039 | 0.072 | \* |
| Skill Development | −0.042 | 0.042 | 0.310 | — |

**Key takeaways:**
- **All 8 coefficients are negative.** The probability of observing 8 negative signs by chance under the null is $(0.5)^8 = 0.004$, constituting strong sign-uniformity evidence independent of individual p-values.
- **3 dimensions significant at 5%** (Job Security, Promotions, Overall Rating) and **4 more at 10%** (Culture, Work Satisfaction, Work-Life Balance, Salary). Only Skill Development is insignificant — which makes theoretical sense: overqualified employees may still rate their learning opportunities highly.
- **Economic magnitude:** A 1-SD increase in CII predicts a **0.05-point drop in Job Security** and a **0.04-point drop in Overall Rating** on the 5-point scale. In standardized terms, that is roughly **9–11% of a standard deviation** in satisfaction — a modest but non-trivial within-firm effect, comparable to what labor economics studies typically find for workplace policy interventions.

#### Three-Channel Coefficient Plot

<p align="center">
  <img src="figures/regression/main_coefficients.png" alt="Three Channel Coefficients" width="100%">
</p>

*Left panel: CII coefficients are uniformly negative across all 8 dimensions. Center: Salary coefficients hover around zero — no compensating wage effect. Right: Seniority has a mild positive association with some dimensions.*

> **→ Hypothesis 1 (CII hurts satisfaction): Supported.** 7 of 8 dimensions significant, all 8 negative.
> 
> **→ Hypothesis 2 (compensating wage differential): Not supported.** Salary insignificant in all 8 models (p > 0.22).

---

### Finding 2: Skill Count is the Sole Driver

#### Table 4 — Horse-Race Among CII Sub-Components

<p align="center">
  <img src="figures/regression/table4_horserace.png" alt="Table 4 — Horse-Race" width="100%">
</p>

When all sub-components compete in the same regression, **only Skill Count survives:**

| Dimension | Skill Count β | p-value | Sig. |
|-----------|:---:|:---:|:---:|
| **Promotions & Growth** | −0.037 | 0.003 | \*\*\* |
| **Salary & Benefits** | −0.030 | 0.004 | \*\*\* |
| **Work Satisfaction** | −0.034 | 0.005 | \*\*\* |
| **Job Security** | −0.032 | 0.019 | \*\* |
| **Company Culture** | −0.026 | 0.021 | \*\* |
| **Work-Life Balance** | −0.026 | 0.029 | \*\* |
| Overall Rating | −0.022 | 0.055 | \* |
| Skill Development | −0.021 | 0.072 | \* |

**The losers:**
- Education: 0 of 8 significant (minimum p = 0.53)
- Experience: 0 of 8 significant (minimum p = 0.31)
- Skill Difficulty: 0 of 8 significant (minimum p = 0.14)

#### Horse-Race Visualization

<p align="center">
  <img src="figures/regression/horserace_subcomponents.png" alt="Horse-Race Visual" width="90%">
</p>

*The red bars (Skill Count) plunge below zero in every cluster. No other component does this. Education (blue), Experience (green), and Skill Difficulty (yellow) are noise around zero.*

**Interpretation:** The credential penalty is not about the degree threshold or years of experience — it is about **how many distinct skills** appear on the job posting. A posting that lists Python, SQL, Tableau, Power BI, Jira, and Salesforce is functionally asking one person to cover multiple specializations. This signals **role scope creep and poor job definition**, leading to overload and dissatisfaction.

**Economic magnitude:** A 1-SD increase in Skill Count (~3 additional skills per posting) leads to a **0.11-point drop in Promotions** and a **0.10-point drop in Work Satisfaction** — roughly **20–23% of a standard deviation** in satisfaction.

---

### Finding 3: Acute Onboarding Shock, Not Permanent

#### Lag Sensitivity Analysis

<p align="center">
  <img src="figures/regression/lag_sensitivity.png" alt="Lag Sensitivity" width="65%">
</p>

| Lag | β (Overall Rating) | p-value | Interpretation |
|:---:|:---:|:---:|---|
| **1 quarter** | **−0.084** | **0.048** | Strongest — aligns with onboarding timeline |
| 2 quarters | −0.002 | 0.966 | 98% attenuation — effect has dissipated |
| 3 quarters | +0.03 | 0.380 | Noise |
| 4 quarters | +0.04 | 0.213 | Noise |

The sharp Lag 1 → Lag 2 decay is consistent with three mechanisms:
1. **Turnover sorting:** The most dissatisfied overqualified hires quit within the first quarter, removing negative reviewers.
2. **Expectation adaptation:** Remaining employees adjust to organizational reality.
3. **Cohort dilution:** New hires from subsequent quarters dilute the original signal.

This temporal pattern rules out permanent unobserved confounding (which would appear equally at all lags) and supports the interpretation that credential intensity captures a **genuine, front-loaded onboarding shock**.

---

## Summary of Hypotheses

| Hypothesis | Statement | Verdict |
|:---:|---|:---:|
| H1 | Higher CII → lower employee satisfaction | ✅ **Supported** (7/8 dimensions significant, all 8 negative) |
| H2 | Higher salary compensates for credential demands | ❌ **Not supported** (salary insignificant in all 8 models) |

---

## Repository Structure

```
├── cii_pipeline/              # Core CII computation package
│   ├── config.py              # Paths, constants, hyperparameters
│   ├── preprocess.py          # Data cleaning and sampling
│   ├── fast_extractor.py      # Regex-based feature extraction (E, S, D, B, X)
│   ├── taxonomy.py            # Hand-coded skill difficulty & category maps (121 skills)
│   ├── postprocess.py         # D_raw and B_raw computation
│   ├── standardize.py         # Within-O*NET z-score standardization + CII
│   ├── aggregate.py           # Job-level → firm-quarter aggregation
│   ├── eda.py                 # Exploratory data analysis charts
│   ├── extractors.py          # LLM-based extraction (Gemini API)
│   ├── llm_benchmark.py       # Benchmark LLM vs regex extraction
│   └── run_pipeline.py        # End-to-end pipeline runner
│
├── scripts/
│   ├── pipeline_runners/      # Top-level pipeline & regression scripts
│   ├── charts/                # Chart/slide generation scripts
│   ├── tables/                # Publication table generation scripts
│   └── docs/                  # Report/document generation scripts
│
├── regression_output/         # Regression results (CSVs, JSONs, PNGs)
├── cii_output/                # CII pipeline outputs and EDA charts
├── figures/                   # Curated figures for the paper
│   ├── eda/                   # Exploratory analysis charts
│   └── regression/            # Regression result tables and plots
│
├── docs/                      # Documentation and presentation materials
│   ├── final_presentation.pdf
│   ├── complete_project_explainer.md
│   ├── complete_research_writeup.md
│   ├── econometrics_and_regression_guide.md
│   └── pipeline_flowchart.jpeg
│
├── .gitignore
└── README.md
```

---

## Replication

### Prerequisites

```bash
pip install pandas numpy scipy statsmodels matplotlib seaborn
```

### Running the Pipeline

```bash
# 1. CII computation (requires raw data in project root)
python -m cii_pipeline.run_pipeline

# 2. Regression analysis
python scripts/pipeline_runners/run_clean_pipeline.py

# 3. Horse-race decomposition
python scripts/pipeline_runners/run_horserace_subcomponents.py

# 4. Generate figures
python scripts/charts/make_component_chart.py
python scripts/charts/make_lag_sensitivity_chart.py
```

---

## Citation

```
Singh, H., Prerit, & Devansh. (2026). Do Job Ad Credentials Predict Employee
Satisfaction? Evidence from Indian Financial Services. Plaksha University.
```

---

## License

This project is for academic purposes. Please contact the authors before reuse.
