"""
Phase 1b: Post-processing — compute D (Skill Difficulty) and B (Skill Breadth)
from LLM-extracted skill lists using the taxonomy.
"""
import json
import pandas as pd
import numpy as np

from .config import PREFERRED_WEIGHT
from .taxonomy import (
    SKILL_DIFFICULTY_MAP, SKILL_CATEGORY_MAP,
    fuzzy_lookup, get_skill_difficulty, get_skill_category
)


def _parse_skills(skills_str):
    """Parse JSON string of skills list back to Python list."""
    if isinstance(skills_str, list):
        return skills_str
    if not isinstance(skills_str, str) or skills_str in ('', '[]', 'nan'):
        return []
    try:
        return json.loads(skills_str)
    except (json.JSONDecodeError, TypeError):
        return []


def compute_raw_features(extracted_df: pd.DataFrame) -> pd.DataFrame:
    """
    From LLM extraction output, compute the 5 raw CII component scores:
      E = education_required + 0.5 * education_preferred
      S = len(skills_required) + 0.5 * len(skills_preferred)
      D = mean difficulty of required skills
      B = count of distinct skill categories in required skills
      X = experience_required + 0.5 * experience_preferred
    
    Returns DataFrame with columns: job_id, E_raw, S_raw, D_raw, B_raw, X_raw
    """
    print("=" * 60)
    print("POST-PROCESSING: Computing raw CII components")
    print("=" * 60)
    
    df = extracted_df.copy()
    
    # Parse skill lists
    df['skills_req_list'] = df['skills_required'].apply(_parse_skills)
    df['skills_pref_list'] = df['skills_preferred'].apply(_parse_skills)
    
    # ── E: Education ────────────────────────────────────────────────
    df['E_raw'] = (
        df['education_required'].fillna(0).astype(float) +
        PREFERRED_WEIGHT * df['education_preferred'].fillna(0).astype(float)
    )
    
    # ── S: Skill Intensity ──────────────────────────────────────────
    df['n_skills_req'] = df['skills_req_list'].apply(len)
    df['n_skills_pref'] = df['skills_pref_list'].apply(len)
    df['S_raw'] = df['n_skills_req'] + PREFERRED_WEIGHT * df['n_skills_pref']
    
    # ── D: Skill Difficulty ─────────────────────────────────────────
    def calc_difficulty(skills_list):
        if not skills_list:
            return np.nan
        difficulties = []
        for skill in skills_list:
            # Try exact match first, then fuzzy
            d = get_skill_difficulty(skill)
            if d is None:
                d_fuzzy = fuzzy_lookup(skill, SKILL_DIFFICULTY_MAP)
                d = d_fuzzy if isinstance(d_fuzzy, (int, float)) else None
            if d is not None:
                difficulties.append(d)
        
        if not difficulties:
            return np.nan  # no known skills — will be imputed later
        return np.mean(difficulties)
    
    df['D_raw'] = df['skills_req_list'].apply(calc_difficulty)
    
    # Track coverage
    d_coverage = df['D_raw'].notna().sum() / len(df) * 100
    print(f"  Skill Difficulty coverage: {d_coverage:.1f}% of JDs had at least one known skill")
    
    # ── B: Skill Breadth ────────────────────────────────────────────
    def calc_breadth(skills_list):
        if not skills_list:
            return 0
        categories = set()
        for skill in skills_list:
            cat = get_skill_category(skill)
            if cat is None:
                cat_fuzzy = fuzzy_lookup(skill, SKILL_CATEGORY_MAP)
                cat = cat_fuzzy if isinstance(cat_fuzzy, str) else None
            if cat is not None:
                categories.add(cat)
        return len(categories)
    
    df['B_raw'] = df['skills_req_list'].apply(calc_breadth)
    
    # ── X: Experience ───────────────────────────────────────────────
    df['X_raw'] = (
        df['experience_required_years'].fillna(0).astype(float) +
        PREFERRED_WEIGHT * df['experience_preferred_years'].fillna(0).astype(float)
    )
    
    # ── Summary ─────────────────────────────────────────────────────
    print("\n  Raw feature summary:")
    for col in ['E_raw', 'S_raw', 'D_raw', 'B_raw', 'X_raw']:
        vals = df[col].dropna()
        print(f"    {col}: mean={vals.mean():.2f}, std={vals.std():.2f}, "
              f"min={vals.min():.1f}, max={vals.max():.1f}, "
              f"non-null={len(vals):,}/{len(df):,}")
    
    return df

