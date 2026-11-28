"""
Phase 1: Feature extraction using Gemini LLM + regex fallbacks.

Single LLM call per JD extracts all 5 CII components simultaneously.
Regex pre-extraction for Education and Experience reduces LLM dependency.
"""
import os
import re
import json
import time
import pandas as pd
import numpy as np
from pathlib import Path

from .config import (
    LLM_MODEL, LLM_TEMPERATURE, LLM_BATCH_SIZE,
    LLM_CHECKPOINT_EVERY, LLM_MAX_RETRIES, LLM_RETRY_DELAY,
    CHECKPOINTS_DIR, OUTPUT_DIR, SAMPLE_FILE, EXTRACTED_FILE
)


# ════════════════════════════════════════════════════════════════════════
# REGEX EXTRACTORS (free, fast — used as primary or validation)
# ════════════════════════════════════════════════════════════════════════

def regex_extract_education(text: str) -> dict:
    """
    Extract education level from JD text using regex.
    Returns {"required": score, "preferred": score, "found": bool}
    """
    text_lower = text.lower()
    
    # Degree patterns ordered by level (highest first for greedy match)
    degree_patterns = [
        (r'\b(ph\.?d|doctor(?:ate|al)?|d\.?phil)\b', 4.0),
        (r'\b(chartered accountant|cfa\b|cpa\b|frm\b|acca\b|cfa charter|\bc\.a\.\b|\bqualified ca\b)', 3.5),
        (r'\b(mba|pgdm|pgdbm|post[- ]?graduate?\s+diploma)\b', 3.0),
        (r'\b(master\'?s?|m\.tech|m\.sc|m\.com|m\.phil|post[- ]?graduate)\b', 3.0),
        (r'\b(bachelor\'?s?|b\.tech|b\.e\.|b\.sc|b\.com|bca\b|graduate|graduation|undergraduate)\b', 2.0),
        (r'\b(diploma|polytechnic|10\+2|hsc|higher secondary|12th|intermediate)\b', 1.0),
    ]
    
    # Context signals
    required_signals = [
        'required', 'must have', 'must possess', 'mandatory',
        'essential', 'minimum', 'should have', 'need to have',
        'is required', 'shall have', 'qualification:'
    ]
    preferred_signals = [
        'preferred', 'desirable', 'nice to have', 'plus',
        'advantage', 'good to have', 'ideal', 'bonus',
        'additionally', 'preferably'
    ]
    
    result = {"required": 0, "preferred": 0, "found": False}
    
    # Split into sentences for context
    sentences = re.split(r'[.\n•●\-\*]', text_lower)
    
    for score_level_patterns in degree_patterns:
        pattern, score = score_level_patterns
        for sentence in sentences:
            if re.search(pattern, sentence):
                # Determine required vs preferred from context
                is_preferred = any(sig in sentence for sig in preferred_signals)
                is_required = any(sig in sentence for sig in required_signals)
                
                if is_preferred and not is_required:
                    result["preferred"] = max(result["preferred"], score)
                else:
                    # Default to required if no context
                    result["required"] = max(result["required"], score)
                result["found"] = True
    
    return result


def regex_extract_experience(text: str) -> dict:
    """
    Extract years of experience from JD text using regex.
    Returns {"required_years": float, "preferred_years": float, "found": bool}
    """
    text_lower = text.lower()
    result = {"required_years": 0, "preferred_years": 0, "found": False}
    
    # Experience patterns
    patterns = [
        # "5+ years", "minimum 5 years", "at least 5 years"
        (r'(?:minimum|at\s+least|min\.?)\s*(\d+)\+?\s*(?:to\s*\d+\s*)?years?', 'required'),
        # "5-8 years of experience" → take lower bound
        (r'(\d+)\s*[-–to]+\s*(\d+)\s*years?\s*(?:of\s+)?(?:relevant\s+|hands[- ]on\s+)?(?:experience|exp\.?\b)', 'range'),
        # "5+ years of experience"
        (r'(\d+)\+?\s*years?\s*(?:of\s+)?(?:relevant\s+|hands[- ]on\s+|progressive\s+)?(?:experience|exp\.?\b)', 'general'),
        # "experience of 5+ years"
        (r'experience\s+of\s+(\d+)\+?\s*(?:to\s+\d+\s+)?years?', 'general'),
        # "5+ yrs"
        (r'(\d+)\+?\s*(?:yrs|yr)\b', 'general'),
    ]
    
    preferred_signals = [
        'preferred', 'desirable', 'nice to have', 'ideally',
        'preferably', 'good to have'
    ]
    
    sentences = re.split(r'[.\n•●\-\*]', text_lower)
    
    for sentence in sentences:
        is_preferred = any(sig in sentence for sig in preferred_signals)
        
        for pattern, ptype in patterns:
            match = re.search(pattern, sentence)
            if match:
                if ptype == 'range':
                    years = float(match.group(1))  # take lower bound
                else:
                    years = float(match.group(1))
                
                # Sanity check: > 50 years is clearly wrong
                if years > 50:
                    continue
                
                if is_preferred:
                    result["preferred_years"] = max(result["preferred_years"], years)
                else:
                    result["required_years"] = max(result["required_years"], years)
                result["found"] = True
    
    return result


# ════════════════════════════════════════════════════════════════════════
# LLM EXTRACTOR
# ════════════════════════════════════════════════════════════════════════

# The single prompt that extracts ALL features from one JD
EXTRACTION_PROMPT = """You are extracting structured information from a job description for a finance industry research project.

Analyze the job description below and extract the following. Return ONLY valid JSON with no additional text.

{
  "education_required": <integer 0-4>,
  "education_preferred": <integer 0-4>,
  "skills_required": [<list of specific, concrete skill names>],
  "skills_preferred": [<list of specific, concrete skill names>],
  "experience_required_years": <number>,
  "experience_preferred_years": <number>
}

Scoring guide for education:
  0 = No formal education mentioned
  1 = High school / Diploma / 10+2
  2 = Bachelor's degree (BA, BSc, BCom, BE, BTech, or equivalent)
  3 = Master's degree / MBA / PGDM / Professional certification (CA, CFA, CPA, FRM)
  4 = PhD / Doctoral degree

Rules:
- For skills: only include concrete, specific skills (tools, technologies, techniques, domain knowledge, certifications). Do NOT include vague traits like "team player", "good communication", "hardworking".
- For experience: extract the number of years. If a range like "5-8 years" is given, use the lower bound as required. If "fresher" or "0 years", use 0.
- If something is not mentioned at all, use 0 (for education/experience) or an empty list (for skills).
- Distinguish between "required" (must have, mandatory, essential) and "preferred" (nice to have, desirable, plus, advantage).

JOB DESCRIPTION:
{jd_text}"""


def _extract_requirements_section(text: str) -> str:
    """
    Extract the most relevant section of a JD for feature extraction.
    Focuses on requirements/qualifications sections to reduce tokens.
    Keeps full text if under 1500 chars.
    """
    if len(text) <= 1500:
        return text
    
    # Try to find explicit requirements/qualifications section
    section_markers = [
        r'(?:requirements?|qualifications?|what you.?ll need|what we.?re looking for|'
        r'who you are|skills?\s*(?:required|needed)|eligibility|criteria|'
        r'must.?have|minimum\s+qualifications?|desired\s+qualifications?|'
        r'key\s+skills?|competenc|prerequisites?)'
    ]
    
    lines = text.split('\n')
    relevant_lines = []
    in_section = False
    
    for line in lines:
        line_lower = line.lower().strip()
        
        # Check if this line starts a relevant section
        if any(re.search(marker, line_lower) for marker in section_markers):
            in_section = True
        
        # Check for keywords in individual lines
        has_keyword = any(kw in line_lower for kw in [
            'degree', 'bachelor', 'master', 'mba', 'phd', 'diploma',
            'experience', 'years', 'certification', 'qualified',
            'python', 'sql', 'excel', 'required', 'preferred',
            'knowledge of', 'proficiency', 'expertise', 'skill',
            'ca ', 'cfa', 'cpa', 'frm', 'education'
        ])
        
        if in_section or has_keyword:
            relevant_lines.append(line)
    
    if relevant_lines:
        extracted = '\n'.join(relevant_lines)
        # If we extracted too little, fall back to last 60% of text
        if len(extracted) < 200:
            cutoff = int(len(text) * 0.4)
            return text[cutoff:]
        return extracted[:3000]  # cap at ~750 tokens
    
    # Fallback: last 60% of text (requirements usually at the end)
    cutoff = int(len(text) * 0.4)
    return text[cutoff:]


import threading
import queue

class GeminiKeyPool:
    """
    Thread-safe Gemini API Key Pool & Load Balancer.
    Rotates requests across multiple API keys, dynamically cooldowns
    any key that encounters 429 rate-limiting, and seamlessly fails over.
    """
    def __init__(self, api_keys: list[str]):
        import google.generativeai as genai
        if not api_keys:
            raise ValueError("No Gemini API keys provided to GeminiKeyPool.")
        
        self.api_keys = api_keys
        self.models = []
        self.cooldowns = [0.0] * len(api_keys)
        self.lock = threading.Lock()
        self.current_idx = 0
        
        # Configure each model instance
        for k in api_keys:
            genai.configure(api_key=k)
            m = genai.GenerativeModel(
                LLM_MODEL,
                generation_config=genai.GenerationConfig(
                    temperature=LLM_TEMPERATURE,
                    response_mime_type="application/json",
                )
            )
            self.models.append(m)
            
        print(f"✅ GeminiKeyPool initialized with {len(self.api_keys)} API keys!")

    def get_next_model(self):
        """Find the next available model that is not on cooldown."""
        with self.lock:
            now = time.time()
            # Try to find a non-cooling key starting from current_idx
            for _ in range(len(self.api_keys)):
                idx = self.current_idx
                self.current_idx = (self.current_idx + 1) % len(self.api_keys)
                if now >= self.cooldowns[idx]:
                    return idx, self.models[idx]
            
            # If all are in cooldown, sleep until the earliest one is ready
            min_cooldown = min(self.cooldowns)
            wait_time = max(1.0, min_cooldown - now)
            return None, wait_time

    def mark_cooldown(self, key_idx: int, seconds: float = 45.0):
        with self.lock:
            self.cooldowns[key_idx] = time.time() + seconds
            print(f"  ⚠️ Key #{key_idx+1} rate-limited. Cooling down for {seconds:.0f}s...")

    def generate_content(self, prompt: str, max_retries: int = 5):
        """Execute request with automatic key rotation and failover."""
        for attempt in range(max_retries):
            key_idx, model_or_wait = self.get_next_model()
            
            # All keys cooling down
            if key_idx is None:
                wait_sec = model_or_wait
                print(f"  ⏳ All {len(self.api_keys)} keys cooling down. Sleeping {wait_sec:.1f}s...")
                time.sleep(wait_sec)
                continue
            
            model = model_or_wait
            try:
                response = model.generate_content(prompt)
                return response.text
            except Exception as e:
                err_str = str(e).lower()
                if 'quota' in err_str or 'rate' in err_str or '429' in err_str:
                    self.mark_cooldown(key_idx, seconds=45.0)
                    time.sleep(0.5)
                    continue
                elif attempt < max_retries - 1:
                    time.sleep(1.0)
                    continue
                else:
                    raise e
        raise RuntimeError("Failed to generate content after exhausting retries across all keys.")


def load_gemini_keys() -> list[str]:
    """
    Load all Gemini API keys from environment variables or .env file.
    Supports:
      - GEMINI_API_KEYS="key1,key2,key3"
      - GEMINI_API_KEY_1, GEMINI_API_KEY_2, ...
      - Single GEMINI_API_KEY
    """
    keys = []
    
    # Check env vars
    if os.environ.get('GEMINI_API_KEYS'):
        keys.extend([k.strip().strip('"').strip("'") for k in os.environ['GEMINI_API_KEYS'].split(',') if k.strip()])
    
    for i in range(1, 10):
        k = os.environ.get(f'GEMINI_API_KEY_{i}')
        if k:
            keys.append(k.strip().strip('"').strip("'"))
            
    if os.environ.get('GEMINI_API_KEY') and os.environ.get('GEMINI_API_KEY') not in keys:
        keys.append(os.environ['GEMINI_API_KEY'].strip().strip('"').strip("'"))
        
    # Check .env file
    env_path = Path(__file__).resolve().parent.parent / '.env'
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line.startswith('GEMINI_API_KEYS='):
                    val = line.split('=', 1)[1].strip().strip('"').strip("'")
                    for k in val.split(','):
                        k = k.strip().strip('"').strip("'")
                        if k and k not in keys:
                            keys.append(k)
                elif line.startswith('GEMINI_API_KEY_'):
                    val = line.split('=', 1)[1].strip().strip('"').strip("'")
                    if val and val not in keys:
                        keys.append(val)
                elif line.startswith('GEMINI_API_KEY='):
                    val = line.split('=', 1)[1].strip().strip('"').strip("'")
                    if val and val not in keys:
                        keys.append(val)
                        
    return [k for k in keys if k]


def setup_gemini():
    """Initialize Gemini Key Pool."""
    keys = load_gemini_keys()
    if not keys:
        raise ValueError(
            "No Gemini API keys found. Please set GEMINI_API_KEYS in .env as:\n"
            "GEMINI_API_KEYS=\"key1,key2,key3\""
        )
    return GeminiKeyPool(keys)


def extract_single_jd(key_pool: GeminiKeyPool, jd_text: str, job_id: int) -> dict:
    """
    Extract features from a single JD using Gemini key pool.
    Returns parsed JSON dict or error dict.
    """
    text_for_llm = _extract_requirements_section(jd_text)
    prompt = EXTRACTION_PROMPT.replace("{jd_text}", text_for_llm)
    
    try:
        raw_json_str = key_pool.generate_content(prompt)
        # Clean markdown codeblocks if model returned ```json ... ```
        cleaned_json = raw_json_str.strip()
        if cleaned_json.startswith('```'):
            cleaned_json = re.sub(r'^```(?:json)?\s*', '', cleaned_json)
            cleaned_json = re.sub(r'\s*```$', '', cleaned_json)
            
        result = json.loads(cleaned_json)
        
        required_keys = [
            'education_required', 'education_preferred',
            'skills_required', 'skills_preferred',
            'experience_required_years', 'experience_preferred_years'
        ]
        for key in required_keys:
            if key not in result:
                result[key] = 0 if 'skills' not in key else []
        
        result['job_id'] = job_id
        result['extraction_method'] = 'llm'
        result['error'] = None
        return result
        
    except Exception as e:
        return {
            'job_id': job_id, 'extraction_method': 'llm_failed',
            'error': str(e),
            'education_required': 0, 'education_preferred': 0,
            'skills_required': [], 'skills_preferred': [],
            'experience_required_years': 0, 'experience_preferred_years': 0
        }


def extract_with_regex_fallback(jd_text: str, job_id: int) -> dict:
    """
    Extract features using regex only (no LLM cost).
    Used as fallback when LLM fails or for validation.
    """
    edu = regex_extract_education(jd_text)
    exp = regex_extract_experience(jd_text)
    
    return {
        'job_id': job_id,
        'extraction_method': 'regex_only',
        'error': None,
        'education_required': edu['required'],
        'education_preferred': edu['preferred'],
        'skills_required': [],   # can't extract skills with regex
        'skills_preferred': [],
        'experience_required_years': exp['required_years'],
        'experience_preferred_years': exp['preferred_years'],
    }


def run_extraction(sample_df: pd.DataFrame = None, force: bool = False):
    """
    Run feature extraction on the sample dataset.
    
    Uses LLM with regex validation. Checkpoints every N rows.
    Returns DataFrame with extracted features.
    """
    if EXTRACTED_FILE.exists() and not force:
        print(f"Extracted file already exists: {EXTRACTED_FILE}")
        return pd.read_csv(EXTRACTED_FILE)
    
    if sample_df is None:
        if not SAMPLE_FILE.exists():
            raise FileNotFoundError(f"Sample file not found: {SAMPLE_FILE}")
        sample_df = pd.read_csv(SAMPLE_FILE)
    
    print("=" * 60)
    print("PHASE 1: Feature extraction (LLM + Regex)")
    print("=" * 60)
    print(f"Total JDs to process: {len(sample_df):,}")
    
    # ── Check for existing checkpoint ───────────────────────────────
    checkpoint_files = sorted(CHECKPOINTS_DIR.glob("checkpoint_*.csv"))
    already_done = set()
    results = []
    
    if checkpoint_files:
        latest = checkpoint_files[-1]
        print(f"Found checkpoint: {latest}")
        done_df = pd.read_csv(latest)
        already_done = set(done_df['job_id'].tolist())
        results = done_df.to_dict('records')
        print(f"  Resuming from {len(already_done):,} completed JDs")
    
    # ── Initialize Gemini ───────────────────────────────────────────
    model = setup_gemini()
    print(f"Using model: {LLM_MODEL}")
    
    # ── Process each JD ─────────────────────────────────────────────
    pending = sample_df[~sample_df['job_id'].isin(already_done)]
    total = len(pending)
    
    print(f"Remaining to process: {total:,}")
    print(f"Estimated cost: ${total * 0.00031:.2f} (GPT-4o-mini) / ${total * 0.00016:.2f} (Gemini Flash)")
    print()
    
    from concurrent.futures import ThreadPoolExecutor, as_completed
    
    start_time = time.time()
    errors = 0
    completed_count = 0
    
    def process_item(item):
        job_id, jd_text = item
        res = extract_single_jd(model, jd_text, job_id)
        reg = extract_with_regex_fallback(jd_text, job_id)
        res['regex_edu_required'] = reg['education_required']
        res['regex_edu_preferred'] = reg['education_preferred']
        res['regex_exp_required'] = reg['experience_required_years']
        res['regex_exp_preferred'] = reg['experience_preferred_years']
        return res

    items = list(zip(pending['job_id'], pending['description_clean']))
    max_workers = 8
    
    print(f"Starting parallel extraction with {max_workers} threads...")
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(process_item, it): it[0] for it in items}
        
        for future in as_completed(futures):
            completed_count += 1
            try:
                result = future.result()
                if result.get('error'):
                    errors += 1
                results.append(result)
            except Exception as e:
                errors += 1
                job_id = futures[future]
                results.append({
                    'job_id': job_id, 'extraction_method': 'future_failed',
                    'error': str(e),
                    'education_required': 0, 'education_preferred': 0,
                    'skills_required': [], 'skills_preferred': [],
                    'experience_required_years': 0, 'experience_preferred_years': 0,
                    'regex_edu_required': 0, 'regex_edu_preferred': 0,
                    'regex_exp_required': 0, 'regex_exp_preferred': 0
                })
            
            # Progress reporting
            if completed_count % 50 == 0 or completed_count == total:
                elapsed = time.time() - start_time
                rate = completed_count / elapsed
                remaining = (total - completed_count) / rate if rate > 0 else 0
                print(
                    f"  [{completed_count:,}/{total:,}] "
                    f"Rate: {rate:.1f} JDs/sec | "
                    f"ETA: {remaining/60:.1f} min | "
                    f"Errors: {errors}"
                )
            
            # Checkpoint
            if completed_count % LLM_CHECKPOINT_EVERY == 0:
                cp_path = CHECKPOINTS_DIR / f"checkpoint_{len(results):06d}.csv"
                _save_results(results, cp_path)
                print(f"  💾 Checkpoint saved: {cp_path.name}")
    
    # ── Save final results ──────────────────────────────────────────
    _save_results(results, EXTRACTED_FILE)
    
    elapsed = time.time() - start_time
    print(f"\n✅ Extraction complete!")
    print(f"   Total: {len(results):,} JDs")
    print(f"   Errors: {errors}")
    print(f"   Time: {elapsed/60:.1f} minutes")
    print(f"   Saved: {EXTRACTED_FILE}")
    
    return pd.read_csv(EXTRACTED_FILE)


def _save_results(results: list, path: Path):
    """Save extraction results to CSV, handling list columns."""
    df = pd.DataFrame(results)
    # Convert lists to JSON strings for CSV storage
    for col in ['skills_required', 'skills_preferred']:
        if col in df.columns:
            df[col] = df[col].apply(
                lambda x: json.dumps(x) if isinstance(x, list) else x
            )
    df.to_csv(path, index=False)


if __name__ == "__main__":
    run_extraction(force=True)

