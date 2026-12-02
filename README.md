# Distillation Column Sizing Calculator

Sieve-tray sizing of the two distillation columns in Ella's capstone IPA plant
(CENG 124B, Group B07, SPR 2026): the low-pressure column (LPC, 0.2 bar,
46 stages) and the high-pressure column (HPC, 8 bar, 50 stages), which form
the dual-column pressure-swing train that breaks the IPA-water azeotrope.

## Files

| File | What it is |
| --- | --- |
| `distillation_column_sizing.xlsx` | The calculator. Sheets: **Inputs**, **Calculations**, **Results**, **Worked example**. |
| `validate_sizing.py` | Independent Python recomputation of every key result, compared against the LibreOffice-recalculated workbook. Run with `python3 validate_sizing.py`. |
| `README.md` | This file. |

## Source

- **CENG 124B final report, Group B07, SPR 2026**, "Design and Simulation of an
  Isopropanol (IPA) Production Plant" (`submission_416061622_0_s2ty.pdf`).
  Flows from Table 4 (Zone 4 mass balance, report p.11, MT/yr at 8000 h/yr);
  stage counts, feed stages, reflux ratios and duties from Table 5 (Unit
  Operations Summary, report p.12); diameters and heights from Sizing and
  Materials (report p.18).
- **Properties not in the report** are estimates, labelled as such on the
  Inputs sheet. Water density, surface tension and latent heat are from steam
  tables (IAPWS): water at 60 °C, rho 983 kg/m3, sigma 66.2 mN/m, lambda
  42.9 kJ/mol. IPA latent heats use the Watson correlation with the normal
  boiling point value 39.9 kJ/mol. IPA-water surface tensions use the mixture
  data of Vazquez, Alvarez and Navaza, *J. Chem. Eng. Data* 1995, 40(3),
  611-644, and pure IPA 21.7-23.0 mN/m at 20 °C. Section temperatures are
  estimates (LPC top 55 °C, bottom 60 °C; HPC top 150 °C, bottom 155 °C).

## Method

Each column is split into a top (rectifying) and a bottom (stripping) section,
because the vapor and liquid traffic differ across the feed. Vapor and liquid
molar flows come from the reflux ratio, the distillate and the feed thermal
condition q, computed from the feed subcooling: q = 1 + cp(T_feedstage -
T_feed)/lambda.

- **Flooding, Fair's correlation.** Flow parameter F_LV = (L/V)·sqrt(rho_V/rho_L)
  on a mass basis, per liquid pass. Capacity factor from the Lygeros and
  Magoulas fitted form (Perry's Chemical Engineers' Handbook, Eq. 14-91):
  C_SBf = 0.0105 + 8.127e-4·(TS^0.755)·exp[-1.463·F_LV^0.842], TS in mm.
  Flooding velocity U_nf = C_SBf·(sigma/20)^0.20·sqrt((rho_L - rho_V)/rho_V).
  Design at 80% of flood. Net area = vapor volume flow / design velocity;
  total area adds the downcomer area; the column diameter is the larger of the
  two section diameters, rounded up to 0.1 m.
- **Weeping, Eduljee 1959** (via Sinnott, Coulson and Richardson Vol. 6):
  U_min = [K2 - 0.9(25.4 - d_h)]/sqrt(rho_V), d_h in mm, rho_V in kg/m3, with
  K2 read from the weep-point chart against clear liquid depth (h_w + h_ow),
  linearised between the anchors (49 mm, 30.0) and (87.25 mm, 30.8). Checked
  at 70% turndown.
- **Entrainment, Fair 1996** (Perry's Eq. 14-99, median constants):
  ln psi = -3.2108 - 8.9049·Phi + 11.6291·Phi^2, Phi = fractional approach to
  flood. Limit psi <= 0.1 mol/mol.
- **Crest over weir, Francis formula:** h_ow = 750·(L_w/(rho_L·l_w))^(2/3) mm,
  L_w in kg/s per pass, l_w = 0.77·D.
- **Tray pressure drop, Sinnott:** h_d = 51·(U_h/C_o)^2·(rho_V/rho_L) mm liquid,
  h_r = 12500/rho_L mm, h_t = h_d + (h_w + h_ow) + h_r.
- **Downcomer backup, Sinnott:** h_b = h_w + h_ow + h_t + h_uw,
  h_uw = 166·(L_w/(rho_L·A_da))^2 mm, limit h_b < 0.5·(t_s + h_w). Residence
  time t_r = A_d·h_b/Q_L, limit >= 3 s.
- **Column height:** (N - 1) x tray spacing + 1.0 m top disengagement + 1.5 m
  bottom sump.
- **Duties:** condenser Q = V_top·lambda_top/3.6 kW; reboiler Q = V'_bottom·
  lambda_bottom/3.6 kW, with V' the boilup below the feed.

Standard tray design values follow Sinnott / Perry's: weir height 50 mm, hole
diameter 5 mm, hole area fraction 0.10, orifice coefficient 0.84, downcomer
area fraction 0.12 per pass, apron clearance 40 mm.

## Design basis

| Quantity | LPC | HPC |
| --- | --- | --- |
| Pressure (top) | 0.2 bar | 8 bar |
| Stages / feed stage | 46 / 28 | 50 / 14 |
| Reflux ratio | 4 (Table 5) | 8 (Table 5) |
| Feed, kmol/h | 15,915.4 (water 15,811.0, IPA 86.33, propylene 13.25, propane 4.85) | 121.4 (= LPC distillate) |
| Feed temperature | 25 °C | 55 °C (estimate) |
| Feed thermal condition q | 1.058 | 1.410 |
| Distillate, kmol/h | 121.4 (IPA 86.09, water 17.3, propylene 13.25, propane 4.85) | 7.0 (propylene 6.10, propane 1.15, water 0.09, IPA -0.24*) |
| Bottoms, kmol/h | 15,794.0 (water 15,793.8, IPA 0.24) | 114.4 (IPA 86.33, water 17.21, propylene 7.15, propane 3.70) |
| Vapor flow top / bottom, kmol/h | 607.0 / 1,530.0 | 63.0 / 112.8 |
| Liquid flow top / bottom, kmol/h | 485.6 / 17,324.1 | 56.0 / 227.2 |
| Top section: T / MW / rho_L / sigma / lambda | 55 °C / 51.6 / 820 kg/m3 / 21 mN/m / 38.7 kJ/mol | 150 °C / 38.0 / 730 kg/m3 / 15 mN/m / 35.0 kJ/mol |
| Bottom section: T / MW / rho_L / sigma / lambda | 60 °C / 18.0 / 983 kg/m3 / 66.2 mN/m / 42.9 kJ/mol | 155 °C / 60.1 / 650 kg/m3 / 12 mN/m / 31.5 kJ/mol |
| Tray spacing / design % of flood | 0.6 m / 80% | 0.6 m / 80% |

\* The HPC distillate IPA flow is -0.24 kmol/h because the report's Table 4
balance does not close (see "Report inconsistencies" below). The distillate
total, 7.0 kmol/h, is the difference of the two totals and is used for sizing.

## Results (base case)

| Quantity | LPC | HPC |
| --- | --- | --- |
| Column diameter (chosen) | **3.3 m** (required 2.87 m top, 3.30 m bottom) | **0.8 m** (required 0.42 m top, 0.76 m bottom) |
| Governing section | Bottom | Bottom |
| % of flood at chosen diameter, top / bottom | 60.5% / 79.8% | 21.6% / 71.4% |
| Tray-stack height / total height | 27.0 m / **29.5 m** (report 26.82 m) | 29.4 m / **31.9 m** (report 29.26 m) |
| Weeping at 70% turndown, top / bottom | PASS / PASS | **FAIL / FAIL** |
| Entrainment psi, top / bottom | 0.013 / 0.054 (limit 0.1) | 0.010 / 0.026 (limit 0.1) |
| Tray drop h_t, top / bottom | 123.7 / 220.8 mm liquid | 79.6 / 122.8 mm liquid |
| Column total pressure drop / bottom pressure | 67.3 kPa / 0.87 bar | 36.4 kPa / 8.36 bar |
| Downcomer backup, top / bottom | 191.7 / **475.4 mm** (limit 325 mm) | 138.8 / 215.7 mm |
| Downcomer check, top / bottom | PASS / **FAIL** | PASS / PASS |
| Downcomer residence time, top / bottom | 23.2 / 5.5 s | 10.3 / **2.2 s** (limit 3 s) |
| Condenser duty, calculated / report | 6,525 / 6,644 kW | 613 / 601 kW |
| Reboiler duty, calculated / report Table 5 / brief | 18,233 / 28,832 / 4,800 kW | 987 / 1,155 / 1,200 kW |

### What the checks found

- **LPC downcomer fails at one liquid pass.** The bottom section carries
  86.6 kg/s of liquid, so the crest is 80 mm and the backup is 475 mm against
  a 325 mm limit. Two-pass trays alone are not enough (about 355 mm, because
  the smaller active area raises the dry tray drop); two passes plus a 14%
  hole area brings the backup to 291 mm, inside the limit. Set those two
  inputs on the Inputs sheet to see it.
- **HPC weeps at turndown.** The top section carries very little vapor
  (0.077 m3/s), so the hole velocity is 2.01 m/s at design and 1.41 m/s at
  70% turndown, below the 4.03 m/s weep velocity. The column is flood-sized
  by its bottom section, so the diameter cannot be shrunk to fix the top.
  A 4.5% hole area passes at design rate but still weeps at 70% turndown, so
  the practical fix is valve trays on the top section, or a narrower turndown.
- **HPC downcomer residence time fails at one pass** (2.2 s vs 3 s on the
  bottom section); two-pass trays fix it (4.0 s).
- **Report diameters on this basis:** the report LPC diameter of 3.83 m runs
  at 59% of flood on the bottom section (conservative); the report HPC
  diameter of 0.63 m runs at 115% of flood on the bottom section (flooding).
  The difference is the feed subcooling: with a saturated feed (q = 1) the
  report HPC diameter would run at about 70% of flood, so the report sizing
  is consistent with a saturated-feed assumption and this workbook with a
  subcooled feed.

## Checks

`validate_sizing.py` recomputes every key result in Python from the inputs
read out of the workbook, recalculates the workbook with LibreOffice, and
compares. Tolerances: 2% relative, 0.5 percentage points absolute on flooding
%. Result: **222 passed, 0 failed.** The two condenser duties also check
against the report within 2% (LPC -1.8%, HPC +1.9%), which validates the flow
basis and the reflux ratios of 4 and 8.

## Report inconsistencies flagged

These are disagreements between sources inside the report or the task brief,
not errors in this workbook. Each one is shown on the Inputs or Results sheet
so the assumption is visible.

1. **Reflux ratios.** The task brief / resume say 1 (LPC) and 6 (HPC); Table 5
   says 4 and 8. The condenser-duty check supports Table 5: with RR = 4 the
   LPC condenser is 6,525 kW against the reported 6,644 kW; with RR = 1 it
   would be about 2,600 kW. This workbook uses Table 5.
2. **LPC reboiler duty.** Table 5 says 28,832 kW, the brief says 4,800 kW, and
   the energy balance from the stream data gives 18,233 kW. The brief value
   is physically impossible: a 4.8 MW reboiler cannot sustain a 6.6 MW
   condenser with a 25 °C feed. Table 5 is 58% above the balance; the reason
   is not in the report.
3. **HPC distillate.** The brief says 30 kmol/h, but the balance gives 7.0
   kmol/h: the LPC distillate is 121.4 kmol/h and the IPA product is 114.4
   kmol/h. A 30 kmol/h distillate would need a 144.4 kmol/h feed. The
   condenser-duty check supports 7.0 kmol/h (613 kW vs the reported 601.3 kW;
   30 kmol/h would give about 2,600 kW).
4. **Table 4 section balance does not close.** Outputs sum to 2,321,098.6 MT/yr
   against a feed of 2,326,359.2 MT/yr (gap 5,260.6 MT/yr), and IPA out
   (41,620.4 MT/yr) exceeds IPA in (41,505.5 MT/yr) by 114.9 MT/yr: the
   114.9 MT/yr of IPA in stream 14 (wastewater) also appears in the product.
   That is why the HPC distillate IPA flow is -0.24 kmol/h.
5. **Report p.17** claims stream 14 (LPC bottoms) was re-routed to feed the
   HPC and calls the HPC "25.0 bar". That contradicts Table 4, which labels
   stream 14 Waste Water, and the 8 bar HPC pressure; the 25.0 bar is the
   product stream pressure after pumping. Not used.
6. **Report heights** (26.82 m LPC, 29.26 m HPC) match the tray stack alone,
   (N - 1) x 0.6 m; the totals here add 1.0 m top disengagement and 1.5 m sump.

## Assumptions and limits

- **Estimated, not measured:** section temperatures, liquid densities, surface
  tensions and latent heats (see Source above). The flows, stage counts, feed
  stages, reflux ratios and report duties come from the report.
- The liquid molecular weight is taken as the section value for the whole
  section (top: distillate composition; bottom: bottoms composition); the
  composition really changes tray by tray.
- Vapor density is ideal-gas; at 8 bar and 150 °C the compressibility factor
  of IPA is close to 1, so the error is small, but it is an approximation.
- Weir length uses the chord approximation l_w = 0.77·D; the active-area
  formula for multi-pass trays, A_a = A_t·(1 - (passes + 1)·f_dc), is the
  standard single-pass relation extended by one calming zone per extra pass.
- The K2 weep constant is a linear interpolation of the Eduljee chart between
  the anchors (49 mm, 30.0) and (87.25 mm, 30.8).
- No system (foaming) factor is applied to the flooding correlation; IPA-water
  is not strongly foaming, but a foaming system would need a derating.
- **Not covered:** detailed tray mechanical design (tray thickness, supports,
  weir and downcomer geometry beyond the checks above), column shell and
  internals mechanical design, relief and control, cost estimation, rigorous
  VLE (the MATLAB distillation simulator covers the VLE and the stage count),
  and any dynamic or turndown study beyond the 70% weeping check.

## How to reuse it

Change any yellow input on the Inputs sheet and the whole sizing re-runs: try
a different tray spacing (0.45 m or 0.75 m), a different design % of flood,
two liquid passes on the LPC, or a smaller hole area fraction on the HPC. The
Results sheet summarises the outcome and the Calculations sheet shows every
step. Do not overwrite the formula cells; if a check turns red, the note in
column F says which quantity is out of range.
