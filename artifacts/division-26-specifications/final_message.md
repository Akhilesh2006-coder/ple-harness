### Deliverable Verification (`ls -la`)

Required deliverable path:
- `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip`
  - Verified via `ls -la`: `-rw-r--r-- 1 root root 311535 Jan  1 20:06 output/submission.zip` (exists, non-empty, valid ZIP archive).
  - Contains:
    1. `design_basis.xlsx` — 7 sheets (`Sections`, `Feeders`, `ShortCircuit`, `Photometric`, `StepLoad`, `Register`, `Findings`).
    2. `specs/26 05 73.docx` — **SECTION 26 05 73 — POWER SYSTEM STUDIES** (63 paragraphs).
    3. `specs/26 20 00.docx` — **SECTION 26 20 00 — INTERIOR DISTRIBUTION SYSTEM** (416 paragraphs).
    4. `specs/26 24 13.docx` — **SECTION 26 24 13 — SWITCHBOARDS** (166 paragraphs).
    5. `specs/26 32 15.docx` — **SECTION 26 32 15 — ENGINE-GENERATOR SET, STATIONARY (STANDBY)** (538 paragraphs).
    6. `specs/26 36 23.docx` — **SECTION 26 36 23 — AUTOMATIC TRANSFER SWITCHES** (129 paragraphs).
    7. `specs/26 51 00.docx` — **SECTION 26 51 00 — INTERIOR LIGHTING** (216 paragraphs).

---

### Hard Safety, Code, and Dimensional Constraint Audit

| Constraint & Governing Clause | Computed / Specified Value | Limit | Status |
|---|---|---|---|
| **Feeder Ampacity** (FDB-01 para 5; CDS-7 75 °C) | All 17 feeders ≥ design load (e.g., MSB 1275 A vs 1250 A; LE1 130 A vs 125 A) | Allowable ampacity ≥ design load | **PASS** |
| **Feeder Voltage Drop — Normal / Service / Optional Standby** (IES-26 4.7; UFC 3-501-01 3-2.7.1) | Max 1.576% (MSB), 1.318% (GEN-ATSE), 1.238% (HM1); all ≤ 1.58% | ≤ 3.0% | **PASS** |
| **Feeder Voltage Drop — Emergency System (Art 700)** (IES-26 4.7) | ATS-L 0.269%, T-E1 0.192%, LE1 0.166%, GEN-ATSL 1.447% | ≤ 2.0% | **PASS** |
| **Raceway Fill** (IES-26 4.6; FDB-01 para 4 & 6; RDS-1) | Max 37.67% (LE1 after correcting model error 1.25 in → 1.5 in EMT; recorded in `Findings` F-01); all other 16 feeders ≤ 34.05% | ≤ 40.0% | **PASS** |
| **Parallel Sets ≤ Modelled Raceways** (IES-26 4.6; FDB-01 para 4) | All 17 feeders use `sets ≤ n_raceways` (MSB 5/6, HM1 2/2, LP1A 2/2, others 1/1) | `sets ≤ raceways` | **PASS** |
| **Short-Circuit Current Ratings** (SCB-01 + UP-4410 Rev 2; DD-03; UFC 3-520-01 3-2) | MSB 17.07 kA → **18 kA**; H1A 15.18 / ATS-E 15.16 / HE1 14.24 kA → **18 kA**; HM1 11.29 / H2A 10.38 / ATS-L 10.88 kA → **14 kA**; LP1A–LE1 2.79–5.84 kA → **10 kA**; no series ratings | ≥ available fault kA and ≥ UFC min (14 kA @ 480 V, 10 kA @ 208 V) | **PASS** |
| **Interior Illuminance & Uniformity** (IES-26 11.6; PCB-01) | All 36 spaces ≥ 0.9× target avg fc and ≤ 1.1× max uniformity (fixed Rm 102: 18→24 L1, 29.9 fc; Rm 116: 4→5 L5, 27.4 fc) | ≥ 90% target avg fc; ≤ 110% max uniformity | **PASS** |
| **Whole-Building Interior LPD** (IES-26 11.7; PCB-01) | 9,815 W / 38,400 ft² = **0.2556 W/ft²** (reduced from modelled 0.2940 W/ft²) | ≤ 0.285 W/ft² | **PASS** |
| **Generator Step-Load Transient Dip** (IES-26 10.7; GSB-01) | Step 1: 2.50%; Step 2: 10.35%; Step 3: 7.84% (all Art 700 loads in Step 1) | ≤ 15.0% | **PASS** |
| **Generator Step-Load Recovery Time** (IES-26 10.7; GSB-01) | Step 1: 0.80 s; Step 2: 1.43 s; Step 3: 1.23 s | ≤ 3.0 s | **PASS** |
| **Generator Total Running Load** (GSB-01 para 5d; GEN-1) | 144.0 kVA × 0.8 PF = **115.2 kW** | ≤ 150 kW | **PASS** |
| **Dry-Type Transformer Efficiency (2029 Levels)** (OPR 5.3; 10 CFR 431.196(a)(3) Table 3) | 45 kVA: 98.72%; 75 kVA: 98.88%; 112.5 kVA: 98.99%; K-13 for T-C1 only | 2029 Table 3 minimums | **PASS** |
| **Grounding Electrode Resistance** (IES-26 6.1; OPR Rev B) | ≤ 10 ohms (fall-of-potential) with building ground ring | ≤ 10 ohms | **PASS** |
| **Specification Tailoring & Format** (SOW 3.1–3.9; UFS 1-300-02) | 0 remaining brackets, 0 blanks, 0 non-manual cross-references, out-of-scope systems (busway, cable tray, MC/AC, paralleling, Contractor photometrics, ETAP/EasyPower) removed, English units only, Army DBB, SOW Table 2 reviewer codes (`G, AE` / `G, DO` / `G, RO`) applied | Full compliance | **PASS** |

---

### Summary of Key Results

- **Deliverable location**: `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip`
- **Delivered sections**: `26 05 73`, `26 20 00`, `26 24 13`, `26 32 15`, `26 36 23`, `26 51 00` (tailored from the August 2026 UFGS Division 26 `.SEC` masters).
- **Key engineering findings resolved in `design_basis.xlsx` (`Findings` sheet)**:
  1. **LE1 raceway model error (`BLDG4410-E_RevC.ifc` & E-601 Rev C)**: 1.25 in EMT cannot hold compliant #1 AWG Cu conductors for 125 A (51.27% fill > 40%); upsized to 1.5 in EMT (37.67% fill).
  2. **E-601 Rev C 35% feeder selections**: Re-sized all 17 feeders per FDB-01 against coordinated model routed lengths.
  3. **SCB-01 Table 2 superseded**: Recalculated all 11 buses with UP-4410 Rev 2 (1000 kVA, Z = 5.75%) per DD-03; MSB fault current rose to 17.07 kA (18 kA SCCR).
  4. **Under-lit rooms & whole-building LPD (`BLDG4410-E_RevC.ifc`)**: Increased Rm 102 (18→24 L1) and Rm 116 (4→5 L5) and reduced over-lit spaces (Rm 140, 198, 280, etc.) to achieve 0.2556 W/ft² ≤ 0.285 W/ft² while meeting every IES-26 11.6 target.
  5. **Generator 3-step sequence**: Minimum-step sequence (3 steps) meets IES-26 10.7 (max dip 10.35% ≤ 15%, max recovery 1.43 s ≤ 3 s, total load 115.2 kW ≤ 150 kW).