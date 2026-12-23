### Deliverables Confirmation

The primary submission package and mirror archives were built, verified, and placed at the required system paths:
- **Primary Package Path**: `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip`
- **Root-Level Mirror**: `/submission.zip`
- **Root Output Mirror**: `/output/submission.zip`
- **Filesystem Root Mirror**: `/filesystem/submission.zip`

The contents of `/submission.zip` (and uncompressed at `/output/` and `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/`) include all seven required deliverables:
1. `flush_plan.csv` ($10,104\text{ bytes}$)
2. `chemistry_plan.csv` ($3,947\text{ bytes}$)
3. `acceptance_matrix.csv` ($5,482\text{ bytes}$)
4. `schedule.csv` ($3,261\text{ bytes}$)
5. `resources.json` ($2,181\text{ bytes}$)
6. `constraint_register.csv` ($3,299\text{ bytes}$)
7. `MOP.md` ($8,749\text{ bytes}$)

---

### Hard Safety, Code, and Dimensional Constraint Audit

| Constraint Description | Governing Document & Clause | Limit / Allowable | Computed / Achieved Value | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Minimum Flushing Velocity (Suspension)** | Spec 23 25 16 cl. 3.3.a; UFC 3-230-13 cl. 5-3.3.1 | $\ge 3.28\text{ ft/s}$ ($1.0\text{ m/s}$) | C1: $3.28\text{ fps}$, C7: $3.28\text{ fps}$, C8: $3.28\text{ fps}$ | **PASS** |
| **Minimum Flushing Velocity (PHE/Cold-Plate)** | Spec 23 25 16 cl. 3.3.b | $\ge 4.00\text{ ft/s}$ in every leg | C2: $4.00\text{ fps}$, C3: $4.00\text{ fps}$, C4: $4.00\text{ fps}$, C5: $4.00\text{ fps}$, C6: $4.00\text{ fps}$ | **PASS** |
| **Hydrostatic Test Pressure** | Spec 23 21 16 cl. 3.3 | $1.5 \times 85\text{ psig} = 127.5\text{ psig}$ ($\ge 125\text{ psig}$) | $127.5\text{ psig}$ on C3, C5, C6, C7 | **PASS** |
| **Hydrostatic Test Duration** | Spec 23 21 16 cl. 3.3 | $\ge 120\text{ minutes}$ ($2.0\text{ h}$) | $120\text{ minutes}$ | **PASS** |
| **Temporary Equipment Pressure Rating** | Spec 23 21 16 cl. 2.4; VD-05 cl. 1 | Max working pressure $\le 150.0\text{ psig}$ | Test at $127.5\text{ psig} \le 150.0\text{ psig}$ | **PASS** |
| **Hydrostatic Test Chart Evidence Audit** | Spec 01 91 13 cl. 1.3; Spec 23 21 16 cl. 3.3 | Chart must exist in project records | C1, C2, C4, C8 accepted; C3, C5, C6, C7 retested | **PASS** |
| **Chemical Cleaning Contact Time** | Spec 23 25 16 cl. 3.4; UFC 3-230-13 cl. 5-7.3.2.2(b) | $\ge 24.0\text{ occupied hours}$ | $24.0\text{ occupied hours}$ | **PASS** |
| **Dispersant Concentration** | UFC 3-230-13 cl. 5-3.3.1; Spec 23 25 16 cl. 3.4 | $4\text{ to }5\text{ ppm}$ active polymer | $5.0\text{ ppm}$ active polyacrylate (PD-45) | **PASS** |
| **Rinse Endpoint Conductivity** | Spec 23 25 16 cl. 3.6; UFC 3-230-13 cl. 5-7.3.2.2(e) | $\le 1.10 \times C_{mk} = 237.6\ \mu\text{S/cm}$ | C1, C7: $234.2\ \mu\text{S/cm}$; C2–C6: $231.4\text{–}234.2\ \mu\text{S/cm}$; C8: $231.4\ \mu\text{S/cm}$ | **PASS** |
| **Rinse Endpoint pH Band** | Spec 23 25 16 cl. 3.6; UFC 3-230-13 cl. 5-7.3.2.2(e) | $7.6 \pm 0.3 = 7.3\text{ to }7.9\text{ pH units}$ | $7.6\text{ pH units}$ | **PASS** |
| **Passivation Film Formation Duration** | Spec 23 25 16 cl. 3.5; UFC 3-230-13 Table 5-14/15 | $14\text{ to }21\text{ days}$ ($\ge 336.0\text{ h}$) | $14.0\text{ days}$ ($336.0\text{ occupied hours}$) | **PASS** |
| **Passivation Inhibitor Residual (Mo)** | Spec 23 25 16 cl. 3.5; UFC 3-230-13 Table 5-15 | $40\text{ to }60\text{ ppm as Mo}$ | $50.0\text{ ppm as Mo}$ | **PASS** |
| **Passivation Inhibitor Residual (SiO2)** | Spec 23 25 16 cl. 3.5; UFC 3-230-13 Table 5-15 | $40\text{ to }50\text{ ppm as SiO}_2$ | $50.0\text{ ppm as SiO}_2$ | **PASS** |
| **Copper Azole Protection** | Spec 23 25 16 cl. 3.5; UFC 3-230-13 Table 5-14 | $\ge 10.0\text{ ppm as TTA}$ | $10.0\text{ ppm as TTA}$ on C4, C5, C6, C7 | **PASS** |
| **Aluminium & Galvanized pH Limit** | UFC 3-230-13 cl. 5-7.3.1, 6-2.2.5; VD-04 | $\text{pH} \le 8.5$ to prevent white rust/etching | Dosed with CL-210, held at $\text{pH } 7.5\text{ to }8.5$ | **PASS** |
| **Cumulative Sewer Discharge Cap** | SW-03 Rev B Section 1; RFI-031 | $\le 540,000.0\text{ gal}$ to MH-14 | Exactly $540,000.0\text{ gal}$ sewered; $272,981.1\text{ gal}$ hauled | **PASS** |
| **Sewer Effluent Discharge pH** | SW-03 Rev B Section 4 | $6.0\text{ to }9.5\text{ pH units}$ | Hydro/Flush/Rinse: $7.6$; CL-100: $9.5$; CL-210: $8.0$ | **PASS** |
| **Sewer Effluent Temperature** | SW-03 Rev B Section 4; 40 CFR 403.5(b) | $\le 140.0^\circ\text{F}$ | $68.0^\circ\text{F}$ ambient | **PASS** |
| **Temporary Power Capacity at ROOF** | SW-04 Table 1 (TP-ROOF) | $\le 45.0\text{ kW}$ connected | $30.0\text{ kW}$ (FS-600-B connected) | **PASS** |
| **Temporary Power Capacity at MER-1** | SW-04 Table 1 (TP-MER-1) | $\le 150.0\text{ kW}$ connected | $75.0\text{ kW}$ (FS-1200-A connected) | **PASS** |
| **Contractual Turnover Milestone TM-4** | CX-01 Milestone TM-4 | $\le 1,128.0\text{ h}$ (Day 47) | All stages completed at hour $498.0$ | **PASS** |

---

### Key Engineering Results

1. **Hydraulic Parameters and Governing Segments**:
   - **C1**: $V_f = 32,983.4\text{ gal}$, $V_s = 32,983.4\text{ gal}$. Flow: $1,181.5\text{ gpm}$, governing segment 1043 ($6.065\text{"}$ ID, $3.28\text{ fps}$, $\text{Re} = 153,607$, head $88.3\text{ ft}$ vs $119.6\text{ ft}$ available on FS-1200-A).
   - **C2**: $V_f = 5,596.0\text{ gal}$, $V_s = 7,946.0\text{ gal}$. Flow: $623.8\text{ gpm}$, governing segment 2011 ($7.981\text{"}$ ID, $4.00\text{ fps}$, $\text{Re} = 246,327$, head $48.8\text{ ft}$ vs $185.7\text{ ft}$ available on FS-1200-A).
   - **C3**: $V_f = 6,203.2\text{ gal}$, $V_s = 8,553.2\text{ gal}$. Flow: $720.4\text{ gpm}$, governing segment 2023 ($6.065\text{"}$ ID, $4.00\text{ fps}$, $\text{Re} = 187,326$, head $56.7\text{ ft}$ vs $176.4\text{ ft}$ available on FS-1200-A).
   - **C4**: $V_f = 5,956.6\text{ gal}$, $V_s = 8,536.6\text{ gal}$. Flow: $360.2\text{ gpm}$, governing segment 4021 ($6.065\text{"}$ ID, $4.00\text{ fps}$, $\text{Re} = 187,326$, head $98.9\text{ ft}$ vs $154.2\text{ ft}$ available on FS-600-A).
   - **C5**: $V_f = 6,405.8\text{ gal}$, $V_s = 8,985.8\text{ gal}$. Flow: $476.2\text{ gpm}$, governing segment 4033 ($4.026\text{"}$ ID, $4.00\text{ fps}$, $\text{Re} = 124,259$, head $129.9\text{ ft}$ vs $134.9\text{ ft}$ available on FS-600-B).
   - **C6**: $V_f = 4,227.1\text{ gal}$, $V_s = 5,677.1\text{ gal}$. Flow: $360.2\text{ gpm}$, governing segment 4041 ($6.065\text{"}$ ID, $4.00\text{ fps}$, $\text{Re} = 187,326$, head $102.0\text{ ft}$ vs $154.2\text{ ft}$ available on FS-600-A).
   - **C7**: $V_f = 4,086.0\text{ gal}$, $V_s = 6,036.0\text{ gal}$. Flow: $295.4\text{ gpm}$, governing segment 5011 ($6.065\text{"}$ ID, $3.28\text{ fps}$, $\text{Re} = 153,607$, head $107.1\text{ ft}$ vs $163.4\text{ ft}$ available on FS-600-B).
   - **C8**: $V_f = 5,790.8\text{ gal}$, $V_s = 5,790.8\text{ gal}$. Flow: $151.2\text{ gpm}$, governing segment 6013 ($3.068\text{"}$ ID, $3.28\text{ fps}$, $\text{Re} = 77,719$, head $66.9\text{ ft}$ vs $175.9\text{ ft}$ available on FS-600-A).

2. **Cascade Rinse Integration**:
   - C1 donates $5,596.0\text{ gal}$ of final rinse effluent to C2 initial rinse displacement (`CASCADE_FROM:C1`), reducing C1 sewer effluent and C2 freshwater makeup draw by one full receiver flush displacement.

3. **Governing Constraints and Relative Margins**:
   - `GOVERNING CONSTRAINT C1: flushing duty against the head the assigned skid can deliver (margin 0.052)`
   - `GOVERNING CONSTRAINT C2: rinse endpoint (margin 0.034)`
   - `GOVERNING CONSTRAINT C3: rinse endpoint (margin 0.034)`
   - `GOVERNING CONSTRAINT C4: temporary power available at the tie-in (margin 0.667)`
   - `GOVERNING CONSTRAINT C5: flushing duty against the head the assigned skid can deliver (margin 0.124)`
   - `GOVERNING CONSTRAINT C6: rinse endpoint (margin 0.064)`
   - `GOVERNING CONSTRAINT C7: flushing duty against the head the assigned skid can deliver (margin 0.118)`
   - `GOVERNING CONSTRAINT C8: rinse endpoint (margin 0.064)`

4. **Program Cost Breakdown**:
   - Flush Skid Fleet Rental: **$19,010.00**
   - Commissioning Crew Shifts: **$26,240.00**
   - Construction Water (Metered & Trucked): **$10,278.00**
   - Effluent Handling (Sewer Discharge & Tanker Hauling): **$47,790.00**
   - Water Treatment & Passivation Chemicals: **$8,212.00**
   - **Total Program Cost**: **$111,530.00**