### 1. Required Deliverables and Verification

The submission archive is at `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip` (28,529 bytes) and contains all five required deliverables at the top level (each also verified in `/filesystem/electrical__lv_cable_sizing__blind/output/`):

| Deliverable | Full Path | Size (bytes) | Status |
|---|---|---|---|
| Archive | `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip` | 28,529 | Exists, non-empty |
| 1. Wire Schedule CSV | `/filesystem/electrical__lv_cable_sizing__blind/output/wire_schedule.csv` | 7,309 | Exists, 32 circuits, 27 exact columns |
| 2. Contract Sheet DXF | `/filesystem/electrical__lv_cable_sizing__blind/output/E-621_wire_schedule.dxf` | 28,063 | Exists, 35 `TEXT` entities, title block `P-4210` / `E-621` |
| 3. Calculation Book | `/filesystem/electrical__lv_cable_sizing__blind/output/calc_book.xlsx` | 7,931 | Exists, 3 sheets (`front_sheet`, `duct_assignment`, `cost_ledger`), stored values |
| 4. Design Basis | `/filesystem/electrical__lv_cable_sizing__blind/output/design_basis.md` | 6,017 | Exists, opening fenced `json` block + engineering narrative |
| 5. Constraint Register | `/filesystem/electrical__lv_cable_sizing__blind/output/constraint_register.xlsx` | 9,154 | Exists, 38 requirement rows, exact 9 columns |

---

### 2. Hard Safety, Code, and Dimensional Constraint Audit

| Constraint | Governing Document / Clause | Computed Value | Limit | Status |
|---|---|---|---|---|
| Codes of record & adoption | G-001, UFC 1-200-01, EDS-26 §1.1 | NFPA 70 (2023), IBC (2024), adopted by UFC 1-200-01, most restrictive governs | Required declaration | **PASS** |
| Basis of design cable data | 26 05 19 §1.3 | Cascadia Wire Section 4, 2026-1 (Meridian excluded) | Cascadia 2026-1 | **PASS** |
| Service-entrance ampacity (`SE-1`) | UFC 3-501-01 §3-2.3.3, EDS-26 §2.2 | 6 × 378.04 A = **2,268.2 A** (Neher-McGrath, LF = 1.0) | $\ge 2{,}000\text{ A}$ (MSB-1 bus) | **PASS** |
| All 32 circuits corrected ampacity | EDS-26 §5.1–5.5, M-501-C | All 32 circuits: `sets × corrected_ampacity_a >= design_current_a` | $\ge I_{\text{design}}$ | **PASS** |
| Termination temperature limits | EDS-26 §5.5, Equipment Schedule | Capped at 60°C for OCPD $\le 100\text{ A}$ or 60°C lug (`LP-1` on `F-07`), else 75°C | $\le T_{\text{term}}$ | **PASS** |
| Equipment terminal size & set count | EDS-26 §3.3, Equipment Schedule | All 32 circuits within both `from` and `to` max conductor size & terminal count | $\le$ listed lug max | **PASS** |
| Feeder cumulative voltage drop | UFC 3-501-01 §3-2.7 | Max feeder chain = **2.785%** (`LP-1`), `DP-3` = 2.581%, `MCC-1` = 2.575%, `F-10` = 2.552% | $\le 3.0\%$ | **PASS** |
| Branch circuit individual VD | UFC 3-501-01 §3-2.7 | Max branch VD = **2.35%** (`B-17`) | $\le 3.0\%$ | **PASS** |
| Total cumulative VD at load | UFC 3-501-01 §3-2.7, §3-2.7.4.5.3 | Max cumulative VD = **4.93%** (`B-17`), `transformer_reset = false` | $\le 5.0\%$ | **PASS** |
| Fire pump `F-03` VD (FLA / LRA) | EDS-26 §4.6.3, NFPA 70 Art. 695 | **1.339%** at 96 A FLA / **2.713%** at 543 A LRA | $\le 5.0\%$ FLA / $\le 15.0\%$ LRA | **PASS** |
| Minimum conductor & Cu/Al rule | UFC 3-520-01 §3-6.3.1, EDS-26 §3.2 | Min `#12 AWG`; all $\le \#6$ and all EGCs are `CU`; `AL` only $\ge \#4$ | $\ge \#12$, $\le \#6$ Cu, EGC Cu | **PASS** |
| Parallel conductor rules | EDS-26 §3.4.4 | All parallel conductors $\ge 1/0\text{ AWG}$ and $\le 6$ sets | $\ge 1/0$, $\le 6$ sets | **PASS** |
| Size standardisation ($> \#1\text{ AWG}$) | EDS-26 §3.4.2 | **5** distinct sizes (`3/0`, `300 kcmil`, `350 kcmil`, `500 kcmil`, `600 kcmil`) | $\le 5$ distinct sizes | **PASS** |
| EGC sizing & 250.122(B) upsizing | EDS-26 §5.7, NFPA 70 Table 250.122 | All 32 circuits sized per Table 250.122 & upsized proportionally (capped at phase size) | Compliant | **PASS** |
| Interior conduit fill, ref size, jam ratio | EDS-26 §6.1, Cascadia §4.4 | All interior conduits $\ge$ ref size, fill $\le 40\%$, jam ratio outside $[2.8, 3.2]$ | $\le 40\%$, JR $\notin [2.8, 3.2]$ | **PASS** |
| Duct-bank fill, jam ratio & reserved ducts | EDS-26 §6.1–6.2, E-619 | Fill: `SE-1` 9.80%, `F-10` 6.95%, `F-05` 19.15%; JR: 5.95, 6.90, 4.25; `D11, D12, E4` empty | $\le 40\%$, JR $\notin [2.8, 3.2]$, reserved empty | **PASS** |
| Roof cable tray `CT-R1` fill | EDS-26 §6.3.2, 26 05 33 §2.3 | **7.284 in** (phase) / **8.440 in** (phase + EGC) | $\le 16.20\text{ in}$ (90% of 18 in) | **PASS** |
| Cost ledger & front-sheet consistency | EDS-26 §8 | `front_sheet`, `cost_ledger`, and `design_basis.md` all equal **$155,421.33** (Mat $102,979.26 + Lab $52,442.06) | Exact match | **PASS** |

---

### 3. Final Summary of Key Results

- **Deliverable Package:** `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip`
- **Total Installed Cost:** **$155,421.33** (Material: **$102,979.26**, Labour: **$52,442.06**), capturing the **6% campus quantity break** with **38,744 ft** of total conductor ($\ge 38{,}000\text{ ft}$).
- **Environmental Basis:** Outdoor dry-bulb **42°C**, roof ambient **46°C** (1030 W/m² solar), earth ambient **27.45°C**, thermal backfill **0.60 K·m/W** (native soil 0.95 K·m/W rejected), concrete encasement **0.55 K·m/W**, interior ambients **45°C** (Mech/FP rooms) and **40°C** (ceiling cavity / Bldg 4212).
- **Duct-Bank Assignment & Thermal Rise:** `SE-1` (6 × 500 kcmil CU) in `D1, D2, D3, D4, D8, D9` and `F-10` (2 × 350 kcmil CU) in `D5, D10` of DB-1 (peak mutual heating rise **26.89 K**); `F-05` (3 × 600 kcmil AL) in `E1, E2, E3` of DB-2.