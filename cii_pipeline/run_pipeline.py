"""
CII Pipeline — Main Entry Point

Runs all phases sequentially:
  Phase 0: Preprocess + sample
  Phase 1: LLM feature extraction
  Phase 1b: Post-process (compute D, B from skills)
  Phase 2: Z-score standardization
  Phase 3: Job-level CII
  Phase 4: Firm-quarter aggregation
  Phase 5: EDA charts

Usage:
  # Run everything:
  python -m cii_pipeline.run_pipeline

  # Run specific phases:
  python -m cii_pipeline.run_pipeline --phase 0     # just sample
  python -m cii_pipeline.run_pipeline --phase 1     # just extraction
  python -m cii_pipeline.run_pipeline --phase 2-5   # post-extraction only

  # Force recompute (ignore existing outputs):
  python -m cii_pipeline.run_pipeline --force
"""
import sys
import argparse
import time

from .config import SAMPLE_FILE, EXTRACTED_FILE, CII_JOB_FILE


def run_phase_0(force=False):
    """Phase 0: Preprocess and create stratified sample."""
    from .preprocess import create_sample
    return create_sample(force=force)


def run_phase_1(sample_df=None, force=False):
    """Phase 1: LLM + Regex feature extraction."""
    from .extractors import run_extraction
    return run_extraction(sample_df=sample_df, force=force)


def run_phase_1b(extracted_df):
    """Phase 1b: Compute raw D, B from extracted skills."""
    from .postprocess import compute_raw_features
    return compute_raw_features(extracted_df)


def run_phase_2(df):
    """Phase 2: Within-role Z-score standardization."""
    from .standardize import standardize_within_role
    return standardize_within_role(df)


def run_phase_3(df):
    """Phase 3: Compute job-level CII."""
    from .standardize import compute_cii
    return compute_cii(df)


def run_phase_4(df):
    """Phase 4: Firm-quarter aggregation."""
    from .aggregate import aggregate_to_firm_quarter
    return aggregate_to_firm_quarter(df)


def run_phase_5(df):
    """Phase 5: Generate all EDA charts."""
    from .eda import generate_all_charts
    generate_all_charts(df)


def run_all(force=False):
    """Run the complete CII pipeline."""
    print("╔" + "═" * 58 + "╗")
    print("║   CII PIPELINE — Credential Intensity Index Builder     ║")
    print("║   Quantifying Motivation | Personnel Economics          ║")
    print("╚" + "═" * 58 + "╝")
    print()
    
    total_start = time.time()
    
    # Phase 0
    print("\n" + "▶" * 20 + " PHASE 0 " + "◀" * 20)
    sample_df = run_phase_0(force=force)
    
    # Phase 1
    print("\n" + "▶" * 20 + " PHASE 1 " + "◀" * 20)
    extracted_df = run_phase_1(sample_df=sample_df, force=force)
    
    # Phase 1b
    print("\n" + "▶" * 20 + " PHASE 1b " + "◀" * 19)
    df = run_phase_1b(extracted_df)
    
    # Merge back sample metadata
    import pandas as pd
    if SAMPLE_FILE.exists():
        meta = pd.read_csv(SAMPLE_FILE)
        meta_cols = [c for c in meta.columns if c not in df.columns or c == 'job_id']
        df = df.merge(meta[meta_cols], on='job_id', how='left')
    
    # Phase 2
    print("\n" + "▶" * 20 + " PHASE 2 " + "◀" * 20)
    df = run_phase_2(df)
    
    # Phase 3
    print("\n" + "▶" * 20 + " PHASE 3 " + "◀" * 20)
    df = run_phase_3(df)
    
    # Phase 4
    print("\n" + "▶" * 20 + " PHASE 4 " + "◀" * 20)
    fq = run_phase_4(df)
    
    # Phase 5
    print("\n" + "▶" * 20 + " PHASE 5 " + "◀" * 20)
    run_phase_5(df)
    
    total_elapsed = time.time() - total_start
    print("\n" + "=" * 60)
    print(f"🎉 PIPELINE COMPLETE in {total_elapsed/60:.1f} minutes")
    print("=" * 60)
    
    return df, fq


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='CII Pipeline')
    parser.add_argument('--force', action='store_true', help='Force recompute all phases')
    parser.add_argument('--phase', type=str, default='all', help='Phase to run (0, 1, 2-5, all)')
    args = parser.parse_args()
    
    if args.phase == 'all':
        run_all(force=args.force)
    elif args.phase == '0':
        run_phase_0(force=args.force)
    elif args.phase == '1':
        run_phase_1(force=args.force)
    elif args.phase in ('2-5', '2'):
        import pandas as pd
        df = pd.read_csv(EXTRACTED_FILE)
        if 'E_raw' not in df.columns:
            from .postprocess import compute_raw_features
            df = compute_raw_features(df)
        meta = pd.read_csv(SAMPLE_FILE)
        meta_cols = [c for c in meta.columns if c not in df.columns or c == 'job_id']
        df = df.merge(meta[meta_cols], on='job_id', how='left')
        df = run_phase_2(df)
        df = run_phase_3(df)
        run_phase_4(df)
        run_phase_5(df)
    else:
        print(f"Unknown phase: {args.phase}")
        sys.exit(1)

