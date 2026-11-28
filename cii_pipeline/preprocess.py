"""
Phase 0: Data preprocessing — clean HTML, deduplicate, create stratified sample.
Fast, chunk-aware implementation: samples candidates first, then cleans HTML.
"""
import re
import html
import pandas as pd
import numpy as np
from pathlib import Path

from .config import (
    RAW_DATA_FILE, SAMPLE_FILE, OUTPUT_DIR,
    SAMPLE_SIZE, MIN_YEAR, MIN_DESC_LENGTH
)


def clean_html(text: str) -> str:
    """Strip HTML tags and entities from JD text."""
    if not isinstance(text, str):
        return ""
    text = html.unescape(text)                 # &amp; → &, &lt; → <
    text = re.sub(r'<br\s*/?>', '\n', text)    # <br/> → newline (preserve structure)
    text = re.sub(r'<[^>]+>', ' ', text)       # all other tags → space
    text = re.sub(r'[ \t]+', ' ', text)        # collapse horizontal whitespace
    text = re.sub(r'\n\s*\n+', '\n\n', text)   # collapse multiple newlines
    return text.strip()


def create_sample(force=False):
    """
    Load raw data, filter, sample candidate pool, clean HTML, and finalize stratified sample.
    Saves to SAMPLE_FILE.
    """
    if SAMPLE_FILE.exists() and not force:
        print(f"Sample file already exists: {SAMPLE_FILE}")
        print(f"Use force=True to recreate.")
        return pd.read_csv(SAMPLE_FILE)
    
    print("=" * 60)
    print("PHASE 0: Creating stratified sample (Fast Chunked Sampling)")
    print("=" * 60)
    
    cols_needed = [
        'year', 'post_date', 'remote_type', 'seniority',
        'role_k50', 'mapped_role', 'onet_title', 'onet_code',
        'title_raw', 'salary', 'salary_predicted',
        'company', 'state', 'metro_area', 'city',
        'rc_id', 'job_id', 'description'
    ]
    
    # We want ~25k final rows. To ensure robust stratification across year × seniority × role,
    # we take a candidate pool of ~60,000 rows uniformly sampled across the stream (2% rate).
    sample_rate = 0.025
    candidate_chunks = []
    
    print(f"Scanning {RAW_DATA_FILE} in chunks...")
    for chunk in pd.read_csv(
        RAW_DATA_FILE,
        usecols=cols_needed,
        chunksize=250_000,
        dtype={'salary_predicted': str}
    ):
        # Basic filtering
        mask = (chunk['year'] >= MIN_YEAR) & chunk['description'].notna() & chunk['seniority'].notna()
        chunk_valid = chunk[mask]
        
        # Draw uniform candidate sample from this chunk
        n_candidates = max(1, int(len(chunk_valid) * sample_rate))
        sampled = chunk_valid.sample(n=min(len(chunk_valid), n_candidates), random_state=42)
        candidate_chunks.append(sampled)
        print(f"  Sampled {len(sampled):,} candidates from chunk of {len(chunk):,} rows")
    
    df = pd.concat(candidate_chunks, ignore_index=True)
    print(f"\nTotal candidate pool collected: {len(df):,}")
    
    # Clean HTML only on candidate pool
    print("Cleaning HTML from candidate descriptions...")
    df['description_clean'] = df['description'].apply(clean_html)
    df['desc_len'] = df['description_clean'].str.len()
    
    # Filter short descriptions
    before = len(df)
    df = df[df['desc_len'] >= MIN_DESC_LENGTH]
    print(f"Dropped {before - len(df):,} rows with description < {MIN_DESC_LENGTH} chars")
    
    # Deduplicate
    df['dedup_key'] = (
        df['company'].fillna('').str.lower() + '|' +
        df['title_raw'].fillna('').str.lower().str[:50] + '|' +
        df['description_clean'].str[:150]
    )
    before = len(df)
    df = df.sort_values('post_date').drop_duplicates(subset='dedup_key', keep='first')
    print(f"Dropped {before - len(df):,} duplicate rows, leaving {len(df):,}")
    df = df.drop(columns=['dedup_key'])
    
    # Stratified balance across Year × Seniority
    print(f"\nFinalizing stratified sample of {SAMPLE_SIZE:,}...")
    top_roles = df['mapped_role'].value_counts().head(50).index.tolist()
    df['role_group'] = df['mapped_role'].where(
        df['mapped_role'].isin(top_roles), 'Other'
    )
    df['strat_key'] = (
        df['year'].astype(int).astype(str) + '_' +
        df['seniority'].astype(int).astype(str)
    )
    
    # Sample proportionally or equally across year-seniority cells
    target_per_stratum = max(1, SAMPLE_SIZE // df['strat_key'].nunique())
    sample = df.groupby('strat_key', group_keys=False).apply(
        lambda x: x.sample(n=min(len(x), target_per_stratum), random_state=42),
        include_groups=True
    )
    
    if len(sample) < SAMPLE_SIZE:
        remaining_ids = set(df.index) - set(sample.index)
        extra = df.loc[list(remaining_ids)].sample(
            n=min(SAMPLE_SIZE - len(sample), len(remaining_ids)),
            random_state=42
        )
        sample = pd.concat([sample, extra])
    elif len(sample) > SAMPLE_SIZE:
        sample = sample.sample(n=SAMPLE_SIZE, random_state=42)
        
    sample['quarter'] = pd.to_datetime(sample['post_date']).dt.to_period('Q').astype(str)
    sample = sample.drop(columns=['description', 'role_group', 'strat_key'])
    
    sample.to_csv(SAMPLE_FILE, index=False)
    print(f"\n✅ Sample saved: {SAMPLE_FILE}")
    print(f"   Rows: {len(sample):,}")
    print(f"   Years: {sorted(sample['year'].unique())}")
    print(f"   Seniority distribution:\n{sample['seniority'].value_counts().sort_index()}")
    print(f"   Unique companies: {sample['company'].nunique():,}")
    print(f"   Unique roles: {sample['mapped_role'].nunique():,}")
    print(f"   Median desc length: {sample['desc_len'].median():,.0f} chars")
    
    return sample


if __name__ == "__main__":
    create_sample(force=True)
