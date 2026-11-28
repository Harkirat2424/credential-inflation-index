# Do Job Ad Credentials Predict Employee Satisfaction? Evidence from Indian Financial Services

**Authors:** Prerit, Harkirat Singh, Devansh  
**Affiliation:** Plaksha University  
**Course:** Personnel Economics  

---

## Abstract

We construct a novel **Credential Intensity Index (CII)** from 38,764 job postings across 89 BSE-listed Indian financial services firms (2020–2026) and test whether intensive hiring requirements predict lower employee satisfaction. Using a two-way fixed effects (TWFE) panel regression on 1,122 firm-quarter observations matched with 267,199 employee reviews from AmbitionBox, we find that a **1 standard deviation increase in CII is associated with a statistically significant 0.08–0.11 point decline in job security and overall satisfaction ratings** (on a 1–5 scale). A horse-race decomposition reveals that **Skill Count**—not education, experience, or skill difficulty—is the dominant driver. The effect persists at a one-quarter lag but vanishes by two quarters, suggesting firms partially self-correct their credential demands.

---

## Repository Structure

```
├── cii_pipeline/              # Core CII computation package
│   ├── __init__.py
│   ├── config.py              # Paths, constants, hyperparameters
│   ├── preprocess.py          # Data cleaning and sampling
│   ├── fast_extractor.py      # Regex-based feature extraction (E, S, D, B, X)
│   ├── taxonomy.py            # Hand-coded skill difficulty & category maps
│   ├── postprocess.py         # D_raw and B_raw computation from LLM output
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

## Methodology

### 1. Credential Intensity Index (CII)

Each job posting is decomposed into five credential dimensions:

| Component | Symbol | Measurement |
|-----------|--------|-------------|
| **Education** | E | Degree hierarchy score (1–4) via regex |
| **Skill Count** | S | Number of distinct skills matched from 121-skill taxonomy |
| **Skill Difficulty** | D | Mean difficulty (1–5 scale) of required skills |
| **Skill Breadth** | B | Count of distinct domain categories (out of 7) |
| **Experience** | X | Years of experience required via regex |

Each component is z-scored within O\*NET occupation groups to ensure apples-to-apples comparisons:

$$\text{CII}_j = \frac{1}{5}\sum_{k \in \{E, S, D, B, X\}} \frac{X_{k,j} - \bar{X}_{k,\text{onet}}}{\sigma_{k,\text{onet}}}$$

### 2. Econometric Specification

Two-way fixed effects panel regression:

$$Y_{f,t} = \beta \cdot \overline{\text{CII}}_{f,t} + \alpha_f + \gamma_t + \varepsilon_{f,t}$$

- $\alpha_f$: Firm fixed effects (89 firms)
- $\gamma_t$: Quarter fixed effects (26 quarters)
- $Y_{f,t}$: Mean employee satisfaction rating across 8 dimensions
- Precision-weighted by $\sqrt{N_{f,t}}$ (number of job postings per cell)

### 3. Horse-Race Decomposition

Simultaneous inclusion of all five CII sub-components to identify which credential dimension drives the aggregate result — Skill Count emerges as the dominant predictor (7/8 dimensions significant).

---

## Data Sources

| Dataset | Source | Size | Description |
|---------|--------|------|-------------|
| Job Postings | Revelio Labs | 479,099 raw → 38,764 unique | Indian financial services job ads (2020–2026) |
| Employee Reviews | AmbitionBox | 267,199 reviews | 8-dimension satisfaction ratings (1–5 scale) |
| Firm Universe | BSE India | 123 listed firms → 89 matched | BSE-listed financial services companies |

> **Note:** Raw data files are not included in this repository due to size (>13 GB) and licensing restrictions. Contact the authors for data access.

---

## Key Results

| Finding | Coefficient | p-value |
|---------|-------------|---------|
| CII → Job Security | −0.109 | 0.014 |
| CII → Overall Rating | −0.084 | 0.048 |
| CII → Skill Development | −0.092 | 0.034 |
| Skill Count → Promotions | −0.038 | 0.003 |
| Lag 1 quarter effect | −0.084 | 0.048 |
| Lag 2 quarter effect | −0.002 | 0.981 |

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

