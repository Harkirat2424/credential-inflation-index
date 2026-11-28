"""
Short, informal, crisp docx report.
"""
from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def go():
    doc = docx.Document()
    for s in doc.sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.1)
        s.right_margin = Inches(1.1)

    NAVY  = RGBColor(20, 45, 85)
    GREY  = RGBColor(90, 100, 115)
    BLACK = RGBColor(30, 30, 30)
    BLUE  = RGBColor(0, 95, 185)
    DIV   = RGBColor(210, 215, 225)

    def h1(text):
        p = doc.add_heading(text, level=1)
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after  = Pt(6)
        p.runs[0].font.name  = "Calibri"
        p.runs[0].font.color.rgb = NAVY

    def body(text, after=8):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(after)
        p.paragraph_format.line_spacing = 1.2
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(10.5)
        r.font.color.rgb = BLACK

    def label(text, after=4):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after  = Pt(after)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(11)
        r.font.bold = True
        r.font.color.rgb = BLUE

    def divider():
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after  = Pt(4)
        r = p.add_run("─" * 60)
        r.font.color.rgb = DIV

    def embed(fname, width=5.5):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(6)
        img = Path("/Users/harkiratsingh/Downloads/personal_econ/cii_output/charts") / fname
        if img.exists():
            p.add_run().add_picture(str(img), width=Inches(width))

    # ── TITLE ─────────────────────────────────────────────────────────────────
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("CII Project What We Did, How, and Where We're Headed")
    r.font.name  = "Calibri"
    r.font.size  = Pt(18)
    r.font.bold  = True
    r.font.color.rgb = NAVY

    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(14)
    r2 = p2.add_run("Personnel Economics  |  Harkirat Singh, Prerit, Devansh  |  November 2026")
    r2.font.name   = "Calibri"
    r2.font.size   = Pt(10)
    r2.font.italic = True
    r2.font.color.rgb = GREY

    divider()

    # ── SECTION 1: WHAT WE DID ────────────────────────────────────────────────
    h1("1. What We Did (and Why)")

    body(
        "The whole idea was to figure out: do companies that ask for way too many credentials in their job postings "
        "end up with employees who are unhappy later on? We're looking at Indian financial services banks, NBFCs, fintech, etc."
    )
    body(
        "To answer that, we needed to put a number on how 'demanding' each job posting is. That number is what we call the "
        "Credential Intensity Index (CII). Here's the quick version of how we built it:"
    )

    label("Step 1 Got the data down to a workable size")
    body(
        "Started with 3,026,457 raw LinkedIn job postings from Indian finance (2020to2026). Way too big to work with directly. "
        "We streamed it in chunks, cleaned out the HTML junk, removed duplicate repostings (companies post the same job every week), "
        "and ended up with a clean, balanced sample of 25,000 job ads spread evenly across years and seniority levels."
    )

    label("Step 2 Pulled 5 numbers out of each job ad")
    body(
        "For every one of those 25,000 ads, we extracted 5 things using a fast rule-based parser:\n"
        "• Education (E): What degree level is asked for? PhD = 4, CA/CFA = 3.5, MBA/Masters = 3, Bachelor's = 2, Diploma = 1.\n"
        "• Experience (X): How many years are they asking for?\n"
        "• Skill Intensity (S): How many specific skills/tools are mentioned?\n"
        "• Skill Difficulty (D): How hard are those skills? MS Word = 1, Python = 3, Algorithmic Trading = 5.\n"
        "• Skill Breadth (B): How many different functional areas do the required skills span? (out of 7 possible)"
    )

    label("Step 3 Made the scores comparable across roles")
    body(
        "An executive asking for a PhD is normal. A tele-sales rep asking for a PhD is bizarre. So we can't compare raw scores. "
        "We Z-scored every feature within the specific occupation group (831 groups based on O*NET codes). "
        "Now a score of 0 means 'exactly average for that role', and a positive score means 'asking for more than usual'."
    )

    label("Step 4 Combined into one index (CII)")
    body(
        "Simply averaged the 5 Z-scores: CII = (Z_Education + Z_Experience + Z_Intensity + Z_Difficulty + Z_Breadth) / 5. "
        "We also ran PCA to see if smarter weights would change anything. The correlation between equal-weight CII and PCA CII came out to r = 0.926. "
        "So equal weights are totally fine."
    )

    label("Step 5 Rolled up to company level")
    body(
        "Aggregated all 25,000 job ads into a company-by-quarter dataset: 7,613 observations across 2,875 financial firms over 25 quarters. "
        "This is our final dataset, ready to merge with employee review ratings and run regressions."
    )

    divider()

    # ── SECTION 2: OUTPUT CHARTS ──────────────────────────────────────────────
    h1("2. Our Output Charts What They Show")

    charts = [
        ("01_raw_distributions.png",
         "Chart 1: Raw Feature Distributions",
         "Most job ads mention no specific degree (big spike at 0), with the next biggest group asking for a Bachelor's (score 2). "
         "Skill Intensity is right skewed with most ads listing 0 to 5 skills. Difficulty clusters between 2.0 and 3.0. "
         "Experience is concentrated at 0 to 5 years but a few senior roles asking for 20 to 40 years pull the mean up to 4.04."),

        ("02_by_seniority.png",
         "Chart 2: How Requirements Change Across Seniority Levels",
         "Experience is the only feature with a clear upward gradient across seniority levels (from 1 year at entry level to 7 to 10 years at senior levels). "
         "Education, Skill Difficulty, and Breadth medians stay surprisingly stable across all 7 tiers. "
         "This is exactly why we Z-scored within roles, to separate excess credential demands from natural seniority differences."),

        ("03_features_over_time.png",
         "Chart 3: How Requirements Changed From 2020 to 2026",
         "All 5 features are remarkably stable over the 6 years. Skill Intensity started high in 2020 at around 5, dipped through 2023 to around 3.5, and partially recovered by 2026. "
         "Skill Difficulty actually drifted slightly downward. Education and Experience were flat throughout. No dramatic trends in either direction."),

        ("04_cii_distribution.png",
         "Chart 4: Distribution of the Final Composite CII Score",
         "The index forms a smooth, roughly bell shaped distribution centered at 0 (mean = 0.009, std = 0.56). "
         "It is slightly left skewed, running from about 1.6 to 2.5. The right panel shows all 7 seniority groups overlapping tightly near 0 after Z-scoring, confirming the standardization worked."),

        ("05_cii_by_company.png",
         "Chart 5: Companies Ranked by CII (Top 20 and Bottom 20)",
         "Top 20 (red bars): Tech Economy Ltd leads at 0.82, followed by Phillips Capital and Deutsche Bank AG. Most top firms are tech oriented finance and investment companies with CII between 0.30 and 0.82. "
         "Bottom 20 (green bars): DCB Bank Ltd sits at around 0.82, followed by Vastu Housing Finance and Belstar Management. Retail banking, housing finance, and insurance distribution dominate the bottom."),

        ("06_cii_over_time_by_seniority.png",
         "Chart 6: Mean CII Over Time by Seniority Level",
         "Senior roles (Seniority 6 and 7) show a clear upward trend from 2020 to 2026, with Seniority 6 climbing from 0.09 to 0.26. "
         "Junior and mid level roles (Seniority 1 and 2) are flat or slightly negative throughout. Senior hiring is becoming more credential intensive; junior hiring is not."),

        ("07_component_correlations.png",
         "Chart 7: Correlation Heatmaps Between the 5 Components",
         "The biggest takeaway: Skill Intensity and Skill Breadth are strongly correlated (r = 0.75 raw, 0.79 Z-scored). If a job lists many skills, they tend to span multiple domains. "
         "Skill Difficulty is almost independent of everything else (r = 0.01 with Education, 0.06 with Intensity after Z-scoring). Asking for many skills has almost no relationship with how hard those skills are."),

        ("08_weighting_comparison.png",
         "Chart 8: Equal Weight CII vs PCA Weight CII",
         "All 25,000 jobs plotted with equal weight CII on the x axis and PCA CII on the y axis. The points hug the diagonal tightly (r = 0.926). "
         "Data driven weights give virtually the same ranking as simple equal weights. Equal weighting is defended."),

        ("09_summary_stats.png",
         "Chart 9: Summary Statistics Table",
         "Reference table of means, standard deviations, and quartiles for all 5 components and the composite CII across 25,000 jobs. "
         "Education mean = 1.30, Experience mean = 4.04 years, Skill Intensity mean = 3.95, Difficulty mean = 2.41, Breadth mean = 1.99, CII mean = 0.009."),

        ("10_llm_validation_alignment.png",
         "Chart 10: Rule Based Parser vs Gemini LLM (Validation Benchmark)",
         "Education alignment (r = 0.128): weak. The two methods often disagree on whether a degree was mentioned. "
         "Experience alignment (r = 0.475): reasonable. Most low to mid experience values line up well. "
         "Skill Intensity alignment (r = 0.404): moderate. The LLM extracts more skills since it is not limited to our 200 skill taxonomy. "
         "Overall: directional agreement is there but measurement error is real, especially for Education."),
    ]

    for fname, title, takeaway in charts:
        label(title)
        embed(fname)
        body(takeaway, after=10)

    divider()

    # ── SECTION 3: THE API PROBLEM ────────────────────────────────────────────
    h1("3. The Problem API Limits Blocked Us from Using the LLM")

    body(
        "The original plan was simple: send every job description to Gemini, let it read the ad, and extract E, S, D, B, X intelligently. "
        "No regex. No rules. Just the LLM doing what it does best."
    )
    body(
        "But then we hit the Google AI Studio Free Tier wall:\n"
        "• 15 requests per minute per key (RPM)\n"
        "• 1,500 requests per day per key (hard limit, no exceptions)\n\n"
        "We had 3 API keys. Even combining all three, that gives us 4,500 calls per day at a max speed of 45 per minute. "
        "To call the LLM on 25,000 jobs, we'd need 5.5 days of non-stop API calls with the script crashing every day "
        "the moment it hit the 4,500 limit with a '429 Quota Exceeded' error."
    )
    body(
        "So instead, we built a high-speed deterministic parser (fast_extractor.py) that uses regex patterns and a hand-built "
        "200+ skill taxonomy to extract the same 5 features. It runs all 25,000 ads on your Mac in under 90 seconds no API, no cost, "
        "100% reproducible. We then used the LLM on a small audit sample (around100 ads) just to verify our rules are on the right track."
    )

    divider()

    # ── SECTION 4: WHAT'S NEXT ────────────────────────────────────────────────
    h1("4. What We Need to Do Next")

    label("Fix the LLM problem (3 options)")
    body(
        "Option A Enable billing on one key (around$1 total): Gemini Flash-Lite costs $0.075 per million tokens. "
        "All 25,000 ads cost about $0.90. With billing on, the rate limit jumps from 15 RPM to 1,000+ RPM. Done in 20 minutes.\n\n"
        "Option B Run a 1,500-ad LLM panel for free: Draw a smaller stratified sample, run it overnight with our 3 pooled keys "
        "(45 RPM × 33 minutes = all done within the 4,500 daily free quota). Use this as the LLM-extraction comparison panel.\n\n"
        "Option C Expand the audit to 300to500 ads: Takes around7to10 minutes for free. Gives us a stronger validation number to put in the paper."
    )

    label("Then finish the actual study")
    body(
        "1. Bring in employee review data (AmbitionBox / Glassdoor ratings by firm and quarter).\n"
        "2. Merge it with our company-quarter CII panel using firm IDs, with a 1to2 quarter time lag.\n"
        "3. Run fixed-effects panel regressions: Rating = alpha + beta × CII + controls + firm effects + time effects.\n"
        "4. Test whether it's the rigid credential gating (degrees, tenure) or the actual skill demands that drives employee unhappiness.\n"
        "5. Compare FinTechs vs. Traditional Banks to see if the relationship differs by sector."
    )

    # Save
    out = Path("/Users/harkiratsingh/Downloads/personal_econ/CII_Project_Overview_Report.docx")
    out_brain = Path("/Users/harkiratsingh/.gemini/antigravity/brain/e06d356d-8cda-4f5e-8afc-3bd00f78fa06/CII_Project_Overview_Report.docx")
    doc.save(str(out))
    doc.save(str(out_brain))
    print(f"✅ Saved: {out}")

if __name__ == "__main__":
    go()

