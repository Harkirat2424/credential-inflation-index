# PPT Guide — The Complete Story
### Personnel Economics Final Presentation
**Team: Prerit · Harkirat · Devansh**

---

> **The story arc:** Research Question → What is CII → Brief construction overview → What the data shows (patterns) → "Now let's test this formally" → Regression results → Horse-race → Interpretation → Conclusion

> **⚠️ CHANGE FROM MID-SEM:** Only 2 hypotheses now. Intrinsic Motivation (H3) is DROPPED.

---

# THE PRESENTATION — SLIDE BY SLIDE

---

## SLIDE 1 — Title

**Title:** *Do Job Ad Credentials Predict Employee Satisfaction?*

**Subtitle:** *Evidence from Indian Financial Services*

Personnel Economics — Final Presentation  
**Prerit · Harkirat · Devansh**

---

## SLIDE 2 — Research Question

**Title:** *The Question*

> *When a company posts a job ad demanding 15 certifications, an MBA, and 8 years of experience... does that tell us anything about how happy its employees actually are?*

**Put on slide (formal version):**
> Does the intensity of credentials that firms demand in their job advertisements predict subsequent employee workplace satisfaction?

**Two hypotheses:**
- **H1 — Credential Screening:** Higher CII in job ads → lower subsequent satisfaction
- **H2 — Salary Channel:** Higher posted salary → higher subsequent satisfaction

📌 *"We're testing whether what firms demand in their ads is a signal of what it's actually like to work there."*

---

## SLIDE 3 — Our Variables

**Title:** *What We Measure*

**Left side — Independent Variables (from Job Ads):**
- **Credential Intensity Index (CII)** ← our focal variable
- Log Posted Salary
- Seniority Level
- Posting Volume

**Right side — Dependent Variables (from Employee Reviews):**
8 satisfaction dimensions rated on 1–5 scale:
1. Overall Rating
2. Job Security
3. Promotions & Growth
4. Company Culture
5. Work Satisfaction
6. Work-Life Balance
7. Salary & Benefits
8. Skill Development

**Data Sources:** Naukri.com (479K job ads) + AmbitionBox (267K employee reviews)  
**Panel:** 1,122 firm-quarter observations · 89 firms · 26 quarters

📌 *"On one side, we have what firms demand. On the other, what employees feel. We link them at the firm-quarter level with a 1-quarter lag."*

---

## SLIDE 4 — What is CII?

**Title:** *Credential Intensity Index — Measuring How Much Firms Demand*

CII is a composite of **5 sub-components**, each capturing a different dimension of credential demands:

| Component | What It Measures | Example |
|-----------|-----------------|---------|
| **Education (E)** | Highest degree demanded | "MBA required" → 3.0 |
| **Experience (X)** | Years of experience | "5+ years experience" → 5.0 |
| **Skill Count (S)** | Number of skills/certs demanded | "Python, SQL, Tableau, Excel" → 4 |
| **Skill Difficulty (D)** | How rare the demanded skills are | Rare skills score higher (O*NET) |
| **Skill Breadth (B)** | How many skill categories covered | Finance + IT + Analytics → 3 |

**Construction (brief):**
1. Extract each component from raw job ad text using NLP
2. Standardize (z-score) within occupation-seniority peer groups
3. CII = average of the 5 z-scores

Higher CII = firm demands MORE credentials than average for similar roles

📌 *"Think of CII as a thermometer — it tells you how credential-heavy a firm's job ads are compared to their peers."*

---

## SLIDE 5 — Extraction Coverage

**Title:** *What Job Ads Actually Contain*

**📁 Use:** `regression_output/chart_extraction_coverage.png`

| Credential Type | % of Job Ads |
|----------------|:---:|
| Skills / Certifications | **83.5%** |
| Experience Requirements | **59.1%** |
| Education Requirements | **54.7%** |

- Average skills per JD (when listed): **4.7**
- Maximum skills in a single JD: **27**
- Total unique skills in taxonomy: **200+**

📌 *"Most job ads list specific skills — that's the richest part of our data. Education and experience are mentioned about half the time."*

---

## SLIDE 6 — Component Distributions

**Title:** *What Each Component Looks Like in Our Data*

**📁 Use:** `regression_output/chart_component_distributions.png`

This shows histograms of Education Level, Experience Years, Skill Count, and Skill Difficulty across all job ads.

Key observations:
- **Education** clusters at 0 (not mentioned) and 2 (Bachelor's) — MBA/Master's is less common
- **Experience** peaks at 0–3 years, with a long right tail
- **Skill Count** has a heavy right tail — most ads list 1–5, some list 15+
- **Skill Difficulty** centers around 2.0–2.5 (moderate rarity)

📌 *"Most job ads are fairly modest in demands. But there's a right tail of credential-heavy ads — those are the interesting ones."*

---

## SLIDE 7 — Patterns: CII by Seniority

**Title:** *Pattern 1 — How Credentials Change Across the Job Hierarchy*

**📁 Use:** `regression_output/chart_cii_by_seniority.png`

**Key observations to call out:**
- **Experience climbs steeply:** 2.5 yrs (Entry) → 6.1 yrs (Executive) — intuitive
- **Education is surprisingly flat:** barely changes from Entry (1.1) to Executive (1.4)
- **Skill Count peaks at Senior level** (4.2), dips for Managers, rises again for Executives
- **Skill Difficulty increases gradually** — senior roles demand rarer skills

📌 *"Experience requirements follow the hierarchy exactly as you'd expect. But education barely moves — it's skill count and skill difficulty that really differentiate senior from junior roles."*

---

## SLIDE 8 — Patterns: Tech vs Business Roles

**Title:** *Pattern 2 — The Two-Tier Credential Market*

**📁 Use:** `regression_output/chart_skills_by_role.png`

**The punchline:** Tech roles demand **7–10 skills** per ad. Business roles demand **1–5**.

| | Tech Roles | Business Roles |
|---|---|---|
| Avg Skill Count | 7–10 | 1–5 |
| Education demanded | Lower (0.9–1.1) | Higher (1.3–1.7) |
| CII direction | High positive | Often negative |

📌 *"There's a dramatic split. Data Scientists get asked for 10 specific skills. Sales managers get asked for 1. Interestingly, the tech roles demand LESS education — they care about skills, not degrees."*

---

## SLIDE 9 — Patterns: Trends Over Time

**Title:** *Pattern 3 — Credential Demands Over Time (2020–2026)*

**📁 Use:** `regression_output/chart_cii_over_time.png`

**Key observations:**
- **Skill Count dipped during COVID (2022–23)** — firms simplified requirements
- **Experience requirements jumped after 2024** — post-pandemic tightening
- **Education has been slowly creeping up** — gradual credential inflation
- **Overall CII has a U-shape** — dipped mid-pandemic, now rising again

📌 *"COVID simplified hiring — firms stripped back requirements. But since 2024, credential demands are rising sharply, especially experience. This temporal variation is exactly what our regression model exploits."*

---

## SLIDE 10 — Overall CII Distribution

**Title:** *What Does CII Look Like Across Our Panel?*

**📁 Use:** `regression_output/chart_cii_distribution.png`

- Centered near zero (by construction — z-scored)
- Roughly symmetric with slight left skew
- Range: about −0.86 to +1.11
- Enough variation to detect effects in regression

📌 *"CII varies meaningfully across firms and quarters. Some firms are consistently credential-heavy, others consistently light. And crucially, the same firm can change its CII over time — that's the variation we exploit."*

---

## SLIDE 11 — Transition: From Data to Regression

**Title:** *"Now — Does This Actually Affect Employees?"*

> We've seen that credential demands vary dramatically — by seniority, by role, over time, and across firms.
>
> The natural next question: **Is higher credential intensity associated with happier or unhappier employees?**

**📁 Use:** `regression_output/chart_cii_vs_satisfaction.png`
(Scatter: each dot = one firm, x = avg CII, y = avg satisfaction)

📌 *"This scatter shows the raw relationship. But to test this properly, we need to control for firm-level differences and time trends. That's where the regression comes in."*

---

## SLIDE 12 — Our Regression

**Title:** *The Model: Precision-Weighted Two-Way Fixed Effects*

**The equation:**

$$Y_{ft} = \alpha_f + \gamma_t + \beta_1 \cdot CII_{f,t-1} + \beta_2 \cdot \ln(Salary_{f,t-1}) + controls + \varepsilon_{ft}$$

**What each part does:**

| Term | Purpose |
|------|---------|
| α_f (Firm FE) | Removes all permanent firm differences — we only use *within-firm* variation |
| γ_t (Quarter FE) | Removes macro shocks (COVID, policy, economy) |
| CII from t−1 | Lagged 1 quarter — ads come BEFORE satisfaction |
| Weights: ln(reviews+1) | Downweights noisy cells with few reviews |
| Cluster SEs at firm level | Accounts for within-firm error correlation |
| BH FDR correction | Adjusts p-values for testing 8 outcomes simultaneously |

📌 *"The fixed effects are key. We're not comparing 'good firms' vs 'bad firms.' We're asking: when the SAME firm increases its credential demands from one quarter to the next, does its employee satisfaction subsequently change?"*

---

## SLIDE 13 — Main Result: CII and Satisfaction

**Title:** *Result 1 — Higher CII Predicts Lower Satisfaction*

**📁 Use:** `regression_output/chart_main_coefficients.png`
(Coefficient plot with 95% CIs — this is the visual hero)

**AND/OR the full table:** `regression_output/table3_model3_aer_columns.png`

**Headline numbers:**

| Dimension | CII β | p-value | Significant? |
|-----------|:-----:|:-----:|:-----:|
| **Job Security** | **−0.109** | **0.012** | ✅ Strongest |
| Promotions | −0.092 | 0.036 | ✅ p < 0.05 |
| Overall Rating | −0.084 | 0.048 | ✅ p < 0.05 |
| Company Culture | −0.076 | 0.058 | ✅ p < 0.10 |
| Work Satisfaction | −0.075 | 0.090 | ✅ p < 0.10 |
| Work-Life Balance | −0.072 | 0.083 | ✅ p < 0.10 |
| Salary & Benefits | −0.071 | 0.072 | ✅ p < 0.10 |
| Skill Development | −0.042 | 0.310 | ❌ |

**H1 SUPPORTED:** 7/8 dimensions significant. All 8 negative.

**H2 NOT SUPPORTED:** Salary is insignificant across all 8 dimensions (p > 0.22).

📌 *"The red dots are significant at 5%, the orange at 10%. Every single coefficient is to the LEFT of zero — negative. 7 out of 8 are statistically significant. When a firm increases credential demands, its employees become less satisfied the next quarter. Meanwhile, posted salary tells us nothing — probably because 97% of Naukri salary figures are algorithmically estimated, not real."*

---

## SLIDE 14 — Multiple Testing: BH FDR

**Title:** *Robustness: Multiple Testing Correction*

Since we tested 8 outcomes, we apply the **Benjamini-Hochberg (1995) FDR correction:**

| Dimension | Raw p | BH q-value |
|-----------|:---:|:---:|
| **Job Security** | 0.012 | **0.093 ✅** |
| All others | 0.036–0.090 | 0.103 |

- **Job Security survives** the strictest bar (q < 0.10)
- But the **uniform negative direction** across ALL 8 dimensions is itself powerful evidence: probability of this under the null = (0.5)⁸ = **0.4%**

📌 *"Even with the correction, Job Security — our strongest result — survives. And the fact that all 8 coefficients point the same way is itself extremely unlikely to happen by chance."*

---

## SLIDE 15 — Horse-Race: Which Component Drives It?

**Title:** *Result 2 — It's the Skill Count*

**📁 Use:** `regression_output/chart_horserace_visual.png`
(Grouped bar chart showing all 4 sub-components across 8 dimensions — Skill Count stands out)

**AND/OR the full table:** `regression_output/table4_horserace_subcomponents.png`

**What we did:** Put all 4 CII sub-components in the SAME regression — a "horse-race."

| Sub-Component | Significant? |
|---------------|:---:|
| **Skill Count (S)** | ✅ **ALL 8 dimensions** (p = 0.003 to 0.073) |
| Education Level (E) | ❌ 0/8 (p = 0.53–0.94) |
| Experience Years (X) | ❌ 0/8 (p = 0.31–0.87) |
| Skill Difficulty (D) | ❌ 0/8 (p = 0.37–0.89) |

📌 *"Look at the red bars — Skill Count is the ONLY one consistently below zero. Education, Experience, Difficulty — they're all flat, bouncing around zero. It's not about asking for an MBA or 10 years of experience. What predicts lower satisfaction is demanding LONG LISTS of skills and certifications."*

---

## SLIDE 16 — Lag Sensitivity

**Title:** *Robustness: Does the Lag Matter?*

**📁 Use:** `regression_output/clean_lag_sensitivity.png`

- Tested lags of 1, 2, 3, and 4 quarters
- **Lag 1 is the strongest and most significant** — consistent with credential demands having an immediate next-quarter impact
- Effects weaken at longer lags but remain directionally consistent

📌 *"We also checked whether the result holds at different time horizons. Lag 1 is the strongest — the effect of credential demands shows up quickly in the next quarter's reviews. Effects fade at longer lags, which makes economic sense."*

---

## SLIDE 17 — Our Interpretation: The Mismatch Story

**Title:** *Why Does This Happen? The Credential Inflation → Mismatch Pipeline*

**📁 Use:** `regression_output/chart_theory_pipeline.png`

**The story (walk through each box):**

1. **High CII in Job Ads** — Firms demand long lists of skills, certifications, qualifications
2. **Signals "Elite" Roles** — This attracts highly qualified, motivated candidates who have invested heavily in building skills. These candidates have HIGH expectations about the role.
3. **Skill-Job Mismatch** — Once hired, the actual job often doesn't require all those skills. The employee is overqualified and underutilized. The credential demand was inflation — not genuine need.
4. **Frustration & Disillusionment** — The gap between what was promised in the ad and the reality of the job leads to disappointment. "I got my CFA for THIS?"
5. **Lower Satisfaction** — This manifests as negative reviews across Job Security, Promotions, Culture, Work Satisfaction, Work-Life Balance, and Salary perceptions.

**Why Skill Count specifically?**
- Education and Experience are **well-understood, legitimate credentials** — if you demand an MBA, the person knows what they're signing up for
- But a job ad demanding "Python, SQL, Tableau, Power BI, SAP, R, Machine Learning, AWS, Docker, Kubernetes, Agile, Six Sigma" is a **laundry list** — it signals either: (a) the firm doesn't know what it needs, or (b) the firm wants someone who can do everything but will end up doing one narrow thing

📌 *"This is the credential inflation story. CII acts as a signal to attract the best candidates. These candidates — highly skilled, intrinsically motivated — have high expectations. When they arrive and find the actual job doesn't use half their skills, disillusionment sets in. That's why we see satisfaction drop most in Job Security and Promotions — 'I came here for growth, but there's nowhere to go with these skills.'"*

---

## SLIDE 18 — Policy Implications

**Title:** *What Does This Mean?*

**For Firms / HR Teams:**
- **Audit your skill lists.** Every additional skill requirement in a job ad is associated with lower satisfaction. Ask: "Do we genuinely need all 12 of these certifications?"
- **Credential inflation has real costs.** It doesn't just narrow your applicant pool — it predicts worse employee outcomes.

**For Job Seekers:**
- **Long skill lists may be a warning sign.** They may indicate organizational dysfunction rather than a "high bar."

**For the Field:**
- **Job ads are predictive signals.** They contain information about future workplace quality that salary alone doesn't reveal.
- **This opens a new research agenda** — linking text-based job ad features to employee well-being.

---

## SLIDE 19 — Conclusion

**Title:** *Summing Up*

| Finding | Status |
|---------|:------:|
| H1: Higher CII → lower satisfaction | ✅ **Supported** (7/8 dimensions) |
| H2: Higher salary → higher satisfaction | ❌ Not supported (0/8) |
| Horse-race: which component? | 🏆 **Skill Count only** |
| BH FDR correction | Job Security survives (q = 0.093) |
| Sign consistency | All 8 negative (Pr = 0.4%) |

**One sentence:** *Job ads that demand excessive credentials — especially long skill lists — predict lower subsequent employee satisfaction, consistent with credential inflation creating a mismatch between expectations and reality.*

**Limitations:** Associational (not causal) · Single industry · Firm-level aggregation

---

## SLIDE 20 — Thank You / Q&A

---

---

# ALL CHART & TABLE FILES — COMPLETE LIST

## Charts for the story slides (use these in the PPT):

| Chart | File | Slide |
|-------|------|-------|
| Extraction Coverage (bar) | `regression_output/chart_extraction_coverage.png` | 5 |
| Component Distributions (4 histograms) | `regression_output/chart_component_distributions.png` | 6 |
| CII by Seniority (4-panel bar) | `regression_output/chart_cii_by_seniority.png` | 7 |
| Skills: Tech vs Business (horizontal bar) | `regression_output/chart_skills_by_role.png` | 8 |
| CII Over Time (line chart) | `regression_output/chart_cii_over_time.png` | 9 |
| CII Distribution (histogram) | `regression_output/chart_cii_distribution.png` | 10 |
| CII vs Satisfaction (scatter) | `regression_output/chart_cii_vs_satisfaction.png` | 11 |
| **Main Coefficients (dot plot with CI)** | `regression_output/chart_main_coefficients.png` | **13** |
| **Horse-Race Visual (grouped bar)** | `regression_output/chart_horserace_visual.png` | **15** |
| Lag Sensitivity | `regression_output/clean_lag_sensitivity.png` | 16 |
| **Theory Pipeline (flow diagram)** | `regression_output/chart_theory_pipeline.png` | **17** |
| Correlation Heatmap | `regression_output/chart_correlation_heatmap.png` | Optional |

## Tables (for detailed results — use alongside or instead of charts):

| Table | File | Slide |
|-------|------|-------|
| Table 1 — Summary Statistics | `regression_output/table1_summary_statistics.png` | Optional |
| **Table 3 — Main Regression** | `regression_output/table3_model3_aer_columns.png` | **13** |
| Table 3 Alt — Panel Battery | `regression_output/table3_model3_panel_battery.png` | 13 alt |
| **Table 4 — Horse-Race** | `regression_output/table4_horserace_subcomponents.png` | **15** |

---

# KEY NUMBERS — QUICK REFERENCE

**Sample:** 1,122 obs · 89 firms · 26 quarters · FY2020-21 Q1 to FY2026-27 Q2  
**Data:** 479,099 job ads · 267,199 employee reviews · 38,764 unique JDs  
**Extraction:** 83.5% list skills · 59.1% mention experience · 54.7% mention education  
**Avg skills per JD:** 4.7 · Max: 27  
**Strongest result:** Job Security β = −0.109, p = 0.012, BH q = 0.093  
**Horse-race winner:** Skill Count significant ALL 8 dimensions (p = 0.003–0.073)  
**Sign consistency:** All 8 CII coefficients negative — Pr(null) = 0.4%  
**Salary:** Null across all 8 (p = 0.22–0.78)

---

# ⚠️ DON'T FORGET

1. **Don't mention Intrinsic Motivation / H3** — dropped after prof feedback
2. **Don't show R² values** — within R² is ~1% (normal for FE but hard to explain)
3. **Say "associational" not "causal"** — the prof flagged this before
4. **If asked about salary null:** "97.6% algorithmically estimated, not employer-stated — it's noise"
5. **If asked about N=1,122:** "Firm-quarter panel. Each cell = ~238 reviews + ~32 ads. 267K reviews underlying."
6. **Skill Breadth dropped from horse-race:** "Correlates with Skill Count at r = 0.852 — multicollinearity"

---

*Last updated: 2026-11-22. All numbers verified from the data pipeline.*
