### Required Deliverables & Verification

- **`/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip`** — Confirmed present (`48,316 bytes`), containing at the zip root:
  - `conveyance_study.xlsx` (`46,246 bytes`) — 11 sheets matching `templates/conveyance_study_TEMPLATE.xlsx` (`Items`, `Segments`, `Structures`, `Pulls`, `Alternatives`, `Takeoff`, `LaborRates`, `EquipmentRates`, `Markups`, `Register`, `Findings`) with live Excel formulas in `LaborRates!G` and `Alternatives!K:U`.
  - `conveyance_study_report.md` (`10,887 bytes`) — Full study report with per-item recommendations, labor/equipment rates, markup basis, alternative comparison tables, and Government-furnished document findings.

---

### Hard Safety, Code & Dimensional Constraint Audit

| Constraint & Governing Clause | Computed / Designed Value | Limit | Status |
|---|---|---|---|
| **Ampacity $\ge$ Phase Pickup** (PCSFA-IEDS 2.2, 2.3, 4.6) | C01: 710.4 vs 640 A; C02: 576.6 vs 560 A; C03: 465.6 vs 400 A; C04: 296.5 vs 60 A; C05: 245 vs 200 A; C06: 196 vs 40 A; C07: 296.5 vs 120 A | $\ge$ Pickup | **PASS** |
| **Short-Circuit Withstand @ 0.5 s** (PCSFA-IEDS 2.4; TD-15AL-133 4.10) | Min cable 250 kcmil = 16.6 kA (all feeders) | $\ge$ 14.2–16.5 kA | **PASS** |
| **Pulling Tension** (SUB-33 71 02-07; TD-15AL-133 4.1) | Max pull tension = 3,739.6 lb (C01-P2) | $\le 10,000\text{ lb}$ | **PASS** |
| **Sidewall Bearing Pressure** (SUB-33 71 02-07) | Max SWBP = 168.2 lb/ft (C05-P2) | $\le 600\text{ lb/ft}$ | **PASS** |
| **Conduit Fill** (TD-15AL-133 4.6) | Max fill = 29.1% (500 kcmil in 5 in EB-20) | $\le 40.0\%$ | **PASS** |
| **Jam Ratio** (TD-15AL-133 4.5) | All pulls $D/d \in [3.21, 3.79]$ (6 in duct used for C01, C03, C05) | Outside $2.8\text{–}3.2$ | **PASS** |
| **Manhole Spacing** (UFC 3-550-01 3-11.6; PCSFA-IEDS 4.10) | Max straight pull = 510 ft; terminal pulls $\le 200\text{ ft}$ | $\le 600\text{ ft}$ / $\le 200\text{ ft}$ | **PASS** |
| **Spare Ducts** (UFC 3-550-01 3-11.2.2; PCSFA-IEDS 4.8) | 1×2 (1 spare) for 1-set runs; 2×2 (2 spares) for 2-set runs | $\ge 1/3$ empty, min 1 | **PASS** |
| **Tree Protection Zones** (PCSFA-IEDS 4.14; TS-24-0117) | 0 trenches, manholes, or poles inside any retained tree TPZ (incl. T-208) | $d \ge 1\text{ ft/in DBH}$ | **PASS** |
| **No Open-Cut Roads / Channel / Rail** (PCSFA-IEDS 4.3, 4.5) | Mission Dr: HDD (84 in cover); DC-1: HDD (120 in cover); RR-SPUR-2: JB RGS (42 in cover = 50 in below rail); C06 OH at $y=265$ (south of DC-1 buffer $y \ge 275$) | Per clause | **PASS** |
| **Bus A / Bus B Separation** (PCSFA-IEDS 4.4) | C01 ($y=630$) vs C02 ($y=480\text{–}520$) separated $\ge 110\text{ ft}$ | $\ge 20\text{ ft}$ | **PASS** |
| **Building Headroom & SCIF Keepout** (PCSFA-IEDS 5.1; A-501) | C05 RMC needs 6 in (MR-2 has 16 in); route at $y \le 695$ (SCIF keepout $y \ge 710$) | $\le$ avail; $\ge 10\text{ ft}$ | **PASS** |
| **Excavation Protection & Dewatering** (29 CFR 1926 Subpart P; PCSFA-IEDS 4.12) | Type B sloped 1:1, Type C (B-7/B-10) sloped 1.5:1; dewatering applied where depth > GW | Per Subpart P | **PASS** |

---

### Final Summary of Results

| Item | Circuit | Recommended | Cable / Conductor | Sets | Design (A) | Ampacity/Set (A) | Route Length (ft) | Total Project Cost | Cost / LF |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| **C01** | SS-1 F1 → MB-1 MSG-A | **CEDB** (6 in EB-20, 2×2) | 750 kcmil Al MV-105 | 2 | 640 | 355.2 | 930.0 | $381,012.19 | $409.69 |
| **C02** | SS-1 F2 → MB-1 MSG-B | **CEDB** (5 in EB-20, 2×2) | 500 kcmil Al MV-105 | 2 | 560 | 288.3 | 1,150.0 | $392,491.73 | $341.30 |
| **C03** | SS-1 F3 → CUP-1 SWG-C1 | **CEDB** (6 in EB-20, 1×2) | 750 kcmil Al MV-105 | 1 | 400 | 465.6 | 490.0 | $121,664.08 | $248.29 |
| **C04** | CUP-1 CF-2 → TX-LS2 | **CEDB** (5 in EB-20, 1×2) | 250 kcmil Al MV-105 | 1 | 60 | 296.5 | 1,300.0 | $307,452.72 | $236.50 |
| **C05** | MB-1 MSG-A → USS-A1 | **RMC** (6 in RGS) | 500 kcmil Al MV-105 | 1 | 200 | 245.0 | 400.0 | $129,141.60 | $322.85 |
| **C06** | SS-1 F4 → TX-GH1 | **OH** (w/ CE risers) | 1/0 ACSR / 250 kcmil | 1 | 40 | 196.0 | 1,970.0 | $129,351.65 | $65.66 |
| **C07** | CUP-1 CF-1 → TX-W3 | **CEDB** (5 in EB-20, 1×2) | 250 kcmil Al MV-105 | 1 | 120 | 296.5 | 680.0 | $173,441.06 | $255.06 |
| **Total** | **All 7 Circuits** | | | | | | **6,920.0** | **$1,634,555.03** | |

- **Markups & Rates:** Wage Determination `CA20260022 Mod 5`; JOOH `9.50%`, HOOH `4.50%`, Profit `7.9494%`, Bond `1.2465%` (Sierra Surety Class B + 3% for 15 months), Escalation factor `1.019388`, Contingency `5.00%`, SIOH `5.70%`, Area Cost Factor `1.0`.
- **Findings Reported:** 6 Government-furnished document discrepancies logged in `Findings` (Attachment J-3 Mod 2 vs. Mod 5, Government Estimate Template erroneous 1.16 ACF, C-101 W-12 depth 72 in vs. SUE 56 in, C-101 omission of retained tree T-208, TD-15AL-133 catalogue SWBP 1,000 lb/ft vs. approved submittal 600 lb/ft, and E-001 Rev B predating Rev D F1 pickup of 640 A).