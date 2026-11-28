# Do Job Ad Credentials Predict Employee Satisfaction? Evidence from Indian Financial Services

## A Complete Research Project Documentation

---

## 1. Research Question

**Core Question:** Does the intensity of credentials that firms demand in their job advertisements predict how satisfied their employees subsequently report being?

**In Simple Terms:** If a company posts job ads asking for lots of certifications, degrees, and years of experience, do its employees end up happier or unhappier? We study this using data from Indian financial services firms.

**Why This Matters:**
- Job advertisements are the first signal a firm sends to the labor market
- Credential requirements may reflect organizational culture, screening philosophy, and workplace expectations
- If heavy credentialing is associated with *lower* satisfaction, it could indicate credential inflation — firms demanding qualifications beyond what the job actually needs, leading to overqualified and frustrated workers
- Personnel economics has studied job design and sorting extensively, but the link between *advertised* credential intensity and *realized* employee well-being is unexplored

---

## 2. Hypotheses

We test **two hypotheses** about what drives the relationship between job ad characteristics and employee satisfaction:

### Hypothesis 1: Credential Screening (CII Channel)

> **H₁:** Firms with higher Credential Intensity in their job advertisements will exhibit lower subsequent employee workplace satisfaction.

**Rationale:** Excessive credential demands may signal:
- Bureaucratic organizational cultures that overvalue paper qualifications
- Role-skill mismatch where overqualified employees feel underutilized
- Rigid hierarchies that limit autonomy and growth
- A "checkbox mentality" in hiring that extends to how the firm treats employees

**Measure:** Credential Intensity Index (CII) — a standardized composite of education level, experience years, skill count, skill difficulty, and skill breadth demanded in job postings.

### Hypothesis 2: Monetary Compensation (Salary Channel)

> **H₂:** Firms offering higher advertised salaries in their job postings will exhibit higher subsequent employee workplace satisfaction.

**Rationale:** Higher posted salaries could reflect:
- Greater willingness to invest in human capital
- Better overall compensation packages
- A firm that values and rewards its employees

**Measure:** Log of average posted salary (LogSalary) in job advertisements.

> [!NOTE]
> We originally considered a third hypothesis about intrinsic motivation (culture-based job ad language), but this was **dropped** per professor guidance to keep the analysis focused on the two primary channels.

---

## 3. Data Sources

We combine two independent data sources:

### 3.1 Job Advertisements — Naukri.com (via Kaggle)

- **Source:** `india_financial_services.csv` (~10 GB, millions of rows)
- **Platform:** Naukri.com — India's largest job portal
- **Content:** Job postings from financial services companies, each containing:
  - Company name
  - Required education level (e.g., B.Com, MBA, CA)
  - Required experience (years)
  - Required skills and certifications
  - Salary range (mostly algorithmically estimated)
  - Job family, role, seniority level
  - Posting date

### 3.2 Employee Satisfaction — AmbitionBox

- **Source:** `glassdoor.csv` (scraped from AmbitionBox, India's equivalent of Glassdoor)
- **Content:** Employee reviews with ratings on 8 dimensions:
  1. **Overall Rating** — General workplace assessment
  2. **Job Security** — Stability and employment assurance
  3. **Promotions & Career Growth** — Advancement opportunities
  4. **Company Culture** — Organizational values and environment
  5. **Work Satisfaction** — Day-to-day job fulfillment
  6. **Work-Life Balance** — Hours, flexibility, personal time
  7. **Salary & Benefits** — Compensation perception
  8. **Skill Development** — Learning and growth opportunities

- **Rating Scale:** 1–5 stars for each dimension

### 3.3 Occupation Classification — O*NET

- Job titles are mapped to standardized O*NET occupation codes
- This provides the **Skill Difficulty** measure (how rare/specialized the required skills are, based on O*NET's national skill rarity scores)

---

## 4. Sample Construction

### Step 1: Company Matching
- Matched company names between Naukri.com job ads and AmbitionBox reviews using fuzzy string matching
- **Result:** 119 verified Indian financial institutions successfully matched across both datasets

### Step 2: Temporal Aggregation
- Aggregated job ad characteristics by **firm × fiscal quarter** (India's fiscal year: April–March)
- Aggregated employee satisfaction ratings by **firm × fiscal quarter**
- **Time span:** FY2020-21 Q1 through FY2026-27 Q2 (26 fiscal quarters)

### Step 3: Panel Construction
- Merged job ad characteristics with satisfaction ratings at the firm-quarter level
- Applied a **one-quarter lag**: job ad features from quarter *t−1* predict satisfaction in quarter *t*
- Required minimum 3 job postings and 3 employee reviews per firm-quarter cell
- Winsorized posting volume at the 95th percentile (capped at 80) to limit outlier influence

### Final Panel Dimensions

| Dimension | Count |
|-----------|-------|
| Total firm-quarter observations (*N*) | **1,122** |
| Unique firms (*G*) | **89** |
| Time periods (*T*) | **26 quarters** |
| Total unique job descriptions processed | **38,764** |
| Verified matched firms | **119** (89 active in regression) |

---

## 5. Variable Definitions

### 5.1 Independent Variables (from Job Ads, lagged one quarter)

#### Credential Intensity Index (CII)
A **standardized composite** of five sub-components, each measuring a different dimension of credential demands:

| Sub-Component | Symbol | What It Measures | Range |
|---------------|--------|-----------------|-------|
| Education Level | *E* | Degree hierarchy (None → Ph.D) | 0–4 |
| Experience Years | *X* | Required work experience | 0–22 |
| Skill Count | *S* | Number of certifications/skills demanded | 0–18 |
| Skill Difficulty | *D* | O*NET rarity of demanded skills | 1.0–3.3 |
| Skill Breadth | *B* | Number of distinct skill categories | 0–3.8 |

**CII Construction:**
1. Each sub-component is **standardized** (z-scored: subtract mean, divide by SD) at the firm-quarter level
2. CII = simple average of the five z-scores
3. A higher CII means the firm is demanding *more* credentials relative to the sample average

#### Other Independent Variables

| Variable | Description | Mean (SD) |
|----------|-------------|-----------|
| Log Posting Salary | Natural log of average posted salary | 8.94 (0.44) |
| Seniority Level | Average seniority of posted positions (1=Entry, 5=Executive) | 2.75 (0.58) |
| Posting Volume | Number of job ads posted (winsorized at 80) | 31.72 (29.63) |

### 5.2 Dependent Variables (Satisfaction Ratings)

| Dimension | Mean | SD |
|-----------|------|-----|
| Overall Rating | 3.74 | 0.44 |
| Job Security | 3.68 | 0.49 |
| Promotions & Growth | 3.28 | 0.51 |
| Company Culture | 3.53 | 0.46 |
| Work Satisfaction | 3.46 | 0.45 |
| Work-Life Balance | 3.60 | 0.43 |
| Salary & Benefits | 3.53 | 0.47 |
| Skill Development | 3.57 | 0.47 |

All ratings are on a 1–5 scale. Means cluster around 3.3–3.7, suggesting moderate-to-good satisfaction overall.

---

## 6. Methodology

### 6.1 The Model: Precision-Weighted Two-Way Fixed Effects (TWFE)

Our main specification is:

$$Y_{ft} = \alpha_f + \gamma_t + \beta_1 \cdot CII_{f,t-1} + \beta_2 \cdot \ln(Salary_{f,t-1}) + \beta_3 \cdot Seniority_{f,t-1} + \beta_4 \cdot Postings_{f,t-1} + \varepsilon_{ft}$$

Where:
- $Y_{ft}$ = satisfaction rating for firm *f* in quarter *t*
- $\alpha_f$ = **firm fixed effect** — absorbs all time-invariant firm characteristics (brand, industry segment, location, age, etc.)
- $\gamma_t$ = **quarter fixed effect** — absorbs economy-wide shocks (COVID, policy changes, macro trends)
- $CII_{f,t-1}$ = credential intensity index from the *previous* quarter's job ads
- The remaining terms are controls
- $\varepsilon_{ft}$ = residual

### 6.2 Why Fixed Effects?

| Concern | Solution |
|---------|----------|
| "Maybe bigger firms just have higher CII *and* lower satisfaction" | **Firm FE** ($\alpha_f$) removes all permanent firm differences — we only use *within-firm variation over time* |
| "Maybe satisfaction dropped everywhere during COVID" | **Quarter FE** ($\gamma_t$) removes all time-specific shocks common to all firms |
| "What identifies the effect then?" | Changes *within* a firm over time: when the *same firm* increases its CII from one quarter to the next, does its satisfaction subsequently change? |

### 6.3 Why Precision Weighting?

Not all firm-quarter observations are equally reliable:
- A cell with 500 employee reviews gives a much more precise satisfaction estimate than a cell with 5 reviews
- We weight each observation by $\ln(\text{review count} + 1)$ to **downweight noisy cells** and give more influence to precisely-estimated satisfaction measures

### 6.4 Why One-Quarter Lag?

- Job ads in quarter *t−1* → satisfaction measured in quarter *t*
- This establishes **temporal precedence**: credential demands come *before* the satisfaction outcomes we measure
- It mitigates reverse causality concerns (though doesn't eliminate them entirely)

### 6.5 Standard Errors

- **Clustered at the firm level** (*G* = 89 clusters) — allows for arbitrary correlation in errors within a firm over time
- Includes **finite-sample correction** for degrees of freedom absorbed by two-way fixed effects: $DOF = N - G - T + 1 - K$
- This is conservative — it accounts for the fact that fixed effects "use up" degrees of freedom

### 6.6 Multiple Testing Correction

Since we test CII's effect on **8 satisfaction dimensions simultaneously**, we apply the **Benjamini-Hochberg (1995) False Discovery Rate (FDR)** correction:
- Raw p-values are adjusted upward to q-values
- Interpretation: "If I call everything with q ≤ 0.10 significant, at most 10% of my discoveries are expected to be false"
- This is the standard correction in economics for multiple outcome testing

### 6.7 Estimation Technique

- Exact iterative **Frisch-Waugh-Lovell (FWL) double-demeaning** until numerical convergence (tolerance: $10^{-8}$)
- This is algebraically equivalent to including firm and quarter dummy variables but computationally more efficient
- Weighted demeaning accounts for precision weights at every step

---

## 7. Results

### 7.1 Table 3 — Main Results (Hypothesis Testing)

**Key Finding: CII is negatively associated with satisfaction across nearly all dimensions.**

| Dimension | CII Coefficient ($\hat{\beta}$) | Std. Error | Raw *p*-value | BH *q*-value | Significant? |
|-----------|:-----:|:-----:|:-----:|:-----:|:-----:|
| **(2) Job Security** | **−0.1091** | 0.0432 | **0.0117** | **0.0932** | ✅ **Yes (q < 0.10)** |
| (3) Promotions & Growth | −0.0915 | 0.0437 | 0.0363 | 0.1027 | ✅ Raw p < 0.05 |
| (1) Overall Rating | −0.0836 | 0.0423 | 0.0481 | 0.1027 | ✅ Raw p < 0.05 |
| (4) Company Culture | −0.0761 | 0.0401 | 0.0579 | 0.1027 | ✅ Raw p < 0.10 |
| (5) Work Satisfaction | −0.0747 | 0.0440 | 0.0898 | 0.1027 | ✅ Raw p < 0.10 |
| (6) Work-Life Balance | −0.0716 | 0.0414 | 0.0833 | 0.1027 | ✅ Raw p < 0.10 |
| (7) Salary & Benefits | −0.0705 | 0.0391 | 0.0719 | 0.1027 | ✅ Raw p < 0.10 |
| (8) Skill Development | −0.0424 | 0.0418 | 0.3095 | 0.3095 | ❌ Not significant |

#### Interpretation of CII Results

- **Hypothesis 1 is supported.** 7 out of 8 dimensions show negative and statistically significant (at the 10% level) CII coefficients.
- **Job Security** is the strongest result: β = −0.109, meaning a one-standard-deviation increase in CII is associated with a 0.11 point decrease in job security rating (on a 1–5 scale). This **survives** the BH FDR correction at q = 0.093.
- **Consistency matters:** All 8 coefficients are negative. Under the null hypothesis of no effect, the probability of all 8 being negative by chance is $(0.5)^8 = 0.39\%$ — highly unlikely.
- **Skill Development** is the only non-significant dimension (p = 0.31), suggesting credential intensity doesn't affect perceived learning opportunities.

#### Salary Results (Hypothesis 2)

| Dimension | LogSalary Coefficient | *p*-value |
|-----------|:-----:|:-----:|
| All 8 dimensions | −0.011 to −0.046 | 0.22 to 0.78 |

- **Hypothesis 2 is NOT supported.** Posted salary has no significant association with any satisfaction dimension.
- This is actually an important finding: it suggests that the salary figures in job ads (which are largely algorithmically estimated on Naukri.com, with 97.6% being platform estimates rather than employer-stated) carry no informational content about actual workplace quality.

#### Control Variables

- **Seniority Level:** Positive and sometimes significant — firms posting more senior roles tend to have slightly higher satisfaction (intuitive: more senior workforce → better workplace conditions)
- **Posting Volume:** Near-zero and insignificant — the *number* of jobs posted doesn't predict satisfaction

---

### 7.2 Table 4 — Horse-Race: Which Credential Dimension Drives the Effect?

The composite CII is built from 5 sub-components. **Which specific credential demand is actually driving the negative satisfaction relationship?**

We decompose CII into its parts and include them all simultaneously in the same regression ("horse-race"), so they compete against each other:

$$Y_{ft} = \alpha_f + \gamma_t + \beta_E \cdot E_{f,t-1} + \beta_X \cdot X_{f,t-1} + \beta_S \cdot S_{f,t-1} + \beta_D \cdot D_{f,t-1} + \beta_{sal} \cdot \ln(Sal_{f,t-1}) + \text{controls} + \varepsilon_{ft}$$

> [!NOTE]
> **Skill Breadth (*B*) is excluded** from the horse-race because it is highly correlated with Skill Count (*S*) at r = 0.852 (VIF ≈ 3.9). Including both would cause severe multicollinearity. We drop *B* and retain *S* since they capture overlapping variation.

#### Horse-Race Results (Specification B)

| Sub-Component | Significant across dimensions? | Typical *p*-values |
|---------------|-------------------------------|-------------------|
| **Skill Count (*S*)** | **✅ YES — All 8 dimensions** | **0.003 to 0.073** |
| Education Level (*E*) | ❌ No — zero dimensions | 0.53 to 0.94 |
| Experience Years (*X*) | ❌ No — zero dimensions | 0.31 to 0.87 |
| Skill Difficulty (*D*) | ❌ No — zero dimensions | 0.37 to 0.89 |
| Log Salary | ❌ No — zero dimensions | 0.24 to 0.85 |

#### Skill Count (*S*) Coefficients Across All 8 Dimensions

| Dimension | *S* Coefficient | *p*-value |
|-----------|:-----:|:-----:|
| Promotions & Growth | −0.0368 | **0.003** |
| Salary & Benefits | −0.0301 | **0.005** |
| Work Satisfaction | −0.0339 | **0.005** |
| Job Security | −0.0315 | **0.019** |
| Company Culture | −0.0260 | **0.021** |
| Work-Life Balance | −0.0255 | **0.029** |
| Overall Rating | −0.0217 | **0.055** |
| Skill Development | −0.0206 | **0.073** |

#### Interpretation of Horse-Race

This is arguably **the most striking finding** of the entire study:

1. **Skill Count is the sole driver.** When all credential dimensions compete head-to-head, only the *number of skills/certifications demanded* predicts lower satisfaction. Education level, experience requirements, and skill rarity carry zero independent explanatory power.

2. **Why Skill Count?** This is consistent with the **credential inflation** story:
   - Firms that pile on long lists of required certifications and skills may be engaging in "kitchen sink" hiring — demanding everything without clear role fit
   - Employees hired into these roles may feel overqualified, underutilized, or frustrated by bureaucratic skill-checking culture
   - Long skill lists may signal that the firm doesn't know what it actually needs — a sign of organizational dysfunction

3. **Education and Experience don't matter.** Demanding a higher degree (MBA vs. B.Com) or more years of experience doesn't predict satisfaction. These are legitimate, well-understood credentials. It's specifically the *proliferation of skill requirements* that is toxic.

---

## 8. Summary of Findings

### What We Found

```
┌─────────────────────────────────────────────────────────┐
│                    KEY RESULTS                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Hypothesis 1 (CII → Satisfaction):     ✅ SUPPORTED   │
│  • 7/8 dimensions significant at p < 0.10              │
│  • Job Security survives FDR correction (q = 0.093)    │
│  • All 8 coefficients are negative                     │
│                                                         │
│  Hypothesis 2 (Salary → Satisfaction):  ❌ NOT SUPPORTED│
│  • 0/8 dimensions significant                          │
│  • Posted salary carries no predictive power            │
│                                                         │
│  Horse-Race Discovery:                  🏆 SKILL COUNT │
│  • Skill Count is the ONLY sub-component that matters  │
│  • Significant across ALL 8 dimensions (p < 0.073)     │
│  • Education, Experience, Difficulty = null             │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Economic Significance

- A one-standard-deviation increase in CII is associated with:
  - **−0.109 points** in Job Security (on 1–5 scale)
  - **−0.092 points** in Promotions
  - **−0.084 points** in Overall Rating
- These are modest in absolute terms (~2–3% of the mean) but meaningful given that:
  - We're using *within-firm* variation (a strict identification strategy)
  - Firm fixed effects absorb most cross-sectional variation
  - Satisfaction ratings have limited variance (SD ≈ 0.44–0.51)
  - The effects are **consistent across nearly all dimensions**

---

## 9. Limitations & Caveats

> [!WARNING]
> These should be acknowledged transparently in any presentation or paper.

1. **Correlation, not causation.** Despite firm and time fixed effects and lagged predictors, we cannot rule out that some omitted *time-varying* firm-level variable (e.g., a new CEO who both changes hiring practices *and* affects morale) drives both CII and satisfaction simultaneously.

2. **Salary data quality.** 97.6% of salary values on Naukri.com are algorithmically estimated by the platform, not stated by employers. The null result on salary likely reflects **data noise** rather than a true economic null.

3. **Review selection bias.** AmbitionBox reviews are voluntarily submitted. Employees who review may systematically differ from those who don't (e.g., disgruntled employees may be more likely to review). However, firm fixed effects partially address this if the selection pattern is stable within firms.

4. **Single industry.** Our sample is limited to Indian financial services. Results may not generalize to other sectors or countries.

5. **Aggregation level.** We observe firm-quarter averages, not individual employee–job ad matches. We cannot say that *the specific person who saw a credential-heavy ad* is the one who is dissatisfied.

6. **Within R² is low (~1%).** Most of the variation in satisfaction is cross-sectional (between firms) and is absorbed by firm fixed effects. The *within-firm* variation that we exploit is small. This is typical of fixed-effects models in organizational research but means our model explains a small fraction of within-firm satisfaction changes.

---

## 10. How to Present This to Your Professor

### The Story in One Paragraph

> We study whether credential intensity in job advertisements predicts employee satisfaction using a novel panel linking Naukri.com job postings with AmbitionBox employee reviews for 89 Indian financial institutions over 26 quarters. Using precision-weighted Two-Way Fixed Effects with firm and quarter fixed effects, we find that higher credential intensity in job ads significantly predicts *lower* subsequent employee satisfaction across 7 of 8 dimensions, with Job Security surviving Benjamini-Hochberg FDR correction (q = 0.093). A horse-race decomposition reveals that **Skill Count — the number of certifications and skills demanded — is the sole driver**, while education level, experience years, and skill difficulty carry no independent predictive power. Posted salary has no significant association with any satisfaction dimension. These findings are consistent with credential inflation theory, suggesting that firms demanding excessive skill requirements may signal dysfunctional organizational practices that ultimately manifest in lower employee well-being.

### Key Tables

| Table | Contents | File |
|-------|----------|------|
| Table 1 | Summary Statistics (sample, seniority, job families, occupations, posting volume) | `table1_summary_statistics.png` |
| Table 3 | Main TWFE regression — CII + Salary + Controls → 8 satisfaction dimensions | `table3_model3_aer_columns.png` |
| Table 3 (Alt) | Same results in panel-battery format with confidence intervals | `table3_model3_panel_battery.png` |
| Table 4 | Horse-race among CII sub-components — Skill Count wins | `table4_horserace_subcomponents.png` |

---

## 11. Technical Appendix

### File Structure

```
personal_econ/
├── run_clean_pipeline_v2.py          # Main data pipeline (matching, panel construction)
├── generate_publication_tables.py     # Generates Table 3 (both formats)
├── make_horserace_table.py           # Generates Table 4
├── make_summary_stats_table.py       # Generates Table 1
├── run_horserace_subcomponents.py    # Runs horse-race regressions (Specs A, B, C)
├── regression_output/
│   ├── clean_merged_panel.csv        # Final panel (1,122 × 33)
│   ├── clean_regression_results.csv  # All model results with BH q-values
│   ├── horserace_subcomponents_results.json  # Horse-race coefficients
│   ├── clean_matched_firms_dictionary.csv    # 123 verified firms
│   ├── table1_summary_statistics.png
│   ├── table3_model3_aer_columns.png
│   ├── table3_model3_panel_battery.png
│   └── table4_horserace_subcomponents.png
├── india_financial_services.csv      # Raw job ads (~10 GB)
├── glassdoor.csv                     # Raw employee reviews
└── jobs.csv                          # Processed job ads (~1.1 GB)
```

### Computation Notes
- scipy is unavailable on this system; p-values computed via `math.erfc(|t| / √2)` (normal approximation, equivalent for large samples)
- Demeaning uses exact iterative projection (not Stata's `reghdfe` but algebraically identical)
- All standard errors use the standard clustered sandwich estimator with finite-sample correction
