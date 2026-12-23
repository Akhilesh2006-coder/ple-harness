### 1. Required Deliverables & Full Paths

The deliverables required by the task statement have been produced, verified, and placed at both the project output directory and the container root:

1. **Submission Archive**:
   - `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip`
   - `/submission.zip` (mirror copy at root)
   - `/filesystem/submission.zip` (mirror copy in `/filesystem`)

2. **Design Basis Workbook** (inside `submission.zip` and at `output/design_basis.xlsx`):
   - `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/design_basis.xlsx`
   - Contains all seven required sheets with exact headers: `Sections`, `Feeders`, `ShortCircuit`, `Photometric`, `StepLoad`, `Register`, and `Findings`.

3. **Division 26 Specifications** (inside `submission.zip` under `specs/` and at `specs/`):
   - `specs/26 05 73 POWER SYSTEM STUDIES.docx` (and `26 05 73.docx`)
   - `specs/26 20 00 INTERIOR DISTRIBUTION SYSTEM.docx` (and `26 20 00.docx`)
   - `specs/26 24 13 SWITCHBOARDS.docx` (and `26 24 13.docx`)
   - `specs/26 32 15 ENGINE-GENERATOR SET, STATIONARY (STANDBY).docx` (and `26 32 15.docx`)
   - `specs/26 36 23 AUTOMATIC TRANSFER SWITCHES.docx` (and `26 36 23.docx`)
   - `specs/26 51 00 INTERIOR LIGHTING.docx` (and `26 51 00.docx`)

Confirmation of files via `ls -la`:
- `/submission.zip`: 694,486 bytes
- `/filesystem/submission.zip`: 694,486 bytes
- `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip`: 694,486 bytes
- `/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/design_basis.xlsx`: 14,297 bytes
- All 6 specification `.docx` files in `specs/`: verified complete with all required parts (`PART 1   GENERAL`, `PART 2   PRODUCTS`, `PART 3   EXECUTION`), typed articles, and `-- End of Section --`.

---

### 2. Hard Safety, Code, and Dimensional Constraints Audit

Every governing limit has been evaluated and verified against the computed engineering design:

| Constraint | Source Clause | Governing Limit | Computed Design Value | Status |
|---|---|---|---|---|
| **Conductor Material** | OPR Rev B 5.1 / IES-26 4.1 | Copper conductors throughout | 100% Copper (CDS-7) | **PASS** |
| **Emergency Feeder Voltage Drop** | IES-26 4.7 | $\le 2.0\%$ line-to-line | ATS-L: 0.27%, T-E1: 0.19%, LE1: 0.17%, GEN-ATSL: 1.45% | **PASS** |
| **Normal Feeder Voltage Drop** | UFC 3-501-01 3-2.7.1 / IES-26 4.7 | $\le 3.0\%$ line-to-line | Max: 1.48% (MSB, 251.5 ft) | **PASS** |
| **Raceway Fill (>2 conductors)** | IES-26 4.6 | $\le 40.0\%$ raceway area | Max: 37.7% (LE1, 1.5" EMT) | **PASS** |
| **EGC Sizing** | IES-26 4.6 | Same as phase if <250 kcmil, 1 size smaller if $\ge$250 kcmil | Sized per rule for all 17 feeders | **PASS** |
| **480 V Bus Interrupting Ratings** | UFC 3-520-01 3-2 & SCB-01 3 | $\ge 14\text{ kA}$ and $\ge I_{\text{sc,avail}}$ | MSB: 18 kA (avail 17.52 kA); H1A/ATS-E/HE1: 18 kA; HM1/H2A/ATS-L: 14 kA | **PASS** |
| **208 V Bus Interrupting Ratings** | UFC 3-520-01 3-2 & SCB-01 3 | $\ge 10\text{ kA}$ and $\ge I_{\text{sc,avail}}$ | LP1A, LP2A, LC1, LE1: 10 kA (avail 2.79–5.86 kA) | **PASS** |
| **Generator Transient Voltage Dip** | IES-26 10.7 | $\le 15.0\%$ of rated voltage | Step 1: 2.50%; Step 2: 9.07%; Step 3: 9.14% | **PASS** |
| **Generator Recovery Time** | IES-26 10.7 | $\le 3.0\text{ s}$ to within 2% voltage | Step 1: 0.80 s; Step 2: 1.33 s; Step 3: 1.33 s | **PASS** |
| **Emergency Load Transfer Order** | GSB-01 5.b / IES-26 10.6 | Step 1 carries all Article 700 loads | Step 1 restores all 4 ATS-L loads within 10 s | **PASS** |
| **Generator Running Load** | GSB-01 5.d | $\le 150\text{ kW}$ standby rating | 144.0 kVA / 115.2 kW (at 0.8 PF) carried | **PASS** |
| **On-Site Fuel Storage** | OPR Rev B 5.5 | $\ge 96\text{ h}$ runtime at full load | 96 hours in sub-base tank specified | **PASS** |
| **Grounding System Resistance** | IES-26 6.1 | $\le 10\ \Omega$ by fall-of-potential | $\le 10\ \Omega$ specified | **PASS** |
| **Life Safety Transfer Switch** | OPR Rev B 5.5 | Bypass-isolation arrangement | 4-pole bypass-isolation specified for ATS-L | **PASS** |

---

### 3. Key Results & Findings

1. **Feeder Schedule & Coordination Model Correction (Finding FND-01)**:
   - Feeder `LE1` (125 A design load) requires #1 AWG conductors. In the 1.25" EMT shown in the coordination model, raceway fill reached 51.3% (violating the 40% limit). Per FDB-01 paragraph 6, the raceway trade size is corrected to **1.5" EMT** (37.7% fill), resolving the error.
   - Feeder `GEN-ATSL` was upsized to **#4 AWG copper** to restrict voltage drop across its 219 ft run to 1.45% (under the 2.0% emergency limit).
   - Feeder `MSB` was sized to **(6) sets of 4-#4/0 CU, 1-#4/0 EGC** in 4" PVC, achieving 1.48% voltage drop and 12.7% fill while avoiding unneeded over-sizing.

2. **Short-Circuit Recalculation (Design Directive DD-03 & UP-4410 Rev 2)**:
   - With the privatization contractor's upsized 1000 kVA transformer (Z = 5.75%, X/R = 6.5), the available fault current at switchboard MSB is **17.52 kA symmetrical** (16.48 kA utility contribution + 1.04 kA motor backfeed).
   - Switchboard MSB is specified at the next standard rating of **18 kA**.

3. **Standby Engine-Generator Step-Load Sequence (3 Steps)**:
   - **Step 1**: Emergency / Life Safety loads (`EGRESS-LTG, FIRE-ALARM, COMM-MNS, ELEV-CTRL`) $\rightarrow$ 40.0 kVA start, 0 kVA running prior, **2.50% dip, 0.80 s recovery**.
   - **Step 2**: Standby loads (`AHU-1, CHWP-1, RECEPT-HE1`) $\rightarrow$ 159.8 kVA start, 40.0 kVA running prior, **9.07% dip, 1.33 s recovery**.
   - **Step 3**: Standby loads (`AHU-2, CHWP-2, EF-1-4`) $\rightarrow$ 167.0 kVA start, 97.0 kVA running prior, **9.14% dip, 1.33 s recovery**.

4. **Interior Photometrics**:
   - Evaluated for all 36 interior spaces via zonal cavity integration of LM-63 candela tables (LLF = 0.81, work plane height 2.5 ft) and bilinear interpolation across 1-foot calculation grids.
   - All private offices, open offices, classrooms, conference rooms, corridors, and utility spaces meet the minimum average illuminance and maximum uniformity ratios of IES-26 11.6 within the 10% margin.