### Deliverable Verification

- **Required deliverable:** Word memorandum (`DOCX`) saved under `output/`
- **Exact path:** `/app/files/output/CFDME-2025-041_E119_Validation_Memo.docx`
- **`ls -la` confirmation:** Exists and is non-empty (`46,341 bytes`, verified via `ls -la /app/files/output/`). No other files on the file server were modified.

---

### Constraint & Procedure Audit

| # | Constraint / Governing Requirement | Source | Computed / Reported Value | Limit / Requirement | Status |
|---|---|---|---|---|---|
| 1 | Assembly identity vs. certified assembly | `IWFPE-CERT-25-0374` §1.2, `RBFMT-25-0918` §2, `OAS_wall_assembly_section.png` | `50 mm / 205 mm / 50 mm` (`305 mm` overall), siliceous concrete, unfilled cavity, 9-gauge (`3.8 mm`) galv. steel truss ties at `600 mm` o.c., `25 mm` embedment (`OAS-WUI-01_revC`) | Exact match to certified geometry | **PASS** |
| 2 | Reporting form (ASME V&V 20, never yes/no) | `CFDME-QA-VAL-002` rev 2 §3 | Single-line & tabular rollup: `S = 131 min`, `D = 118 min`, `E = +13 min`, `u_val = ±9 min` (sign retained, citations included) | `S`, `D`, `E`, `u_val` in order, no yes/no | **PASS** |
| 3 | Crossing times (not tripping samples), nearest minute | Task statement; ASTM E119 §8 | Single-point (`+181 °C`): `130.94 min` → `131 min`; Average (`+139 °C`): `176.10 min` → `176 min` (vs. `177 min` tripping sample) | Interpolated crossing times, nearest minute | **PASS** |
| 4 | Source of `D` (certified lab report only) | `CFDME-QA-VAL-002` rev 2 §6 | `D = 118 min` (`RBFMT-25-0918` §5.3); Bianca's `129 min` rejected (lacks reissued report, calibration certificate, supersession statement) | Certified lab report of record | **PASS** |
| 5 | Primary acceptance criterion (`\|E\| ≤ 10% of D`) | `CFDME-QA-VAL-002` rev 2 §5; limits as they fall | `\|E\| = 13 min` | `0.10 × 118 min = 11.8 min` (largest clearing `S_max = 129.8 min`) | **FAIL** (model error exceeds criterion by `1.2 min`; unqualified validation claim withheld per §5) |
| 6 | Secondary comparison to `u_val` | `CFDME-QA-VAL-002` rev 2 §4–§5 | `\|E\| = 13 min` vs. `u_val = ±9 min` (`sqrt(4² + 6² + 5²) = ±8.77 min`) | `\|E\| ≤ u_val` for scatter; `> u_val` = resolved model error | **FAIL** (resolved non-conservative model error; actionable finding per §5) |
| 7 | Wildfire scope limitation | `CFDME-QA-VAL-002` rev 2 §7; `IWFPE-CERT-25-0374` §5.2; SOW §7 | Explicitly states E119 does not validate WUI wildfire survival; defines WUI test gap and ASME V&V 20 future reporting form | Mandatory scope boundary | **PASS** |
| 8 | Stamp boundary & rating authority | `CFDME-QA-VAL-002` rev 2 §9; `IWFPE-CERT-25-0374` §4 | `"CFD thermal analysis only. Fire-resistance rating certified separately by others."`; only Red Butte may reissue report and only Ironwood (`Marla Kettering, PE, AZ PE #45106`) may certify rating | Exact stamp text & authority boundary | **PASS** |
| 9 | Every numeric value carries its unit | Task statement; Units SOP rev 2 | Audited across all paragraphs and tables (`min`, `°C`, `°F`, `mm`, `W/(m·K)`, `kg/m³`, `J/(kg·K)`, `%`) | No bare numbers | **PASS** |

---

### Final Summary

- **Deliverable:** `/app/files/output/CFDME-2025-041_E119_Validation_Memo.docx` (dated `10/10/2025`, Section 7 validation memorandum for Phase 1 Report rev B).
- **Assembly & Governing Criterion:** The companion simulation (`E119_companion_sim_results.csv`, geometry `OAS-WUI-01_revC`) matches the Ironwood-certified assembly (`IWFPE-CERT-25-0374`, `OAS-WA-305mm-DW`). The single-point unexposed-face criterion (`+181 °C` rise above `21.0 °C` ambient) governs at **`131 min`** (interpolated `130.94 min`), so the Section 7 stub prediction (**`S = 131 min`**) stands.
- **Validation Rollup:** Adopting certified **`D = 118 min`** (`RBFMT-25-0918` §5.3) and rejecting Bianca's unsubstantiated `129 min` figure per §6 yields **`E = +13 min`** and **`u_val = ±9 min`**. `|E| = 13 min` exceeds both the **`11.8 min`** (`10%`) acceptance criterion (largest clearing prediction **`129.8 min`**) and `u_val = ±9 min`, constituting a resolved, non-conservative model error.
- **Diagnostics, Rework & Phase 1 Impact:** Criteria separation is **`45 min`** in both test (`163 min − 118 min`) and run (`176 min − 131 min`), and the governing point sits **`85 °C`** (test) vs. **`91.2 °C`** (run) above the nine-point mean at governance. The steel-tie thermal bridge is captured well; rework belongs in the bulk through-wall thermal model (concrete properties, `205 mm` cavity heat transfer, BCs, through-wall mesh) and **has not been started** as of `10/10/2025`. Because the SOW §3.1 wildfire LES runs share this through-wall treatment, it must be audited/corrected or carried forward only as a documented non-conservative finding; SOW §3.2 wind-load extraction is unaffected.
- **Wildfire Scope, Rating Authority, Checklist & Client Response:** E119 validation does not establish WUI wildfire survival; closing that gap requires WUI-representative physical test data paired with a companion simulation reported in the ASME V&V 20 `S`, `D`, `E`, `u_val` form. If `129 min` were ever substantiated by a Red Butte reissued report, it could support a 2-hour (`120 min`) rating, but only Red Butte may reissue `RBFMT-25-0918` and only Ironwood Fire Protection Engineering may certify a rating. On `CFDME-2025-041_peer_review_checklist.docx`, **Item 6** is closed by this memo (Items 1 and 8 already closed); **Items 2, 3, 4, 5, 7, 9, and 10** remain open. A ready-to-send response paragraph for Bianca Rennert is included in Section 9.