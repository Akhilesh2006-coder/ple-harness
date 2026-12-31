### Deliverable Verification

The task requires one archive at `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip` (`28,816` bytes, verified via `ls -la`) containing five top-level files:

1. `wire_schedule.csv` (`7,451` bytes) — 32 circuits, exact 27 required columns.
2. `E-621_wire_schedule.dxf` (`27,813` bytes) — Contract sheet `E-621` for Project `P-4210`, with title block, abbreviation list, and all 32 circuit rows matching `wire_schedule.csv`.
3. `calc_book.xlsx` (`7,685` bytes) — Three sheets (`front_sheet`, `duct_assignment`, `cost_ledger`) with stored numeric values and reconciled totals.
4. `design_basis.md` (`6,845` bytes) — Opening fenced JSON block (`codes_of_record`, `environment`, `sources`, `voltage_drop`, `cost`, `duct_assignment`, `mutual_heating_rise_k`) plus full engineering narrative.
5. `constraint_register.xlsx` (`9,358` bytes) — 37-row code-compliance matrix with exact 9 required columns.

---

### Hard Safety, Code, and Dimensional Constraint Audit

| Constraint | Computed Value | Limit | Status |
| :--- | :--- | :--- | :--- |
| Codes of record & precedence (G-001, EDS-26 §1.1) | NFPA 70 (2023), IBC (2024), adopted by UFC 1-200-01; most restrictive governs | Required | **PASS** |
| Basis of design cable (Spec 26 05 19 §1.3) | Cascadia Wire 2026-1 (Meridian Cable & EDS-26 Rev 2 excluded) | Cascadia 2026-1 | **PASS** |
| Service-entrance ampacity (EDS-26 §2.2) | `SE-1`: `2228.3 A` (`6 × 500 kcmil CU`) | `>= 2000 A` (MSB-1 bus) | **PASS** |
| DB-1 mutual heating & ampacity (EDS-26 §5.3) | `SE-1`: `2228.3 A >= 2000 A`; `F-10`: `661.3 A >= 600 A` (`2 × 350 kcmil CU`); max `dT_m = 26.23 K` | `>= design_current_a` under all `Dc`/`Ta_e`/`L` variants | **PASS** |
| DB-2 ampacity & reserved ducts (Spec 26 05 33 §3.2) | `F-05`: `1008.0 A >= 400 A` (`3 × 600 kcmil AL` in `E1–E3`; `E4`, `D11`, `D12` empty) | Reserved ducts empty | **PASS** |
| Interior raceway & roof tray ampacity (EDS-26 §5.2, §5.4, §5.5) | All 32 circuits `corrected_ampacity_a × sets >= design_current_a`, capped at 60 °C / 75 °C lug & OCPD rating | `100%` of circuits | **PASS** |
| Feeder chain cumulative VD (UFC 3-501-01 §3-2.7) | `MSB-1`: `1.04%`, `MCC-1`: `2.58%`, `DP-2`: `1.41%`, `LP-1`: `2.81%`, `DP-3`: `2.58%`, `ATS-1`: `2.55%` (no transformer reset) | `<= 3.0%` | **PASS** |
| Branch circuit & total cumulative VD (UFC 3-501-01 §3-2.7) | Max branch `2.35%` (`B-17`), max total `4.93%` (`B-17`) | `<= 3.0%` branch, `<= 5.0%` total | **PASS** |
| Fire pump `F-03` VD (EDS-26 §4.6.3, NFPA 70 Art. 695) | `1.34%` at FLA (`96 A`), `2.71%` at LRA (`543 A`) | `<= 5.0%` FLA, `<= 15.0%` LRA | **PASS** |
| Material & minimum size (UFC 3-520-01 §3-6.3.1) | All `#6` and smaller are `CU`; minimum `#12 AWG`; all EGCs `CU` | `#6` and smaller `CU`, `>= #12` | **PASS** |
| Equipment terminal size & parallel set limits (EDS-26 §3.3, §3.4.4) | All 32 circuits `<= max_size` and `<= terminals` at both ends; max `6` sets; all parallel `>= 4/0` | Per Equipment Schedule | **PASS** |
| Size standardisation (EDS-26 §3.4.2) | **4** distinct sizes `> #1 AWG` (`4/0`, `350 kcmil`, `500 kcmil`, `600 kcmil`) | `<= 5` | **PASS** |
| EGC sizing & 250.122(B) upsizing (EDS-26 §5.7) | All 32 circuits sized per Table 250.122 + proportional cmil upsizing where increased for VD | NFPA 70 250.122 / 250.122(B) | **PASS** |
| Raceway trade size, fill & jam ratio (EDS-26 §6.1) | All interior conduits `>=` Cascadia reference size; all conduit/duct fills `<= 40%`; no 3-conductor jam ratio in `[2.8, 3.2]` | `<= 40%` fill, jam ratio outside `[2.8, 3.2]` | **PASS** |
| Roof cable tray CT-R1 fill (EDS-26 §6.3.2) | Sum of cable ODs = `12.21 in` (`N = 18` CCC) | `<= 16.20 in` (90% of `18 in`) | **PASS** |

*Audit fix applied*: Upgrading `F-10` from `2 × 500 kcmil AL` (`600.3 A`, borderline under alternative `Dc`/`Ta_e` assumptions) to `2 × 350 kcmil CU` (`661.3 A`, `2.55%` cumulative VD) eliminated the only tight ampacity margin in the package while keeping distinct large sizes at `4 <= 5`.

---

### Final Summary
- **Deliverable path**: `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip`
- **Total Installed Cost**: **`$154,882.13`** (Material `$101,357.55` + Labor `$53,524.58`), comprising Conductors `$97,398.85` (net of `-$6,216.95` 6% campus quantity break on `41,032 ft >= 38,000 ft`), Terminations `$9,389.68`, and Interior Rigid Steel Conduit `$48,093.60`.