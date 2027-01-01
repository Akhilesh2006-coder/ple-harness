### Deliverable Verification

The single required archive exists and is non-empty at the exact path specified by the task:

- **`/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip`** (`27,312 bytes`, verified via `ls -la`)

Contents at archive root (exact 6 required files):
1. **`foundation_geometry.json`** (`25,155 bytes`) — Revit foundation geometry parameter file for all 6 pads and 36 foundations.
2. **`ground_improvement_plan.json`** (`923 bytes`) — Campus rammed aggregate pier ground-improvement programme.
3. **`foundation_schedule.xlsx`** (`8,737 bytes`) — Owner template (`FOUNDATION SCHEDULE`, 36 rows) matching `foundation_geometry.json`.
4. **`foundation_feasibility_matrix.md`** (`9,273 bytes`) — Pad-by-pad and foundation-by-foundation demand, capacity, settlement, stability, governing constraint, and spread-vs-improved cost comparison.
5. **`constraint_register.xlsx`** (`11,200 bytes`) — Owner template (`CONSTRAINT REGISTER`, 48 rows, within the 96-row limit) registering all applied governing criteria and explicitly marking cancelled/superseded documents as set aside.
6. **`design_basis.md`** (`8,475 bytes`) — Opens with the required fenced `json` block (`frost`, `pads`, `campus`, `rejected_criteria`), followed by the complete design basis narrative.

---

### Hard Safety, Code, and Dimensional Constraint Audit

| Constraint | Governing Authority | Limit | Computed Value (Worst Case Across All 36 Units) | Status |
|---|---|---|---|---|
| Frost protection bearing depth | UFC 3-220-01 2-4.8.4, AHJ Amend. 3, RFI-007 (1981–2010 AFI = 556 °F-days > 500) | $\ge 42\text{ in}$ (and $\le 180\text{ in}$) | $42\text{ in}$ (P1, P2, P4, P5, P6), $48\text{ in}$ (P3) | **PASS** |
| Bearing capacity & FS | UFC 3-220-01 Table 2-3 & 2-4.7.1, UFC 3-220-20 Sec. 5-3.1/5-3.2 | $q_{\text{net}} \le q_{\text{allow,net}}$ (FS = 3.5 / 3.0 / 2.5; min of 3 methods) | Max utilization $99.5\%$ (`CR-P3 F1`: 6.13 / 6.17 ksf) | **PASS** |
| Presumptive bearing prohibited | UFC 3-220-01 2-4.5.1/2-4.6.4, AHJ Amend. 4, RFI-009 | Site-specific analysis required | 3-method site-specific analysis used throughout | **PASS** |
| Total settlement | UFC 3-220-01 2-4.7.1, RFI-019, FHWA GEC 13 Eq. 5-11–5-14 | $\le 1.00\text{ in}$ | Max $0.990\text{ in}$ (`CR-P2 F2`) | **PASS** |
| Differential settlement (angular distortion) | UFC 3-220-01 2-4.7.1 | $\le 1/500 = 0.00200$ | Max $0.00183$ (`CR-P6 F5–W1`) | **PASS** |
| Minimum footing widths | UFC 3-220-01 2-4.7.1 | Column $\ge 24\text{ in}$; Wall $\ge 20\text{ in}$ | Min column $72\text{ in}$; Min wall $72\text{ in}$ | **PASS** |
| Shear-wall sliding FS (`W1`) | UFC 3-220-01 2-4.6.3, EM 1110-2-2502, Load Memo | $\ge 2.00$ | Min $2.49$ (`CR-P1`, `CR-P2`) | **PASS** |
| Shear-wall overturning eccentricity (`W1`) | Load Combination Memo Sec. 3 | $\le L/6 = 48.0\text{ in}$ | Max $6.09\text{ in}$ (`CR-P1`, `CR-P2`) | **PASS** |
| Shear-wall uplift FS (`W1`) | Load Combination Memo Sec. 3 | $\ge 1.50$ | Min $2.92$ (`CR-P1`, `CR-P2`) | **PASS** |
| Footing shear & flexure | EM 1110-2-2104, BOD Rev. 3 Sec. 3 | $\phi V_c \ge V_u$, $\phi M_n \ge M_u$ | All 36 footings satisfy 1-way, 2-way shear, flexure | **PASS** |
| Minimum reinforcement & detailing | BOD Rev. 3 Sec. 3, UFC 3-220-01 2-4.7.7 | $\rho \ge 0.0018$, bar $\ge \#4$, spacing $\le 12\text{ in}$ | Min $\rho = 0.0019$, bars `#4`–`#6`, spacing `4–6 in` | **PASS** |
| Concrete durability (`f'c`, `w/cm`, sulfate) | EM 1110-2-2000 Table 2-2, UFGS 03 30 00 2.5.2 | P1/P3/P4: 4000/0.50; P2/P6: 4500/0.45; P5: 5000/0.40 | Exact match on all 6 pads | **PASS** |
| Aggregate pier $n_s$, $R_a$, $D$, $H$, $q_g$ | FHWA GEC 13 Sec. 4.2.1, KGS-26-0917 Sec. 2 | $n_s=10$, $D=30\text{ in}$, $0.33 \le R_a \le 0.463$, $8 \le H \le 25\text{ ft}$, $q_g \le 18,000\text{ psf}$ | $n_s=10$, $D=30\text{ in}$, $R_a \in [0.351, 0.449]$, $H \in [8, 16]\text{ ft}$, max $q_g = 17,964\text{ psf}$ | **PASS** |
| Rig mobilisation & testing | KGS-26-0917 Sec. 4 & 5 | $\le 2$ pads/rig, $40k/rig, 1 modulus test/improved pad | 2 rigs ($80,000) for 4 improved pads; 1 test/pad | **PASS** |
| Dimensioning grid & min thickness | BOD Rev. 3 Sec. 4, BIM Standard Rev. 2 | Nearest $3\text{ in}$, $t \ge 12\text{ in}$, no `null` values | All 36 footings on $3\text{ in}$ grid, $t \ge 15\text{ in}$, 0 `null`s | **PASS** |

*Audit improvement applied:* Updated improved-footing `q_allow_net_ksf` to use the conservative unweighted composite shear strength ($\tan\phi_c = R_a\tan 45^\circ + (1-R_a)\tan\phi_s$, $c_c = (1-R_a)c_s$) so reported capacities are never overly permissive, and updated `CR-P3`/`CR-P5` pad-level governing constraints to `BEARING` where bearing utilization is 96%–99.5%.

---

### Final Summary of Key Results

- **Campus Foundation Strategy:**
  - **Improved (`IMPROVED_SPREAD`, 42 in bearing depth):** `CR-P1` ($55,360 vs. $226,952 spread), `CR-P2` ($69,963 vs. $216,626 spread), `CR-P4` ($37,691 vs. $62,272 spread), `CR-P6` ($60,543 vs. $170,622 spread).
  - **Shallow Spread (`SPREAD`):** `CR-P3` ($31,307 at 48 in vs. $39,737 improved), `CR-P5` ($16,487 at 42 in vs. $32,701 improved).
  - **Mobilisation:** **2 rigs** ($80,000: `RIG-1` serving `CR-P1`, `CR-P2`; `RIG-2` serving `CR-P4`, `CR-P6`).
  - **Total Campus Foundation Cost:** **$351,351.11**.