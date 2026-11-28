"""
Configuration and constants for the CII pipeline.
"""
import os
from pathlib import Path

# ── Paths ────────────────────────────────────────────────────────────────
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR
PIPELINE_DIR = PROJECT_DIR / "cii_pipeline"
OUTPUT_DIR = PROJECT_DIR / "cii_output"
CHARTS_DIR = OUTPUT_DIR / "charts"
CHECKPOINTS_DIR = OUTPUT_DIR / "checkpoints"

# Create output directories
OUTPUT_DIR.mkdir(exist_ok=True)
CHARTS_DIR.mkdir(exist_ok=True)
CHECKPOINTS_DIR.mkdir(exist_ok=True)

# ── Data Files ───────────────────────────────────────────────────────────
RAW_DATA_FILE = DATA_DIR / "india_financial_services.csv"
COMPANY_REF_FILE = DATA_DIR / "financial_company_reference.csv"
SAMPLE_FILE = OUTPUT_DIR / "sample_25k.csv"
EXTRACTED_FILE = OUTPUT_DIR / "extracted_features.csv"
CII_JOB_FILE = OUTPUT_DIR / "cii_job_level.csv"
CII_FIRM_QUARTER_FILE = OUTPUT_DIR / "cii_firm_quarter.csv"

# ── Sampling ─────────────────────────────────────────────────────────────
SAMPLE_SIZE = 25_000
MIN_YEAR = 2020
MIN_DESC_LENGTH = 100  # chars after cleaning

# ── LLM ──────────────────────────────────────────────────────────────────
LLM_MODEL = "models/gemini-3.5-flash-lite"
LLM_TEMPERATURE = 0.0
LLM_BATCH_SIZE = 20      # concurrent requests
LLM_CHECKPOINT_EVERY = 500
LLM_MAX_RETRIES = 3
LLM_RETRY_DELAY = 2      # seconds

# ── CII Components ───────────────────────────────────────────────────────
# Education scoring rubric
EDUCATION_SCORES = {
    "none": 0,
    "high_school": 1,
    "diploma": 1,
    "bachelor": 2,
    "master": 3,
    "mba": 3,
    "professional_cert": 3.5,  # CA, CFA, CPA, FRM
    "phd": 4,
}

# Skill difficulty levels (1-5)
DIFFICULTY_LEVELS = {
    1: "Basic",
    2: "Intermediate",
    3: "Specialist",
    4: "Advanced",
    5: "Expert",
}

# Skill domain categories for Breadth
SKILL_CATEGORIES = [
    "Technical/Programming",
    "Financial Domain",
    "Analytical/Quantitative",
    "Communication/Soft Skills",
    "Regulatory/Compliance",
    "Management/Leadership",
    "Operations",
]

# ── Z-score settings ─────────────────────────────────────────────────────
MIN_GROUP_SIZE = 10       # fallback to mapped_role if onet group < this
WINSORIZE_LIMIT = 3.0     # clip z-scores at ±3

# ── Required vs Preferred weighting ─────────────────────────────────────
PREFERRED_WEIGHT = 0.5    # preferred counts half as much as required

