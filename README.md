# Distillation Column Sizing Calculator

I led the distillation section of my capstone, a 40,000 MT/yr isopropanol plant. My part was a two-column pressure-swing train that breaks the IPA-water azeotrope: a low-pressure column (LPC, 0.2 bar, 46 stages) and a high-pressure column (HPC, 8 bar, 50 stages). I built this workbook to size both columns myself with sieve trays and check whether they would actually run.

## Files

- `distillation_column_sizing.xlsx`: the calculator (Inputs, Calculations, Results, Worked example)
- `validate_sizing.py`: a Python script I use to recompute every key result and compare it with the workbook. 222 checks pass.

## Where my numbers come from

Flows, stage counts, feed stages, reflux ratios, and duties are from my team's capstone report. The plant runs 8,000 h/yr.

Properties that were not in our report are estimates, and I labeled them on the Inputs sheet. Water density, surface tension, and latent heat are from steam tables. IPA latent heats use the Watson correlation. IPA-water surface tensions use published mixture data. Section temperatures are my estimates (LPC top 55 C, bottom 60 C, HPC top 150 C, bottom 155 C).

## Method

I split each column into a top and bottom section because the vapor and liquid traffic changes across the feed. Vapor and liquid flows come from the reflux ratio, distillate, and feed thermal condition q, which I compute from the feed subcooling.

- **Flooding:** Fair's correlation, design at 80% of flood. Column diameter is the larger of the two section diameters, rounded up to 0.1 m.
- **Weeping:** Eduljee correlation, checked at 70% turndown.
- **Entrainment:** Fair correlation, limit psi at most 0.1 mol/mol.
- **Crest over weir:** Francis formula.
- **Tray pressure drop and downcomer backup:** Sinnott method. Backup limit is half of tray spacing plus weir height, and downcomer residence time has to be at least 3 s.
- **Height:** (N - 1) x tray spacing, plus 1.0 m top disengagement and 1.5 m bottom sump.
- **Duties:** condenser and reboiler from vapor flow times latent heat.

Tray design values follow Sinnott and Perry's: weir height 50 mm, hole diameter 5 mm, hole area fraction 0.10, orifice coefficient 0.84, downcomer area fraction 0.12 per pass, apron clearance 40 mm.

## Design basis

| Quantity | LPC | HPC |
|---|---|---|
| Pressure (top) | 0.2 bar | 8 bar |
| Stages / feed stage | 46 / 28 | 50 / 14 |
| Reflux ratio | 4 | 8 |
| Feed, kmol/h | 15,915.4 | 121.4 |
| Feed temperature | 25 C | 55 C (my estimate) |
| q | 1.058 | 1.410 |
| Distillate, kmol/h | 121.4 | 7.0 |
| Bottoms, kmol/h | 15,794.0 | 114.4 |
| Tray spacing / design % of flood | 0.6 m / 80% | 0.6 m / 80% |

## My results

| Quantity | LPC | HPC |
|---|---|---|
| Diameter I chose | 3.3 m | 0.8 m |
| Governing section | Bottom | Bottom |
| % of flood, top / bottom | 60.5% / 79.8% | 21.6% / 71.4% |
| Total height | 29.5 m | 31.9 m |
| Weeping at 70% turndown | Pass | Fail, top and bottom |
| Entrainment psi, top / bottom | 0.013 / 0.054 | 0.010 / 0.026 |
| Downcomer backup, top / bottom | 191.7 / 475.4 mm (limit 325) | 138.8 / 215.7 mm |
| Downcomer residence time | 23.2 / 5.5 s | 10.3 / 2.2 s (limit 3 s) |
| Condenser duty, mine / report | 6,525 / 6,644 kW | 613 / 601 kW |
| Reboiler duty, mine | 18,233 kW | 987 kW |

### What my checks found

This is the part I learned the most from. Three checks failed, and each one has a fix:

- **My LPC downcomer fails with one liquid pass.** The bottom section carries 86.6 kg/s of liquid, so backup is 475 mm against a 325 mm limit. Two-pass trays alone are not enough. Two passes plus 14% hole area brings backup to 291 mm, inside the limit. I can set those two inputs and watch it pass.
- **My HPC weeps at turndown.** The top section has very little vapor, so hole velocity is below the weep velocity at 70% rate. I cannot shrink the diameter because the bottom section sizes the column. My practical fix is valve trays on the top section, or a narrower turndown range.
- **My HPC downcomer residence time fails** at 2.2 s against a 3 s limit. Two-pass trays fix it at 4.0 s.

I also compared my diameters with our report. Our report LPC diameter of 3.83 m runs at 59% of flood, so it is conservative. Our report HPC diameter of 0.63 m runs at 115% of flood on my basis, which would flood. The difference is feed subcooling. With a saturated feed, our report diameter runs at about 70% of flood, so our sizing was consistent with a saturated feed and mine is consistent with a subcooled feed. I think that is the honest way to explain it.

## Numbers in our report I had to think about

1. **LPC reboiler duty.** Our report table says 28,832 kW. My energy balance from the stream data gives 18,233 kW. I use 18.2 MW. A 4.8 MW reboiler, which appears in one summary, cannot sustain a 6.6 MW condenser with a 25 C feed, so that value cannot be right.
2. **Mass balance.** Our stream table does not fully close. Outputs are 5,260.6 MT/yr short of inputs, and IPA out exceeds IPA in by 114.9 MT/yr. That is why one component flow in my basis is slightly negative. I kept the printed flows and flagged it.
3. **Heights.** Our report heights match the tray stack alone. My totals add top disengagement and bottom sump, so mine are taller.

My condenser duties check against our report within 2% (LPC -1.8%, HPC +1.9%), which tells me my flow basis and reflux ratios are right.

## Limits

My section temperatures, densities, surface tensions, and latent heats are estimates, not measurements. I use one liquid molecular weight per section, ideal-gas vapor density, and no foaming factor. I did not cover tray mechanical design, shell design, relief, control, or cost. My MATLAB simulator covers the VLE and stage count side.

## How I use it

I change the yellow inputs and the whole sizing reruns. I like trying tray spacing 0.45 m or 0.75 m, a different percent of flood, two liquid passes on the LPC, or a smaller hole area on the HPC. Results summarizes the outcome and Calculations shows every step. I do not overwrite the formula cells. If a check turns red, the note next to it says which quantity is out of range.
