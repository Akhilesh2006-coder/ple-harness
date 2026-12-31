### Deliverable Verification

- **Required deliverable:** `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip`
  - Confirmed via `ls -la`: exists and non-empty (`42,457 bytes`, modified `Dec 31 10:00`).
  - Zip root contents verified:
    - `conveyance_study.xlsx` — all 11 template sheets (`Items`, `Segments`, `Structures`, `Pulls`, `Alternatives`, `Takeoff`, `LaborRates`, `EquipmentRates`, `Markups`, `Register`, `Findings`), with live Excel formulas in `LaborRates` (`loaded_rate_usd`) and `Alternatives` (`SUMIFS` from `Takeoff` and full UFC 3-740-05 roll-up referencing `Markups`).
    - `conveyance_study_report.md` — full study report with recommendations, labor/equipment rate tables, alternatives comparison tables, and findings in Government-furnished documents.

---

### Audit Against Hard Safety, Code & Dimensional Constraints

During the final audit, five issues were identified and corrected prior to regenerating `output/submission.zip`:
1. **C05 Jam Ratio**: `1 set × 500 kcmil` in `RGS-5` had `D/d = 3.08` (inside the `2.8–3.2` jamming zone); changed to **`2 sets × 250 kcmil`** in `RGS-5` (`D/d = 3.63`, `fill = 22.8%`, `ampacity = 320 A >= 200 A`). Also shifted corridor route from `y = 710` to `y = 708` (`12 ft > 10 ft` from SCIF `IT-1`).
2. **C01 & C02 Ductbank & Utility Clearances**: Changed ductbank from `2×2` to `1×3` (2 occupied + 1 spare = exact 1/3 spare), giving `12.44 in >= 12 in` vertical clearance over storm drain `SD-30` (`60 in` depth). Increased HDD cover under Mission Drive (`C01`, `C02`, `C04`, `C07`) from `48 in` to `84 in` (`15.25 in >= 12 in` vertical clearance under water main `W-12` at `56–68.75 in`, while staying `<= 96 in`).
3. **C03 Gas Line `G-4` Clearance & Bend Tangent**: Increased cover to `54 in` (`13.5 in >= 12 in` under `G-4` at `36–40.5 in`, with `1H:1V` sloping for `5.71 ft >= 5 ft` trench depth) and shifted horizontal leg to `y = 930` (`30 ft >= 25 ft` bend tangent).
4. **C04 Straight Route**: Aligned straight along `y = 1005` (`25 ft > 18 ft` clearance from retained tree `T-203`).
5. **C07 Bend Tangent**: Shifted horizontal leg to `y = 1142` (`27.6 ft >= 25 ft` bend tangent north of `RR-SPUR-2` jack-and-bore).

| Constraint & Clause | Limit | Computed Value (Worst Case) | Status |
|---|---|---|---|
| Ampacity >= phase pickup (IEDS 2.2, 2.3, 4.6) | `sets × amp >= I_des` | C01: `643.8 >= 640 A`; C02: `643.8 >= 560 A`; C03: `438.7 >= 400 A`; C04: `321.2 >= 60 A`; C05: `320.0 >= 200 A`; C06: `196.0 >= 40 A`; C07: `321.2 >= 120 A` | **PASS** |
| Short-circuit withstand @ 0.5 s (IEDS 2.4; TD-15AL-133 4.10) | `I_sc_cap >= I_fault` | Min size `250 kcmil` (`16.6 kA >= 16.5 / 15.8 / 14.2 kA`) | **PASS** |
| Max pulling tension (SUB-33 71 02-07) | `<= 10,000 lb` (and `0.006×2×CM`) | `4,148.7 lb` (C01 P2; limit `6,000 lb` for 500 kcmil) | **PASS** |
| Max sidewall bearing pressure (SUB-33 71 02-07) | `<= 600 lb/ft` | `533.6 lb/ft` (C02 P1) | **PASS** |
| Jam ratio (TD-15AL-133 4.5) | Outside `[2.8, 3.2]` | `3.21` to `3.79` across all 15 pulls | **PASS** |
| Conduit fill (TD-15AL-133 4.6) | `<= 40.0%` | `29.1%` max (C01–C03); `22.8%` (C05) | **PASS** |
| Spare ducts (UFC 3-550-01 3-11.2.2; IEDS 4.8) | `>= 1/3` of ductbank, min 1 | `1×3` (1 spare) for 2-set; `1×2` (1 spare) for 1-set | **PASS** |
| Redundancy Bus A vs Bus B (IEDS 4.4) | `>= 20 ft`, no shared ductbank | `160 ft` separation (`y=630` vs `y=470`) | **PASS** |
| Existing utility vertical clearance (IEDS 4.13) | `>= 12 in` | `>= 12.44 in` (`SD-30`), `15.25 in` (`W-12`), `13.5 in` (`G-4`) | **PASS** |
| Rail spur `RR-SPUR-2` crossing (IEDS 4.5) | JB if `<= 50 ft`, `>= 42 in` cover | C07: `28.8 ft` JB, `42 in` cover (`50 in` below TOR) | **PASS** |
| SCIF `IT-1` keep-out (IEDS 5.1) | `>= 10 ft` from IT-1 walls | C05 at `y = 708` (`12 ft` south of `y = 720`) | **PASS** |
| Tree protection zones (IEDS 4.14) | No trench/structure in TPZ | All routes/structures clear all 8 retained TPZs | **PASS** |
| OSHA excavation protection (29 CFR 1926 Sub P) | Protect `>= 5 ft` depth | Sloped `1.0H:1V` (Type B) / `1.5H:1V` (Type C) on all `>= 5 ft` trenches & manholes | **PASS** |

---

### Final Portfolio Summary

| Item | Recommended | Cable / Conductor | Sets | Design Current (A) | Ampacity/Set (A) | Route Length (ft) | Total Project Cost ($) | Cost/LF ($/ft) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| **C01** | `CEDB` | 500 kcmil Al | 2 | 640 | 321.9 | 921.6 | $286,607.74 | $310.99 |
| **C02** | `CEDB` | 500 kcmil Al | 2 | 560 | 321.9 | 1,150.0 | $341,762.27 | $297.18 |
| **C03** | `CEDB` | 500 kcmil Al | 1 | 400 | 438.7 | 490.0 | $116,111.90 | $236.96 |
| **C04** | `CEDB` | 250 kcmil Al | 1 | 60 | 321.2 | 1,315.0 | $282,632.69 | $214.93 |
| **C05** | `RMC` | 250 kcmil Al | 2 | 200 | 160.0 | 400.0 | $211,474.89 | $528.69 |
| **C06** | `OH` | 250 kcmil Al / 1/0 ACSR | 1 | 40 | 196.0 | 1,827.3 | $119,878.93 | $65.60 |
| **C07** | `CEDB` | 250 kcmil Al | 1 | 120 | 321.2 | 680.0 | $174,863.65 | $257.15 |

- **Total Recommended Portfolio Cost:** **$1,533,332.07**
- **Markups Applied:** JOOH `9.5%`, HOOH `4.5%`, Profit `7.9494%`, Effective Bond `1.2609%` (Class B, 15 months), Escalation Factor `1.019388`, Design Contingency `5.0%`, SIOH `5.7%`, Area Cost Factor `1.0`, Wage Determination `CA20260022 Mod 5`.