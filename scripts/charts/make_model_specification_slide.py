# -*- coding: utf-8 -*-
"""
Generate Slide: Main Empirical Econometric Specification (Explicit Model 3)
Features:
- Exact regression equation written with ALL explicit variables matching Table 3:
  Y_{j,t}^{(k)} = \alpha_f + \gamma_t + \beta_1 CII_{j,t-1} + \beta_2 ln(Salary_{j,t-1}) + \beta_3 Seniority_{j,t-1} + \beta_4 Postings_{j,t-1} + \varepsilon_{f,t}
- Color-coded annotation callouts matching every single term
- 4 large structured cards with generous typography
- Direct mapping to publication Table 3
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import shutil

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Georgia', 'Times New Roman'],
    'font.size': 10,
    'figure.facecolor': '#fcfcfc',
})

fig = plt.figure(figsize=(22, 13), facecolor='#fcfcfc')
ax = fig.add_axes([0, 0, 1, 1])
ax.axis('off')

# ── Title & Scope Banner ────────────────────────────────────────────────
fig.text(0.5, 0.958, 'Main Econometric Specification: Precision-Weighted TWFE',
         ha='center', va='center', fontsize=23, fontweight='bold', color='#111111')

fig.text(0.5, 0.925,
         'Model 3 Specification Estimated in Table 3   •   N = 1,122 Firm-Quarters   •   G = 89 Verified Firms   •   T = 26 Fiscal Quarters',
         ha='center', va='center', fontsize=12, color='#444444', fontweight='medium')

# ── Primary Equation Banner Box ─────────────────────────────────────────
eq_box = FancyBboxPatch((0.04, 0.765), 0.92, 0.135,
                        boxstyle="round,pad=0.015,rounding_size=0.015",
                        facecolor='#ffffff', edgecolor='#2166ac', linewidth=1.8)
ax.add_patch(eq_box)

# Render EXACT Model 3 Equation with all explicit variables
eq_latex = (
    r"$Y_{j,t}^{(k)} \;\;=\;\; "
    r"\alpha_f \;\;+\;\; "
    r"\gamma_t \;\;+\;\; "
    r"\beta_1 \,\mathbf{CII}_{j,\,t-1} \;\;+\;\; "
    r"\beta_2 \,\ln(\mathbf{Salary}_{j,\,t-1}) \;\;+\;\; "
    r"\beta_3 \,\mathbf{Seniority}_{j,\,t-1} \;\;+\;\; "
    r"\beta_4 \,\mathbf{Postings}_{j,\,t-1} \;\;+\;\; "
    r"\varepsilon_{f,t}$"
)
fig.text(0.5, 0.840, eq_latex, ha='center', va='center', fontsize=21.5, fontweight='bold', color='#0b2240')

# Color-coded term labels directly below equation matching Table 3
labels = [
    (0.095, 'Satisfaction Outcome k', '#2166ac', '#eef4fc'),
    (0.200, 'Firm FE (89)', '#1f78b4', '#e8f0fe'),
    (0.285, 'Quarter FE (26)', '#33a02c', '#e8f8f0'),
    (0.415, 'Lagged CII (t-1)', '#d73027', '#fde8e8'),
    (0.575, 'Lagged Log Salary (t-1)', '#e66101', '#fef3e8'),
    (0.730, 'Seniority Level (t-1)', '#7570b3', '#f3eef8'),
    (0.850, 'Posting Volume (t-1)', '#4b5563', '#f0f0f0'),
    (0.935, 'Error', '#777777', '#f5f5f5'),
]

for x_pos, text, border_col, bg_col in labels:
    fig.text(x_pos, 0.785, text, ha='center', va='center', fontsize=9.5, fontweight='semibold', color=border_col,
             bbox=dict(boxstyle='round,pad=0.32', facecolor=bg_col, edgecolor=border_col, linewidth=1.0))

# ═══════════════════════════════════════════════════════════════════════
# 4 DETAILED ARCHITECTURE CARDS (2x2 GRID)
# ═══════════════════════════════════════════════════════════════════════

# CARD 1: Dependent Variables (Top Left)
c1 = FancyBboxPatch((0.04, 0.405), 0.445, 0.335,
                    boxstyle="round,pad=0.015,rounding_size=0.015",
                    facecolor='#ffffff', edgecolor='#b0b0b0', linewidth=1.0)
ax.add_patch(c1)

hb1 = Rectangle((0.04, 0.698), 0.445, 0.042, facecolor='#eef4fc', edgecolor='#b0b0b0', linewidth=1.0)
ax.add_patch(hb1)
fig.text(0.055, 0.719, '1. Dependent Variables: Workplace Satisfaction (AmbitionBox)',
         ha='left', va='center', fontsize=13, fontweight='bold', color='#1a3a60')

text_c1 = (
    r"• $\mathbf{Y_{j,t}^{(k)}} \in [1.0, 5.0]$: Average employee satisfaction rating for firm $j$ in quarter $t$." + "\n"
    r"• Sourced from $\mathbf{267,199}$ verified reviews across 8 distinct dimensions:" + "\n"
    r"   (1) Overall Company Rating ($\mu = 3.74$)  — Primary composite benchmark" + "\n"
    r"   (2) Job Security ($\mu = 3.68$)              — Strongest effect ($\beta_1 = -0.1091^{**},\; p = 0.012$)" + "\n"
    r"   (3) Promotions & Career Growth ($\mu = 3.28$) — Lowest rated dimension overall" + "\n"
    r"   (4) Company Culture ($\mu = 3.53$)" + "\n"
    r"   (5) Work Satisfaction ($\mu = 3.46$)" + "\n"
    r"   (6) Work-Life Balance ($\mu = 3.60$)" + "\n"
    r"   (7) Salary & Benefits ($\mu = 3.53$)" + "\n"
    r"   (8) Skill Development ($\mu = 3.57$)" + "\n"
    r"• A separate regression is estimated for each of the 8 columns in Table 3."
)
fig.text(0.055, 0.550, text_c1, ha='left', va='center', fontsize=11, color='#222222', linespacing=1.35)


# CARD 2: Explanatory Regressors (Top Right)
c2 = FancyBboxPatch((0.515, 0.405), 0.445, 0.335,
                    boxstyle="round,pad=0.015,rounding_size=0.015",
                    facecolor='#ffffff', edgecolor='#b0b0b0', linewidth=1.0)
ax.add_patch(c2)

hb2 = Rectangle((0.515, 0.698), 0.445, 0.042, facecolor='#fde8e8', edgecolor='#b0b0b0', linewidth=1.0)
ax.add_patch(hb2)
fig.text(0.53, 0.719, '2. Variables of Interest: Stated Hiring Requirements (t - 1)',
         ha='left', va='center', fontsize=13, fontweight='bold', color='#7a1e1e')

text_c2 = (
    r"• $\mathbf{CII_{j,t-1}}$: Credential Intensity Index (Firm $j$, Quarter $t-1$)" + "\n"
    r"   - Standardized composite across 5 dimensions: Education, Experience, Skills," + "\n"
    r"     Difficulty, and Breadth (within 6-digit O*NET occupation codes)." + "\n"
    r"   - $\mathbf{H1\text{ (Main Hypothesis): }}\; \beta_1 < 0$  [SUPPORTED: 7/8 dimensions negative & sig]" + "\n"
    r"     *Credential inflation causes skill mismatch and frustration, hurting reviews.*" + "\n\n"
    r"• $\mathbf{\ln(Salary_{j,t-1})}$: Natural Log of Stated Salary (Firm $j$, Quarter $t-1$)" + "\n"
    r"   - $\mathbf{H2\text{ (Compensating Wage): }}\; \beta_2 > 0$  [NOT SUPPORTED: p = 0.22 to 0.78]" + "\n"
    r"   - Null finding explained by data reality: 97.6% of posted salaries are ML-imputed." + "\n\n"
    r"• Controls: $\mathbf{Seniority_{j,t-1}}$ (job level 1–5) and $\mathbf{Postings_{j,t-1}}$ (hiring scale)."
)
fig.text(0.53, 0.550, text_c2, ha='left', va='center', fontsize=11, color='#222222', linespacing=1.35)


# CARD 3: Two-Way Fixed Effects Identification (Bottom Left)
c3 = FancyBboxPatch((0.04, 0.045), 0.445, 0.335,
                    boxstyle="round,pad=0.015,rounding_size=0.015",
                    facecolor='#ffffff', edgecolor='#b0b0b0', linewidth=1.0)
ax.add_patch(c3)

hb3 = Rectangle((0.04, 0.338), 0.445, 0.042, facecolor='#e8f8f0', edgecolor='#b0b0b0', linewidth=1.0)
ax.add_patch(hb3)
fig.text(0.055, 0.359, '3. Identification Strategy: Two-Way Fixed Effects (TWFE)',
         ha='left', va='center', fontsize=13, fontweight='bold', color='#145228')

text_c3 = (
    r"• $\mathbf{\alpha_f}$ (Firm Fixed Effects — 89 Parameters):" + "\n"
    r"   - Controls for ALL time-invariant unobserved firm heterogeneity." + "\n"
    r"   - Absorbs permanent corporate prestige, baseline HR policies, company culture," + "\n"
    r"     headquarters geography, and historical employee satisfaction levels." + "\n"
    r"   - *Crucial: We do not compare 'good vs bad' firms; we exploit within-firm variation.*" + "\n\n"
    r"• $\mathbf{\gamma_t}$ (Time / Fiscal Quarter Fixed Effects — 26 Parameters):" + "\n"
    r"   - Controls for economy-wide macroeconomic shocks affecting all financial firms." + "\n"
    r"   - Absorbs COVID-19 lockdown phases, RBI monetary policy cycles, inflation," + "\n"
    r"     and nationwide hiring market swings across India."
)
fig.text(0.055, 0.190, text_c3, ha='left', va='center', fontsize=11, color='#222222', linespacing=1.35)


# CARD 4: Econometric Rigor & Safeguards (Bottom Right)
c4 = FancyBboxPatch((0.515, 0.045), 0.445, 0.335,
                    boxstyle="round,pad=0.015,rounding_size=0.015",
                    facecolor='#ffffff', edgecolor='#b0b0b0', linewidth=1.0)
ax.add_patch(c4)

hb4 = Rectangle((0.515, 0.338), 0.445, 0.042, facecolor='#fbf3e6', edgecolor='#b0b0b0', linewidth=1.0)
ax.add_patch(hb4)
fig.text(0.53, 0.359, '4. Econometric Rigor & Inference Safeguards',
         ha='left', va='center', fontsize=13, fontweight='bold', color='#6e3b07')

text_c4 = (
    r"• $\mathbf{1\text{-Quarter Temporal Lag }(t-1 \to t)}$:" + "\n"
    r"   - Aligns with real recruitment lifecycles: JDs posted $\to$ interviews $\to$ onboarding $\to$" + "\n"
    r"     writing reviews. Ensures hiring signals strictly pre-date employee reviews." + "\n\n"
    r"• $\mathbf{Precision\text{ Weighting (WLS)}}$:" + "\n"
    r"   - Weighted by $\ln(\text{Review Count}_{j,t} + 1)$ to down-weight noisy small-sample" + "\n"
    r"     cells and give higher statistical weight to high-precision observations." + "\n\n"
    r"• $\mathbf{Clustered\text{ Standard Errors (at Firm Level)}}$:" + "\n"
    r"   - Clustered across $G = 89$ firms to account for arbitrary within-firm serial correlation." + "\n\n"
    r"• $\mathbf{Multiple\text{ Testing Correction (Benjamini-Hochberg FDR)}}$:" + "\n"
    r"   - Adjusts $p$-values across all 8 outcomes; Job Security survives strictest bar ($q = 0.093$)."
)
fig.text(0.53, 0.190, text_c4, ha='left', va='center', fontsize=11, color='#222222', linespacing=1.35)

# Save figure
out_path = 'cii_output/slide_regression_model.png'
fig.savefig(out_path, dpi=200, bbox_inches='tight', facecolor='#fcfcfc')
plt.close(fig)

shutil.copy2(out_path, 'ppt_package/charts/slide12_regression_model.png')
print("Successfully generated exact slide12_regression_model.png matching Table 3!")
