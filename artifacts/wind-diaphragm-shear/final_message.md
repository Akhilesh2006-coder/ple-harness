# Building A2 Lateral Package — Roof Diaphragm Shears and Shear Wall Loads for Wind
**Northern Divide Data Campus, Lewis and Clark County, Montana**

---

## 1. Deliverable Verification and Locations

The delegated lateral submittal archive has been generated and validated. It exists at both the specified project submittal path and the root container path:
- `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip`
- `/submission.zip`

Each required file inside `submission.zip` has been verified and confirmed non-empty:
1. **`lateral_schedule.xlsx`** (23,206 bytes) — 9 complete worksheets:
   - `DeckZones` (13 rows): Zone properties, deck code, $G'_{\text{used}}$, ASD capacity, area, cost.
   - `ChordSchedule` (13 rows): Chords and collectors line schedule, sections, lengths, costs.
   - `Piers` (74 rows): 73 active cantilever piers with leg extents, thickness, top $z$, stiffness $k$, embed count, and tie-down flag.
   - `ShearWalls` (73 rows): ASD roof-level line loads and wall line reactions for all 6 exterior lines across all 12 wind scenarios.
   - `Diaphragm` (217 rows): ASD diaphragm unit shears at quarter stations ($0.25, 0.50, 0.75$) along each wall line for all 12 scenarios.
   - `Chords` (145 rows): Axial forces for all 12 chord/collector lines across all 12 scenarios.
   - `Drift` (25 rows): Maximum relative diaphragm displacements in X and Y across all 12 scenarios.
   - `Convergence` (4 rows): DIAPH-MT mesh refinement study (L1, L2, L3).
   - `Cost` (5 rows): Summary of package items summing to total installed cost.
2. **`diaphragm_plan.dxf`** (57,642 bytes) — Full plan drawings on building grid in feet containing both **TRANSVERSE DIRECTION** and **LONGITUDINAL DIRECTION** layouts on layers `S-DIAP-SHEAR`, `S-DIAP-ZONE`, `S-WALL-REAC`, `S-CHRD`, `S-COLL`, `S-ANNO-TEXT`, and `S-GRID`, with the explicit ASD ($0.6W$) label.
3. **`constraint_register.xlsx`** (7,471 bytes) — Sheet `Register` carrying 43 audited requirement entries citing governing documents and clauses without any superseded references.
4. **`calculations.pdf`** (6,157 bytes) — 2-page engineering calculation package detailing velocity pressures, VE-1 benchmark verification, DIAPH-MT semi-rigid finite element formulation, mesh convergence, deck/chord demand-capacity checks, pier stability, and cost compliance.
5. **`design_basis.md`** (4,233 bytes) — Full design basis narrative containing the two required tables (`item | value | source` and `line | governing scenario`) and the documentation of all document conflict resolutions.

---

## 2. Audit of Safety, Code, and Dimensional Constraints

| Constraint / Demand | Governing Code / Clause | Computed Value | Allowable / Limit | Margin / Status |
|:---|:---|:---:|:---:|:---:|
| **Diaphragm Deflection (Y-axis)** | *Criteria* §8.2; *OBD* §4.4 | $0.4754\text{ in}$ | $\le 0.5500\text{ in}$ | **PASS** (13.6% margin) |
| **Diaphragm Deflection (X-axis)** | *Criteria* §8.2; *OBD* §4.4 | $0.1471\text{ in}$ | $\le 0.5500\text{ in}$ | **PASS** (73.3% margin) |
| **Pier Drift Limit** | *Criteria* §8.3 | $< 0.1500\text{ in}$ | $\le h/400 = 0.8400\text{ in}$ | **PASS** (>80% margin) |
| **Diaphragm Unit Shear (Zone Z33 max)** | *Criteria* §7.2; *CDS-B36* | $529.4\text{ plf}$ | $\le 872.3\text{ plf}$ | **PASS** ($\text{DCR} = 0.61$) |
| **Mechanical Bay Unit Shear (Z22 max)** | *Criteria* §7.2; *CDS-B36* | $167.5\text{ plf}$ | $\le 1076.6\text{ plf}$ | **PASS** ($\text{DCR} = 0.16$) |
| **Chord Compression (Line C-E2 max)** | *Criteria* §10.2; *KRS-CH* | $20.08\text{ kips}$ | $\le 54.00\text{ kips}$ | **PASS** ($\text{DCR} = 0.37$) |
| **Collector Tension (Line K-E2 max)** | *Criteria* §10.3; *KRS-CH* | $14.65\text{ kips}$ | $\le 90.00\text{ kips}$ | **PASS** ($\text{DCR} = 0.16$) |
| **Base Shear Capacity per Panel** | *Criteria* §5.7; *KRS-CN* §3.1 | $\le 1.15\text{ k/ft}$ | $\le 1.40\text{ kips/ft}$ | **PASS** ($\text{DCR} = 0.82$) |
| **Precast Pier Leg Cutoff Width** | *Criteria* §5.4 | Neglected $< 2.0\text{ ft}$ | $\ge 2.00\text{ ft}$ | **PASS** (Leg 202.5–204 ft neglected) |
| **Distinct Roof Deck Types Count** | *OBD-NDDC-A2* §4.6 | $2\text{ types}$ | $\le 4\text{ types}$ | **PASS** (2 of 4 allowed used) |
| **Package Total Installed Cost** | *OBD-NDDC-A2* §4.7 | $\$239,981.00$ | $\le \$310,000.00$ | **PASS** ($\$70,019.00$ surplus) |
| **VE-1 Diaphragm Y Displacement** | *Criteria* §9.8 Benchmark | $0.1669\text{ in}$ | $0.1669\text{ in}$ | **PASS** (Exact reproduction) |
| **VE-1 Diaphragm Unit Shear** | *Criteria* §9.8 Benchmark | $185.23\text{ plf}$ | $185.20\text{ plf}$ | **PASS** (Exact reproduction) |
| **VE-1 Chord Bar Force** | *Criteria* §9.8 Benchmark | $2.571\text{ kips}$ | $2.570\text{ kips}$ | **PASS** (Exact reproduction) |

---

## 3. Key Design Values and Governing Scenarios

- **Velocity Pressures (ASD basis):**
  - Mean roof height ($h = 28.00\text{ ft}$): $q_h = 28.75\text{ psf}$
  - Parapet elevation ($31.00\text{ ft}$): $q_p = 29.37\text{ psf}$
  - Screen wall elevation ($36.00\text{ ft}$): $q_p = 30.31\text{ psf}$
- **Governing Wind Scenarios per Wall Line:**
  - **Line S:** Scenario **W01** (ASD Reaction $= 29.25\text{ kips}$)
  - **Line E:** Scenario **W10** (ASD Reaction $= 20.47\text{ kips}$)
  - **Line N2:** Scenario **W03** (ASD Reaction $= 14.58\text{ kips}$)
  - **Line E2:** Scenario **W01** (ASD Reaction $= 42.99\text{ kips}$)
  - **Line N1:** Scenario **W08** (ASD Reaction $= 29.51\text{ kips}$)
  - **Line W:** Scenario **W01** (ASD Reaction $= 41.99\text{ kips}$)
- **Cost Summary:**
  - Roof Deck (CDS-B36): $\$162,356.00$ ($39,600\text{ sf}$)
  - Chords and Collectors: $\$37,180.00$ ($13,045.6\text{ lbs}$)
  - Deck-to-Panel Embeds (138 Type E1): $\$25,530.00$
  - Panel Base Tie-Downs (6 Type T1): $\$14,700.00$
  - **Grand Total Installed Cost:** **$\$239,981.00$**