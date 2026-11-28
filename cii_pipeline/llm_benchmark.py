"""
LLM Benchmark & Validation Module.
Runs multi-key Gemini extraction on a test set (e.g. 200 JDs)
and calculates alignment/correlation against the fast extractor.
Generates '10_llm_validation_alignment.png'.
"""
import time
import json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from .config import SAMPLE_FILE, CHARTS_DIR, OUTPUT_DIR
from .extractors import setup_gemini, extract_single_jd
from .fast_extractor import extract_features_from_text


def run_llm_benchmark(n_samples: int = 150):
    print("=" * 60)
    print(f"RUNNING MULTI-KEY LLM BENCHMARK ON {n_samples} JDs")
    print("=" * 60)
    
    df = pd.read_csv(SAMPLE_FILE)
    # Take stratified subsample across seniorities
    sample = df.groupby('seniority', group_keys=False).apply(
        lambda x: x.sample(n=min(len(x), max(1, n_samples // df['seniority'].nunique())), random_state=42),
        include_groups=True
    ).head(n_samples)
    
    key_pool = setup_gemini()
    
    print(f"Processing {len(sample)} JDs using 3-key load balancer...")
    start_time = time.time()
    
    records = []
    
    def process_row(row):
        job_id = row['job_id']
        text = row['description_clean']
        
        # 1. LLM Extraction
        llm_res = extract_single_jd(key_pool, text, job_id)
        
        # 2. Fast Extractor
        fast_res = extract_features_from_text(text)
        
        # Parse LLM raw scores
        e_llm = float(llm_res.get('education_required', 0)) + 0.5 * float(llm_res.get('education_preferred', 0))
        x_llm = float(llm_res.get('experience_required_years', 0)) + 0.5 * float(llm_res.get('experience_preferred_years', 0))
        s_llm = len(llm_res.get('skills_required', [])) + 0.5 * len(llm_res.get('skills_preferred', []))
        
        return {
            'job_id': job_id,
            'title': row['title_raw'],
            'seniority': row['seniority'],
            'E_fast': fast_res['E_raw'],
            'E_llm': e_llm,
            'X_fast': fast_res['X_raw'],
            'X_llm': x_llm,
            'S_fast': fast_res['S_raw'],
            'S_llm': s_llm,
            'skills_llm': json.dumps(llm_res.get('skills_required', [])),
            'skills_fast': json.dumps(fast_res['skills_required'])
        }

    # Parallel execution across workers matching key throughput
    max_workers = 6
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(process_row, row): row['job_id'] for _, row in sample.iterrows()}
        completed = 0
        for f in as_completed(futures):
            completed += 1
            try:
                records.append(f.result())
            except Exception as e:
                print(f"  Error on job {futures[f]}: {e}")
            if completed % 25 == 0 or completed == len(sample):
                elapsed = time.time() - start_time
                print(f"  Completed {completed}/{len(sample)} in {elapsed:.1f}s ({completed/elapsed:.1f} JDs/sec)")

    bench_df = pd.DataFrame(records)
    bench_csv = OUTPUT_DIR / "llm_benchmark_results.csv"
    bench_df.to_csv(bench_csv, index=False)
    print(f"\n✅ Benchmark results saved to {bench_csv}")

    # Compute correlations
    r_edu = bench_df[['E_fast', 'E_llm']].corr().iloc[0, 1]
    r_exp = bench_df[['X_fast', 'X_llm']].corr().iloc[0, 1]
    r_skl = bench_df[['S_fast', 'S_llm']].corr().iloc[0, 1]

    print("\n--- Alignment Metrics (Fast vs. Multi-Key Gemini LLM) ---")
    print(f"  Education (E) Correlation:  r = {r_edu:.3f}")
    print(f"  Experience (X) Correlation: r = {r_exp:.3f}")
    print(f"  Skill Count (S) Correlation: r = {r_skl:.3f}")

    # Plot Comparison Figure
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    # Education
    axes[0].scatter(bench_df['E_fast'], bench_df['E_llm'], color='#3366CC', alpha=0.6, s=35)
    axes[0].plot([0, 5], [0, 5], 'r--', label='Ideal 1:1')
    axes[0].set_title(f'Education Alignment (r = {r_edu:.3f})')
    axes[0].set_xlabel('Fast Rule-Based Score')
    axes[0].set_ylabel('Gemini LLM Score')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    # Experience
    axes[1].scatter(bench_df['X_fast'], bench_df['X_llm'], color='#109618', alpha=0.6, s=35)
    lim = max(bench_df['X_fast'].max(), bench_df['X_llm'].max()) + 1
    axes[1].plot([0, lim], [0, lim], 'r--', label='Ideal 1:1')
    axes[1].set_title(f'Experience Alignment (r = {r_exp:.3f})')
    axes[1].set_xlabel('Fast Rule-Based Score (Years)')
    axes[1].set_ylabel('Gemini LLM Score (Years)')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    # Skills
    axes[2].scatter(bench_df['S_fast'], bench_df['S_llm'], color='#FF9900', alpha=0.6, s=35)
    lim_s = max(bench_df['S_fast'].max(), bench_df['S_llm'].max()) + 1
    axes[2].plot([0, lim_s], [0, lim_s], 'r--', label='Ideal 1:1')
    axes[2].set_title(f'Skill Intensity Alignment (r = {r_skl:.3f})')
    axes[2].set_xlabel('Fast Taxonomy Matches')
    axes[2].set_ylabel('Gemini Extracted Skills')
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)

    fig.suptitle('LLM Validation Benchmark: Deterministic vs. Gemini 3.5 Flash-Lite (3-Key Pool)', fontsize=15, fontweight='bold')
    plt.tight_layout()
    chart_path = CHARTS_DIR / "10_llm_validation_alignment.png"
    plt.savefig(chart_path)
    plt.close()
    print(f"  ✓ Chart saved: {chart_path}")
    
    # Mirror to artifacts
    import shutil
    artifact_charts = Path("/Users/harkiratsingh/.gemini/antigravity/brain/e06d356d-8cda-4f5e-8afc-3bd00f78fa06/charts")
    if artifact_charts.exists():
        shutil.copy(chart_path, artifact_charts / "10_llm_validation_alignment.png")

    return bench_df


if __name__ == "__main__":
    run_llm_benchmark(150)

