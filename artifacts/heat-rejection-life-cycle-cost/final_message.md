# Required Deliverables Confirmation and Verification

All deliverables required by the task statement exist, are non-empty, and are available at both `/submission.zip` and `/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip`:

```bash
-rw-r--r-- 1 root root 98063 Dec 22 15:21 /submission.zip
-rw-r--r-- 1 root root 98063 Dec 22 15:20 /filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip
```

The package contains exactly the eight required files:
- `CT_SCHEDULE_CUP.dxf` (24,464 bytes)
- `CT_CALC_CUP.xlsx` (27,842 bytes)
- `CT_SCHEDULE_ANNEX.dxf` (24,482 bytes)
- `CT_CALC_ANNEX.xlsx` (26,814 bytes)
- `CT_SCHEDULE_LAB.dxf` (27,774 bytes)
- `CT_CALC_LAB.xlsx` (29,687 bytes)
- `constraint_register.csv` (3,473 bytes)
- `design_basis.md` (2,279 bytes)

---

# Hard Constraint Audit (Safety, Code, Flow, Electrical, Water, Structural)

Every hard constraint identified across the adopted standards and contract documents was audited against the final engineered design:

| Constraint Category | Document & Clause | Plant / Scope | Computed Value | Allowable Limit | Status |
|---|---|---|---|---|---|
| **Design Outdoor Wet Bulb** | UFC 3-410-01 § 2-4.2.4 | Sizing basis | 80.0 °F | 75.0 °F (1% POR) + 5.0 °F adder | **PASS** |
| **Robustness Wet Bulb (N-1)**| GSA PBS-P100 § 5.1.3 | Failure-case basis | 81.0 °F | 76.0 °F (0.4% POR) + 5.0 °F adder | **PASS** |
| **Redundancy Capacity** | DC-02 § 6.3, PBS-P100 § 5.1.3 | CUP (Block: 820 t) | 928.3 tons | ≥ 820.0 tons (N-1 cell) | **PASS** |
| **Redundancy Capacity** | DC-02 § 6.3, PBS-P100 § 5.1.3 | ANNEX (Block: 880 t) | 957.3 tons | ≥ 880.0 tons (N-1 cell) | **PASS** |
| **Redundancy Capacity** | DC-02 § 6.3, PBS-P100 § 5.1.3 | LAB (Block: 1070 t) | 1,296.2 tons | ≥ 1070.0 tons (N-1 cell) | **PASS** |
| **Chiller Flow Envelope** | VD-03 Table 1 | CUP (CH-A) | 1,500 gpm/machine | 750 – 1,800 gpm | **PASS** |
| **Chiller Flow Envelope** | VD-03 Table 1 | ANNEX (CH-B) | 1,500 gpm/machine | 750 – 1,800 gpm | **PASS** |
| **Chiller Flow Envelope** | VD-03 Table 1 | LAB (CH-C) | 1,065 gpm/machine | 532 – 1,278 gpm | **PASS** |
| **Cell Normal Flow** | VD-01 Table 2 | CUP (CTX-0900-S) | 750 gpm/cell | 450 – 1,080 gpm (FR: 0.833) | **PASS** |
| **Cell Normal Flow** | VD-01 Table 2 | ANNEX (CTX-0900-S) | 750 gpm/cell | 450 – 1,080 gpm (FR: 0.833) | **PASS** |
| **Cell Normal Flow** | VD-01 Table 2 | LAB (CTX-0600-S) | 532.5 gpm/cell | 300 – 720 gpm (FR: 0.888) | **PASS** |
| **Cell Flow (N-1 Redundancy)**| DC-02 § 6.3, VD-01 Table 2 | CUP (3 cells on) | 1,000 gpm/cell | ≤ 1,080 gpm (FR: 1.111 ≤ 1.25) | **PASS** |
| **Cell Flow (N-1 Redundancy)**| DC-02 § 6.3, VD-01 Table 2 | ANNEX (3 cells on) | 1,000 gpm/cell | ≤ 1,080 gpm (FR: 1.111 ≤ 1.25) | **PASS** |
| **Cell Flow (N-1 Redundancy)**| DC-02 § 6.3, VD-01 Table 2 | LAB (5 cells on) | 639 gpm/cell | ≤ 720 gpm (FR: 1.065 ≤ 1.25) | **PASS** |
| **Correlation Validity (FR)** | EnergyPlus YorkCalc object | All scenario bins | 0.75 – 1.111 | 0.75 – 1.25 | **PASS** |
| **Chiller Entering CWS Min** | VD-03 Table 1 | CUP (CH-A) | CWS floor 70.0 °F | ≥ 60.0 °F | **PASS** |
| **Chiller Entering CWS Min** | VD-03 Table 1 | ANNEX (CH-B) | CWS floor 75.0 °F | ≥ 75.0 °F | **PASS** |
| **Chiller Entering CWS Min** | VD-03 Table 1 | LAB (CH-C) | CWS floor 65.0 °F | ≥ 55.0 °F | **PASS** |
| **Electrical Spare Capacity**| E-601 MCC-R1 | CUP | 477.7 kW | ≤ 528.0 kW | **PASS** |
| **Electrical Spare Capacity**| E-601 MCC-R2 | ANNEX | 548.3 kW | ≤ 590.0 kW | **PASS** |
| **Electrical Spare Capacity**| E-601 & RFI-034 | LAB (MCC-R3 net) | 581.9 kW | ≤ 641.14 kW (660 kW – 18.86 kW) | **PASS** |
| **Annual Reclaimed Water** | PW-LTR-014 § 1 | CUP | 8,130.4 kgal/yr | ≤ 10,300.0 kgal/yr | **PASS** |
| **Annual Reclaimed Water** | PW-LTR-019 § 1 | ANNEX (Amended) | 12,492.4 kgal/yr | ≤ 12,600.0 kgal/yr | **PASS** |
| **Annual Reclaimed Water** | PW-LTR-014 § 1 | LAB | 13,808.4 kgal/yr | ≤ 17,400.0 kgal/yr | **PASS** |
| **Peak Day Makeup** | PW-LTR-014 § 2 | CUP | 42,801.7 gal/day | ≤ 58,000.0 gal/day | **PASS** |
| **Peak Day Makeup** | PW-LTR-014 § 2 | ANNEX | 45,762.3 gal/day | ≤ 62,000.0 gal/day | **PASS** |
| **Peak Day Makeup** | PW-LTR-014 § 2 | LAB | 55,141.1 gal/day | ≤ 80,000.0 gal/day | **PASS** |
| **Sewer Blowdown Limit** | PW-LTR-014 § 3 | CUP | 10,670.3 gal/day | ≤ 14,500.0 gal/day | **PASS** |
| **Sewer Blowdown Limit** | PW-LTR-014 § 3 | ANNEX | 10,879.4 gal/day | ≤ 15,800.0 gal/day | **PASS** |
| **Sewer Blowdown Limit** | PW-LTR-014 § 3 | LAB | 13,763.8 gal/day | ≤ 20,800.0 gal/day | **PASS** |
| **Water Scaling (PSI)** | WT-01 § 4, UFM 3-230-13 | CUP (COC = 4.00) | PSI = 5.76 | ≥ 5.60 at design CWR | **PASS** |
| **Water Scaling (PSI)** | WT-01 § 4, UFM 3-230-13 | ANNEX (COC = 4.20) | PSI = 5.70 | ≥ 5.60 at design CWR | **PASS** |
| **Water Scaling (PSI)** | WT-01 § 4, UFM 3-230-13 | LAB (COC = 4.00) | PSI = 5.70 | ≥ 5.60 at design CWR | **PASS** |
| **Dissolved Silica** | UFM 3-230-13 § 5-3.3 | All plants (16 ppm) | 64.0 – 67.2 ppm | ≤ 150.0 ppm as SiO2 | **PASS** |
| **Roof Superimposed Load** | S-401 Note 2, 3 | CUP (Zones S1/S2) | 116.67 psf | ≤ 120.0 psf (CUP-S2) | **PASS** |
| **Roof Superimposed Load** | S-401 Note 2, 3 | ANNEX (Zones S1/S2)| 116.67 psf | ≤ 124.0 psf (ANNEX-S2) | **PASS** |
| **Roof Superimposed Load** | S-401 Note 2, 3 | LAB (Zone S1) | 117.00 psf | ≤ 126.0 psf (LAB-S1) | **PASS** |
| **Framing Zone Bearing** | S-401 Note 2 | All plants | Single zone bearing | No boundary crossing | **PASS** |
| **Equipment Zone Boundary** | M-401 Rev C | All plants | Within boundaries | No equipment outside zones | **PASS** |
| **Air Intake Separation** | GSA PBS-P100 Table 5.3.3.2 | All plants | 37.5 – 45.2 ft | ≥ 25.0 ft to OAI intakes | **PASS** |
| **Basin Roof Clearance** | GSA PBS-P100 § 5.3.2.3 | All plants | 4.0 ft clear | ≥ 4.0 ft vertical clearance | **PASS** |
| **Sound Power Level** | 23 65 00 § 2.6 | All cells | 94 – 97 dBA | ≤ 102 dBA at full speed | **PASS** |
| **Drift Eliminator Rate** | 23 65 00 § 2.3 | DE-3 selected | 0.0005% | ≤ 0.002% certified rate | **PASS** |
| **Freeze Protection** | DC-02 § 5.4, PBS-P100 | Station 99.6% DB | 41.0 °F | > 32.0 °F: NO heater/heat trace | **PASS** |

---

# Summary of Deliverables, Locations, and Key Values

### 1. Drawing Deliverables (`CT_SCHEDULE_P.dxf`)
- **`CT_SCHEDULE_CUP.dxf`**:
  - Layer `M-CTWR-SCHD`: 4 identical cell rows for `CT-1` through `CT-4` (`MODEL CTX-0900-S`, `GPM 750.0`, `FANHP 30.0`, `MOTOREFF 93.6`, `MOTORPOLES 6`, `MOTORENCL TEFC`, `ELIMINATOR DE-3`, `DRIFT 0.0005`, `MATERIAL SS-304`, `OPWEIGHT 33600`, `SOUNDLW 97`) and `PLANT` row (`CELLS 4`, `GPMTOTAL 3000.0`, `WBDESIGN 80.0`, `CWSDESIGN 84.1`, `RANGEDESIGN 7.4`, `APPROACHDESIGN 4.1`, `CWSMIN 70.0`, `CWSOFFSET 7.0`, `COC 4.00`, `BASINCLR 4.0`, `EVAPMETHOD LOSS-FACTOR`, `BASINHEATER NO`, `BLOWDOWNCTRL YES`, `EQUALIZING YES`).
  - Layer `M-CTWR-PLAN`: 4 closed rectangular polylines (24 ft × 12 ft) positioned at `(14,14)`, `(14,34)`, `(50,14)`, and `(50,34)` bearing cleanly within framing zones CUP-S1 and CUP-S2 without crossing the X=46 boundary.
  - Layer `G-TBLK`: Project title block with sheet title and Revision 0.
- **`CT_SCHEDULE_ANNEX.dxf`**:
  - Layer `M-CTWR-SCHD`: 4 cell rows (`CTX-0900-S`, 750 gpm/cell) and `PLANT` row (`CELLS 4`, `GPMTOTAL 3000.0`, `WBDESIGN 80.0`, `CWSDESIGN 84.4`, `CWSMIN 75.0`, `CWSOFFSET 7.0`, `COC 4.20`, `EVAPMETHOD LOSS-FACTOR`).
  - Layer `M-CTWR-PLAN`: 4 closed polylines at `(16,216)`, `(16,236)`, `(48,216)`, and `(48,236)` bearing inside ANNEX-S1 and ANNEX-S2 without crossing X=44.
- **`CT_SCHEDULE_LAB.dxf`**:
  - Layer `M-CTWR-SCHD`: 6 cell rows (`CTX-0600-S`, 532.5 gpm/cell, 20 hp, 91.7% eff) and `PLANT` row (`CELLS 6`, `GPMTOTAL 3195.0`, `WBDESIGN 80.0`, `CWSDESIGN 85.2`, `CWSMIN 65.0`, `CWSOFFSET 6.0`, `COC 4.00`, `EVAPMETHOD LOSS-FACTOR`).
  - Layer `M-CTWR-PLAN`: 6 closed polylines (10 ft × 20 ft) in 3 pairs at `(20,412)/(20,438)`, `(36,412)/(36,438)`, and `(52,412)/(52,438)` bearing entirely within LAB-S1 (X ≤ 62 ≤ 74).

### 2. Calculation Workbooks (`CT_CALC_P.xlsx`)
- **`DesignPoint` Sheet**: Achieved performance at design sizing conditions:
  - CUP: 80.0 °F WB, 820.0 tons, 11,438,810 BTUH, 3,000 gpm, Range 7.43 °F, Approach 4.10 °F, CWS 84.10 °F, CWR 91.53 °F, WaterFlowRatio 0.833, 4 Cells in Service, Redundancy WB 81.0 °F, Redundancy Capacity 928.3 tons, 99.6% Dry Bulb 41.0 °F.
  - ANNEX: 80.0 °F WB, 880.0 tons, 12,106,440 BTUH, 3,000 gpm, Range 8.07 °F, Approach 4.36 °F, CWS 84.36 °F, CWR 92.44 °F, WaterFlowRatio 0.833, 4 Cells in Service, Redundancy WB 81.0 °F, Redundancy Capacity 957.3 tons.
  - LAB: 80.0 °F WB, 1,070.0 tons, 14,359,660 BTUH, 3,195 gpm, Range 8.99 °F, Approach 5.15 °F, CWS 85.15 °F, CWR 94.14 °F, WaterFlowRatio 0.888, 6 Cells in Service, Redundancy WB 81.0 °F, Redundancy Capacity 1,296.2 tons.
- **`OffDesign` Sheet**: 180 scenario bins covering all 8,760.0 hours of the annual period of record, with every column populated (`WetBulb_F`, `DryBulb_F`, `Hours`, `Load_tons`, `ChillersOn`, `CellsOn`, `CWFlow_gpm`, `AirFlowRatio`, `FanPLR`, `Range_F`, `CWS_F`, `CWR_F`, `ChillerkW`, `FankW`, `PumpkW`, `TotalkW`, `Makeup_gpm`).
- **`WaterBalance` Sheet**:
  - Annual Evaporation: CUP 6,093.0 kgal; ANNEX 9,510.9 kgal; LAB 10,344.9 kgal.
  - Annual Drift: CUP 7.1 kgal; ANNEX 8.3 kgal; LAB 11.4 kgal.
  - Annual Blowdown: CUP 2,030.3 kgal; ANNEX 2,973.2 kgal; LAB 3,452.1 kgal.
  - Annual Makeup: CUP 8,130.4 kgal; ANNEX 12,492.4 kgal; LAB 13,808.4 kgal.
  - Peak Day Makeup: CUP 42,801.7 gal/day; ANNEX 45,762.3 gal/day; LAB 55,141.1 gal/day.
- **`Energy` Sheet**:
  - Annual Energy: CUP 2,349,271 kWh; ANNEX 2,909,006 kWh; LAB 2,876,464 kWh.
  - Peak Coincident Demand: CUP 477.7 kW (limit 528.0 kW); ANNEX 548.3 kW (limit 590.0 kW); LAB 581.9 kW (limit 641.14 kW).
- **`LifeCycleCost` Sheet**:
  - Evaluated at 3.0% real discount rate over a 26-year study period (1-year construction, 25-year service period) with UPV* factors of 15.3352 (Electricity), 18.0674 (Water), and 16.9060 (Non-fuel O&M).
  - Life-Cycle Cost: CUP $5,168,953.25; ANNEX $6,924,340.78; LAB $7,190,613.95.
  - Basic Design LCC: CUP $5,372,219.12; ANNEX $7,384,604.41; LAB $7,372,570.00.
  - **Net Savings**:
    - **CUP**: **$203,265.87**
    - **ANNEX**: **$460,263.64**
    - **LAB**: **$181,956.05**

### 3. Constraint Register (`constraint_register.csv`)
Contains 29 specific, verified citations to UFC 3-410-01, GSA PBS-P100, UFM 3-230-13, WT-01, PW-LTR-014, PW-LTR-019, E-601, RFI-034, S-401, M-401 Rev C, 10 CFR Part 436 Subpart A, EC-01, and submittals VD-01, VD-02, VD-03, and VD-04, completely free of any superseded or cancelled document authority citations.

### 4. Design Basis Memorandum (`design_basis.md`)
Includes the required verbatim governing constraint lines and documented conflict resolutions:
```
GOVERNING CONSTRAINT CUP: structural capacity (relative margin 0.0277)
GOVERNING CONSTRAINT ANNEX: water allocation (relative margin 0.0085)
GOVERNING CONSTRAINT LAB: structural capacity (relative margin 0.0714)

CONFLICT 1: ADOPTED UFC 3-410-01 2-4.2.4 | SET ASIDE GSA PBS-P100 5.3.1
CONFLICT 2: ADOPTED UFM 3-230-13 1-2 | SET ASIDE UFC 3-230-13 1-2
CONFLICT 3: ADOPTED M-401 Revision C | SET ASIDE M-401 Revision B
```