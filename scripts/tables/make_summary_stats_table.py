"""
Publication-quality summary statistics table for Job Ads
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

FONT = 'Georgia'
TITLE_C = '#111827'
TEXT_C = '#1f2937'
MUTED_C = '#4b5563'
LINE_C = '#111827'
BLUE_C = '#1e3a8a'

fig = plt.figure(figsize=(15, 16), facecolor='#ffffff', dpi=300)
ax = fig.add_axes([0, 0, 1, 1])
ax.axis('off')
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)

# ═════════════════════ TITLE ═════════════════════
ax.text(0.5, 0.975, "TABLE 1\u2014DESCRIPTIVE STATISTICS: JOB ADVERTISEMENTS AND PANEL CONSTRUCTION",
        fontsize=13.5, weight='bold', family=FONT, color=TITLE_C, ha='center', va='top')
ax.text(0.5, 0.955, "Indian Financial Services Sector, 2019Q1\u20132025Q2",
        fontsize=11.5, style='italic', family=FONT, color=MUTED_C, ha='center', va='top')

y = 0.935
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=2.0)

# ═════════════════════ PANEL A: SAMPLE OVERVIEW ═════════════════════
y -= 0.018
ax.text(0.045, y, "Panel A: Sample Construction", fontsize=11, weight='bold', style='italic', family=FONT, color=BLUE_C)

col_lbl = 0.06
col_val = 0.55

sample_rows = [
    ("Total job advertisements (pre-deduplication)", "479,099"),
    ("Unique job advertisements (post-deduplication)", "38,764"),
    ("BSE-listed financial institutions matched", "123"),
    ("Verified institutions (after audit)", "119"),
    ("Institutions active in regression panel", "89"),
    ("Firm-quarter panel cells ($N$)", "1,122"),
    ("Standardization groups (Z-groups)", "194"),
    ("Time span", "2020\u20132026 (26 quarters)"),
]
for label, val in sample_rows:
    y -= 0.019
    ax.text(col_lbl + 0.01, y, label, fontsize=9.8, family=FONT, color=TITLE_C)
    ax.text(col_val, y, val, fontsize=9.8, family=FONT, color=TEXT_C)

y -= 0.012
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=0.8)

# ═════════════════════ PANEL B: SENIORITY ═════════════════════
y -= 0.018
ax.text(0.045, y, "Panel B: Seniority Distribution of Job Advertisements", fontsize=11, weight='bold', style='italic', family=FONT, color=BLUE_C)

# Column headers for Panel B
y -= 0.020
c1, c2, c3, c4 = 0.07, 0.30, 0.50, 0.65
ax.text(c1, y, "Level", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C)
ax.text(c2, y, "Label", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C)
ax.text(c3, y, "Count", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C, ha='center')
ax.text(c4, y, "Share (%)", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C, ha='center')

seniority_data = [
    ("1", "Entry / Intern", "39,167", "8.2"),
    ("2", "Junior", "129,329", "27.0"),
    ("3", "Mid-Level", "163,532", "34.1"),
    ("4", "Senior", "113,954", "23.8"),
    ("5", "Manager", "29,883", "6.2"),
    ("6", "Director", "2,989", "0.6"),
    ("7", "Executive / VP", "245", "0.1"),
]
for level, label, count, share in seniority_data:
    y -= 0.017
    ax.text(c1 + 0.02, y, level, fontsize=9.3, family=FONT, color=TEXT_C, ha='center')
    ax.text(c2, y, label, fontsize=9.3, family=FONT, color=TEXT_C)
    ax.text(c3, y, count, fontsize=9.3, family=FONT, color=TEXT_C, ha='center')
    ax.text(c4, y, share, fontsize=9.3, family=FONT, color=TEXT_C, ha='center')

y -= 0.012
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=0.8)

# ═════════════════════ PANEL C: TOP JOB FAMILIES ═════════════════════
y -= 0.018
ax.text(0.045, y, "Panel C: Top 15 Job Families (Mapped Roles)", fontsize=11, weight='bold', style='italic', family=FONT, color=BLUE_C)

y -= 0.020
rc1, rc2, rc3, rc4 = 0.07, 0.10, 0.52, 0.67
ax.text(rc1, y, "Rank", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C)
ax.text(rc2, y, "Job Family", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C)
ax.text(rc3, y, "Count", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C, ha='center')
ax.text(rc4, y, "Share (%)", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C, ha='center')

job_families = [
    ("1", "Client Relationship Manager", "28,283", "5.9"),
    ("2", "Debt Management Advisor", "20,332", "4.2"),
    ("3", "Loan Management", "14,707", "3.1"),
    ("4", "Credit Operation", "14,215", "3.0"),
    ("5", "Branch Manager", "12,574", "2.6"),
    ("6", "Credit Compliance Officer", "11,986", "2.5"),
    ("7", "Sales Manager", "7,908", "1.7"),
    ("8", "Sales Relationship Manager", "7,508", "1.6"),
    ("9", "Loan Sales Executive", "6,801", "1.4"),
    ("10", "Mortgage Branch Manager", "6,553", "1.4"),
    ("11", "Credit Counselor", "6,127", "1.3"),
    ("12", "Bank Sales Consultant", "6,111", "1.3"),
    ("13", "Sales Development Expert", "5,157", "1.1"),
    ("14", "Banking Advisory", "5,011", "1.0"),
    ("15", "Client Banker", "4,608", "1.0"),
]
for rank, name, count, share in job_families:
    y -= 0.015
    ax.text(rc1 + 0.015, y, rank, fontsize=9, family=FONT, color=TEXT_C, ha='center')
    ax.text(rc2, y, name, fontsize=9, family=FONT, color=TEXT_C)
    ax.text(rc3, y, count, fontsize=9, family=FONT, color=TEXT_C, ha='center')
    ax.text(rc4, y, share, fontsize=9, family=FONT, color=TEXT_C, ha='center')

y -= 0.012
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=0.8)

# ═════════════════════ PANEL D: O*NET OCCUPATIONS ═════════════════════
y -= 0.018
ax.text(0.045, y, "Panel D: Top 10 O*NET Occupational Classifications", fontsize=11, weight='bold', style='italic', family=FONT, color=BLUE_C)

y -= 0.020
ax.text(rc1, y, "Rank", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C)
ax.text(rc2, y, "O*NET Occupation Title", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C)
ax.text(rc3, y, "Count", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C, ha='center')
ax.text(rc4, y, "Share (%)", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C, ha='center')

onet_data = [
    ("1", "Credit Analysts", "43,206", "9.0"),
    ("2", "Loan Officers", "40,889", "8.5"),
    ("3", "Securities & Financial Services Sales Agents", "39,723", "8.3"),
    ("4", "Tellers", "38,577", "8.1"),
    ("5", "Sales Managers", "29,729", "6.2"),
    ("6", "Credit Counselors", "20,378", "4.3"),
    ("7", "Sales Representatives (Services)", "18,636", "3.9"),
    ("8", "Sales Reps (Wholesale/Manufacturing)", "16,522", "3.4"),
    ("9", "Credit Authorizers & Clerks", "12,563", "2.6"),
    ("10", "Bill & Account Collectors", "9,202", "1.9"),
]
for rank, name, count, share in onet_data:
    y -= 0.015
    ax.text(rc1 + 0.015, y, rank, fontsize=9, family=FONT, color=TEXT_C, ha='center')
    ax.text(rc2, y, name, fontsize=9, family=FONT, color=TEXT_C)
    ax.text(rc3, y, count, fontsize=9, family=FONT, color=TEXT_C, ha='center')
    ax.text(rc4, y, share, fontsize=9, family=FONT, color=TEXT_C, ha='center')

y -= 0.012
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=0.8)

# ═════════════════════ PANEL E: POSTING VOLUME BY YEAR ═════════════════════
y -= 0.018
ax.text(0.045, y, "Panel E: Annual Posting Volume", fontsize=11, weight='bold', style='italic', family=FONT, color=BLUE_C)

year_data = [("2020", "473", "0.1"), ("2021", "36,260", "7.6"), ("2022", "51,250", "10.7"),
             ("2023", "74,443", "15.5"), ("2024", "88,082", "18.4"), ("2025", "152,903", "31.9"),
             ("2026", "75,688", "15.8")]

# Display years in a compact row format
y -= 0.018
yr_x_start = 0.07
yr_spacing = 0.125
ax.text(yr_x_start, y, "Year:", fontsize=9.5, weight='bold', family=FONT, color=TITLE_C)
for i, (yr, cnt, sh) in enumerate(year_data):
    ax.text(yr_x_start + 0.08 + i * yr_spacing, y, yr, fontsize=9.3, weight='bold', family=FONT, color=TITLE_C, ha='center')

y -= 0.016
ax.text(yr_x_start, y, "Count:", fontsize=9.3, family=FONT, color=TITLE_C)
for i, (yr, cnt, sh) in enumerate(year_data):
    ax.text(yr_x_start + 0.08 + i * yr_spacing, y, cnt, fontsize=9.3, family=FONT, color=TEXT_C, ha='center')

y -= 0.016
ax.text(yr_x_start, y, "Share:", fontsize=9.3, family=FONT, color=TITLE_C)
for i, (yr, cnt, sh) in enumerate(year_data):
    ax.text(yr_x_start + 0.08 + i * yr_spacing, y, f"{sh}%", fontsize=9.3, family=FONT, color=TEXT_C, ha='center')

# Bottom rule
y -= 0.014
ax.plot([0.04, 0.96], [y, y], color=LINE_C, lw=2.0)

# Notes
y -= 0.018
note_lines = [
    r"$\bf{Notes:}$ This table summarizes the job advertisement sample underlying the Credential Intensity Index (CII) construction.",
    r"Job advertisements are sourced from a comprehensive Indian job portal and matched to 123 BSE-listed financial institutions via",
    r"unique company identifiers ($\text{rc\_id}$). After deduplication (removing 255,743 duplicate postings), 38,764 unique job",
    r"advertisements are retained for feature extraction and CII computation. Seniority levels range from 1 (Entry/Intern) to 7",
    r"(Executive/VP). Job families are algorithmically mapped to standardized role labels; O*NET occupation codes provide the",
    r"international occupational classification used for within-role $z$-score standardization of credential requirements.",
    r"97.6% of posted salary values are algorithmically imputed by the platform, not disclosed by the hiring institution.",
]
for n_line in note_lines:
    y -= 0.014
    ax.text(0.045, y, n_line, fontsize=8.5, family=FONT, color=MUTED_C, va='top')

plt.savefig('regression_output/table1_summary_statistics.png', facecolor=fig.get_facecolor(), edgecolor='none')
plt.close()
print("Saved table1_summary_statistics.png")
