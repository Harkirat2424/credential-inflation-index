"""
Skill taxonomy for finance-domain CII computation.

Contains:
  - SKILL_DIFFICULTY_MAP: skill name → difficulty score (1-5)
  - SKILL_CATEGORY_MAP:  skill name → domain category
  
These are used for post-processing LLM-extracted skills into
Skill Difficulty (D) and Skill Breadth (B) scores.
"""

# ── Skill Difficulty Map ────────────────────────────────────────────────
# 1 = Basic (any office worker can learn quickly)
# 2 = Intermediate (trained employee, some practice needed)
# 3 = Specialist (domain-trained professional)
# 4 = Advanced (expert practitioner, years of deep experience)
# 5 = Expert (rare specialist, very few people have this)

SKILL_DIFFICULTY_MAP = {
    # ── Level 1: Basic ──────────────────────────────────────────────
    "ms office": 1, "microsoft office": 1, "ms word": 1, "word": 1,
    "basic excel": 1, "email": 1, "typing": 1, "data entry": 1,
    "filing": 1, "documentation": 1, "google workspace": 1,
    "google sheets": 1, "google docs": 1, "basic computer": 1,
    "internet browsing": 1, "ms outlook": 1, "outlook": 1,
    "powerpoint": 1, "ms powerpoint": 1, "ppt": 1,
    "customer service": 1, "telephone skills": 1, "cash handling": 1,

    # ── Level 2: Intermediate ───────────────────────────────────────
    "excel": 2, "advanced excel": 2, "vlookup": 2, "pivot tables": 2,
    "hlookup": 2, "macros": 2, "tally": 2, "tally erp": 2,
    "basic sql": 2, "crm": 2, "salesforce basics": 2,
    "financial accounting": 2, "bookkeeping": 2, "accounts payable": 2,
    "accounts receivable": 2, "taxation": 2, "gst": 2, "tds": 2,
    "income tax": 2, "payroll": 2, "reconciliation": 2,
    "mis reporting": 2, "mis": 2, "reporting": 2,
    "basic python": 2, "html": 2, "css": 2,
    "loan processing": 2, "underwriting basics": 2,
    "kyc": 2, "know your customer": 2, "aml basics": 2,
    "cross selling": 2, "upselling": 2, "lead generation": 2,
    "digital marketing": 2, "social media marketing": 2,
    "sap basics": 2, "erp": 2, "jira": 2, "confluence": 2,
    "project coordination": 2, "agile basics": 2,
    
    # ── Level 3: Specialist ─────────────────────────────────────────
    "python": 3, "r": 3, "sql": 3, "mysql": 3, "postgresql": 3,
    "oracle": 3, "mongodb": 3, "nosql": 3,
    "java": 3, "c#": 3, "javascript": 3, "typescript": 3,
    "node.js": 3, "react": 3, "angular": 3, "vue.js": 3,
    "django": 3, "flask": 3, "spring boot": 3,
    "financial modelling": 3, "financial modeling": 3,
    "financial analysis": 3, "credit analysis": 3,
    "risk assessment": 3, "credit risk": 3, "market risk": 3,
    "valuation": 3, "dcf": 3, "discounted cash flow": 3,
    "bloomberg": 3, "bloomberg terminal": 3, "reuters": 3,
    "refinitiv": 3, "capital iq": 3, "factset": 3,
    "tableau": 3, "power bi": 3, "qlik": 3,
    "data visualization": 3, "data analysis": 3, "analytics": 3,
    "statistics": 3, "statistical analysis": 3, "regression": 3,
    "hypothesis testing": 3,
    "sas": 3, "spss": 3, "stata": 3, "eviews": 3,
    "sap": 3, "salesforce": 3, "salesforce advanced": 3,
    "aws": 3, "azure": 3, "gcp": 3, "cloud computing": 3,
    "docker": 3, "kubernetes": 3,
    "vba": 3, "excel vba": 3,
    "investment analysis": 3, "portfolio management": 3,
    "equity research": 3, "fixed income": 3,
    "insurance underwriting": 3, "actuarial basics": 3,
    "regulatory reporting": 3, "compliance": 3,
    "rbi guidelines": 3, "sebi regulations": 3,
    "basel norms": 3, "ifrs": 3, "ind as": 3, "gaap": 3,
    "trade finance": 3, "treasury management": 3,
    "corporate finance": 3, "m&a": 3, "mergers and acquisitions": 3,
    "project management": 3, "pmp": 3, "scrum": 3, "agile": 3,
    "six sigma": 3, "lean": 3,
    "fraud detection": 3, "anti money laundering": 3, "aml": 3,
    "git": 3, "ci/cd": 3, "devops": 3,
    "api development": 3, "rest api": 3, "microservices": 3,
    "etl": 3, "data warehousing": 3, "data engineering": 3,

    # ── Level 4: Advanced ───────────────────────────────────────────
    "machine learning": 4, "deep learning": 4,
    "natural language processing": 4, "nlp": 4,
    "computer vision": 4, "neural networks": 4,
    "tensorflow": 4, "pytorch": 4, "keras": 4, "scikit-learn": 4,
    "quantitative finance": 4, "quantitative analysis": 4,
    "derivatives": 4, "options pricing": 4, "futures": 4,
    "structured products": 4, "structured finance": 4,
    "securitization": 4, "cdo": 4, "cds": 4,
    "risk modelling": 4, "risk modeling": 4,
    "credit modelling": 4, "credit modeling": 4,
    "var": 4, "value at risk": 4, "expected shortfall": 4,
    "monte carlo simulation": 4, "monte carlo": 4,
    "time series analysis": 4, "arima": 4, "garch": 4,
    "econometrics": 4, "panel data": 4, "causal inference": 4,
    "c++": 4, "c programming": 4, "rust": 4, "scala": 4,
    "hadoop": 4, "spark": 4, "apache spark": 4,
    "kafka": 4, "airflow": 4,
    "regulatory capital": 4, "stress testing": 4,
    "model validation": 4, "model risk management": 4,
    "actuarial science": 4, "actuarial modelling": 4,
    "investment banking": 4, "ipo": 4, "private equity": 4,
    "venture capital": 4, "hedge fund": 4,
    "blockchain": 4, "distributed ledger": 4, "smart contracts": 4,
    "solidity": 4, "web3": 4,
    "enterprise architecture": 4, "system design": 4,

    # ── Level 5: Expert ─────────────────────────────────────────────
    "algorithmic trading": 5, "high frequency trading": 5, "hft": 5,
    "stochastic calculus": 5, "ito calculus": 5,
    "black scholes": 5, "black-scholes": 5,
    "exotic derivatives": 5, "exotic options": 5,
    "counterparty credit risk": 5, "cva": 5, "xva": 5,
    "regulatory capital models": 5, "internal ratings": 5,
    "advanced irb": 5, "a-irb": 5,
    "transformer models": 5, "large language models": 5, "llm": 5,
    "generative ai": 5, "reinforcement learning": 5,
    "bayesian inference": 5, "bayesian statistics": 5,
    "real-time systems": 5, "low latency systems": 5, "fpga": 5,
    "cryptography": 5, "zero knowledge proofs": 5,
}


# ── Skill Category Map ──────────────────────────────────────────────────
# Maps each skill to one of 7 domain categories for Breadth calculation

SKILL_CATEGORY_MAP = {
    # Technical/Programming
    "python": "Technical/Programming", "r": "Technical/Programming",
    "sql": "Technical/Programming", "mysql": "Technical/Programming",
    "postgresql": "Technical/Programming", "oracle": "Technical/Programming",
    "mongodb": "Technical/Programming", "nosql": "Technical/Programming",
    "java": "Technical/Programming", "c#": "Technical/Programming",
    "c++": "Technical/Programming", "c programming": "Technical/Programming",
    "javascript": "Technical/Programming", "typescript": "Technical/Programming",
    "node.js": "Technical/Programming", "react": "Technical/Programming",
    "angular": "Technical/Programming", "vue.js": "Technical/Programming",
    "django": "Technical/Programming", "flask": "Technical/Programming",
    "spring boot": "Technical/Programming", "vba": "Technical/Programming",
    "excel vba": "Technical/Programming", "rust": "Technical/Programming",
    "scala": "Technical/Programming", "solidity": "Technical/Programming",
    "html": "Technical/Programming", "css": "Technical/Programming",
    "git": "Technical/Programming", "ci/cd": "Technical/Programming",
    "devops": "Technical/Programming", "docker": "Technical/Programming",
    "kubernetes": "Technical/Programming", "api development": "Technical/Programming",
    "rest api": "Technical/Programming", "microservices": "Technical/Programming",
    "aws": "Technical/Programming", "azure": "Technical/Programming",
    "gcp": "Technical/Programming", "cloud computing": "Technical/Programming",
    "hadoop": "Technical/Programming", "spark": "Technical/Programming",
    "apache spark": "Technical/Programming", "kafka": "Technical/Programming",
    "airflow": "Technical/Programming", "etl": "Technical/Programming",
    "data warehousing": "Technical/Programming", "data engineering": "Technical/Programming",
    "basic python": "Technical/Programming", "sap": "Technical/Programming",
    "erp": "Technical/Programming", "salesforce": "Technical/Programming",
    "crm": "Technical/Programming", "jira": "Technical/Programming",
    "confluence": "Technical/Programming",
    "blockchain": "Technical/Programming", "web3": "Technical/Programming",
    "smart contracts": "Technical/Programming",
    "enterprise architecture": "Technical/Programming",
    "system design": "Technical/Programming",
    "real-time systems": "Technical/Programming",
    "low latency systems": "Technical/Programming", "fpga": "Technical/Programming",
    "algorithmic trading": "Technical/Programming",
    "high frequency trading": "Technical/Programming", "hft": "Technical/Programming",

    # Financial Domain
    "financial modelling": "Financial Domain", "financial modeling": "Financial Domain",
    "financial analysis": "Financial Domain", "credit analysis": "Financial Domain",
    "valuation": "Financial Domain", "dcf": "Financial Domain",
    "discounted cash flow": "Financial Domain",
    "investment analysis": "Financial Domain", "portfolio management": "Financial Domain",
    "equity research": "Financial Domain", "fixed income": "Financial Domain",
    "derivatives": "Financial Domain", "options pricing": "Financial Domain",
    "futures": "Financial Domain", "structured products": "Financial Domain",
    "structured finance": "Financial Domain", "securitization": "Financial Domain",
    "cdo": "Financial Domain", "cds": "Financial Domain",
    "corporate finance": "Financial Domain", "m&a": "Financial Domain",
    "mergers and acquisitions": "Financial Domain",
    "trade finance": "Financial Domain", "treasury management": "Financial Domain",
    "investment banking": "Financial Domain", "ipo": "Financial Domain",
    "private equity": "Financial Domain", "venture capital": "Financial Domain",
    "hedge fund": "Financial Domain",
    "financial accounting": "Financial Domain", "bookkeeping": "Financial Domain",
    "accounts payable": "Financial Domain", "accounts receivable": "Financial Domain",
    "reconciliation": "Financial Domain",
    "insurance underwriting": "Financial Domain",
    "loan processing": "Financial Domain",
    "bloomberg": "Financial Domain", "bloomberg terminal": "Financial Domain",
    "reuters": "Financial Domain", "refinitiv": "Financial Domain",
    "capital iq": "Financial Domain", "factset": "Financial Domain",
    "exotic derivatives": "Financial Domain", "exotic options": "Financial Domain",
    "black scholes": "Financial Domain", "black-scholes": "Financial Domain",
    "stochastic calculus": "Financial Domain", "ito calculus": "Financial Domain",
    "counterparty credit risk": "Financial Domain",
    "cva": "Financial Domain", "xva": "Financial Domain",
    "quantitative finance": "Financial Domain", "quantitative analysis": "Financial Domain",

    # Analytical/Quantitative
    "machine learning": "Analytical/Quantitative",
    "deep learning": "Analytical/Quantitative",
    "natural language processing": "Analytical/Quantitative", "nlp": "Analytical/Quantitative",
    "computer vision": "Analytical/Quantitative",
    "neural networks": "Analytical/Quantitative",
    "tensorflow": "Analytical/Quantitative", "pytorch": "Analytical/Quantitative",
    "keras": "Analytical/Quantitative", "scikit-learn": "Analytical/Quantitative",
    "statistics": "Analytical/Quantitative", "statistical analysis": "Analytical/Quantitative",
    "regression": "Analytical/Quantitative", "hypothesis testing": "Analytical/Quantitative",
    "data analysis": "Analytical/Quantitative", "analytics": "Analytical/Quantitative",
    "data visualization": "Analytical/Quantitative",
    "tableau": "Analytical/Quantitative", "power bi": "Analytical/Quantitative",
    "qlik": "Analytical/Quantitative",
    "sas": "Analytical/Quantitative", "spss": "Analytical/Quantitative",
    "stata": "Analytical/Quantitative", "eviews": "Analytical/Quantitative",
    "time series analysis": "Analytical/Quantitative",
    "arima": "Analytical/Quantitative", "garch": "Analytical/Quantitative",
    "econometrics": "Analytical/Quantitative", "panel data": "Analytical/Quantitative",
    "causal inference": "Analytical/Quantitative",
    "monte carlo simulation": "Analytical/Quantitative", "monte carlo": "Analytical/Quantitative",
    "var": "Analytical/Quantitative", "value at risk": "Analytical/Quantitative",
    "expected shortfall": "Analytical/Quantitative",
    "risk modelling": "Analytical/Quantitative", "risk modeling": "Analytical/Quantitative",
    "credit modelling": "Analytical/Quantitative", "credit modeling": "Analytical/Quantitative",
    "model validation": "Analytical/Quantitative", "model risk management": "Analytical/Quantitative",
    "stress testing": "Analytical/Quantitative",
    "actuarial science": "Analytical/Quantitative", "actuarial modelling": "Analytical/Quantitative",
    "mis reporting": "Analytical/Quantitative", "mis": "Analytical/Quantitative",
    "reporting": "Analytical/Quantitative",
    "bayesian inference": "Analytical/Quantitative", "bayesian statistics": "Analytical/Quantitative",
    "transformer models": "Analytical/Quantitative",
    "large language models": "Analytical/Quantitative",
    "generative ai": "Analytical/Quantitative",
    "reinforcement learning": "Analytical/Quantitative",
    "fraud detection": "Analytical/Quantitative",

    # Communication/Soft Skills
    "customer service": "Communication/Soft Skills",
    "telephone skills": "Communication/Soft Skills",
    "cross selling": "Communication/Soft Skills", "upselling": "Communication/Soft Skills",
    "lead generation": "Communication/Soft Skills",
    "digital marketing": "Communication/Soft Skills",
    "social media marketing": "Communication/Soft Skills",

    # Regulatory/Compliance
    "kyc": "Regulatory/Compliance", "know your customer": "Regulatory/Compliance",
    "aml": "Regulatory/Compliance", "aml basics": "Regulatory/Compliance",
    "anti money laundering": "Regulatory/Compliance",
    "compliance": "Regulatory/Compliance",
    "regulatory reporting": "Regulatory/Compliance",
    "rbi guidelines": "Regulatory/Compliance", "sebi regulations": "Regulatory/Compliance",
    "basel norms": "Regulatory/Compliance",
    "ifrs": "Regulatory/Compliance", "ind as": "Regulatory/Compliance",
    "gaap": "Regulatory/Compliance",
    "taxation": "Regulatory/Compliance", "gst": "Regulatory/Compliance",
    "tds": "Regulatory/Compliance", "income tax": "Regulatory/Compliance",
    "regulatory capital": "Regulatory/Compliance",
    "regulatory capital models": "Regulatory/Compliance",
    "internal ratings": "Regulatory/Compliance",
    "advanced irb": "Regulatory/Compliance", "a-irb": "Regulatory/Compliance",
    "cryptography": "Regulatory/Compliance",

    # Management/Leadership
    "project management": "Management/Leadership",
    "pmp": "Management/Leadership",
    "scrum": "Management/Leadership", "agile": "Management/Leadership",
    "six sigma": "Management/Leadership", "lean": "Management/Leadership",
    "project coordination": "Management/Leadership",
    "agile basics": "Management/Leadership",

    # Operations
    "underwriting basics": "Operations",
    "cash handling": "Operations",
    "payroll": "Operations",
    "data entry": "Operations", "filing": "Operations",
    "documentation": "Operations",
    "tally": "Operations", "tally erp": "Operations",
    "risk assessment": "Operations", "credit risk": "Operations",
    "market risk": "Operations",
    "actuarial basics": "Operations",

    # Basic tools → Technical/Programming
    "ms office": "Technical/Programming", "microsoft office": "Technical/Programming",
    "ms word": "Technical/Programming", "word": "Technical/Programming",
    "basic excel": "Technical/Programming", "excel": "Technical/Programming",
    "advanced excel": "Technical/Programming", "vlookup": "Technical/Programming",
    "pivot tables": "Technical/Programming", "hlookup": "Technical/Programming",
    "macros": "Technical/Programming",
    "google workspace": "Technical/Programming", "google sheets": "Technical/Programming",
    "google docs": "Technical/Programming", "basic computer": "Technical/Programming",
    "ms outlook": "Technical/Programming", "outlook": "Technical/Programming",
    "powerpoint": "Technical/Programming", "ms powerpoint": "Technical/Programming",
    "ppt": "Technical/Programming",
    "basic sql": "Technical/Programming",
    "salesforce basics": "Technical/Programming", "salesforce advanced": "Technical/Programming",
    "sap basics": "Technical/Programming",
}


def get_skill_difficulty(skill_name: str) -> int | None:
    """Look up difficulty score for a skill. Returns None if not found."""
    return SKILL_DIFFICULTY_MAP.get(skill_name.lower().strip())


def get_skill_category(skill_name: str) -> str | None:
    """Look up domain category for a skill. Returns None if not found."""
    return SKILL_CATEGORY_MAP.get(skill_name.lower().strip())


def fuzzy_lookup(skill_name: str, lookup_map: dict) -> str | None:
    """
    Try progressively looser matching:
    1. Exact match (lowered)
    2. Check if skill is a substring of a key (or vice versa)
    """
    s = skill_name.lower().strip()
    
    # Exact
    if s in lookup_map:
        return lookup_map[s]
    
    # Substring: check if any key contains this skill or this skill contains any key
    for key, val in lookup_map.items():
        if s in key or key in s:
            return val
    
    return None

