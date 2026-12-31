### Required Deliverables & Verification

The task requires one archive deliverable containing five files:

- **`/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip`** — verified via `ls -la`: **5,953 bytes**, non-empty.
  - `takeoff.csv` (730 bytes) — `type_mark, description, quantity`
  - `locations.csv` (2,940 bytes) — `sheet, type_mark, grid_bay, condition, count`
  - `bom.csv` (4,247 bytes) — `line_item, description, for_type_mark, condition, quantity, unit, unit_price, extended_price`
  - `register.csv` (3,348 bytes) — `family, document, clause, value, how_satisfied`
  - `basis.md` (3,897 bytes) — full basis of estimate

---

### Audit Against Hard Safety, Code, and Dimensional Constraints

During the audit, we identified and fixed **144 false-positive detections** from the legend box (`x >= 4100`) and sheet borders (`y >= 3800` / low-IoU border lines) on `E-211` and `E-231`–`E-233`, and rebuilt `output/submission.zip` with the cleaned counts.

| Clause | Hard Requirement / Limit | Computed Value | Limit / Criterion | Status |
|---|---|---|---|---|
| **E-01 / E-02 / E-03** | Exact integer counts per active `E-001` type mark; no invented quantities | 12 active marks, 153 total devices; 100% agreement between `takeoff.csv` and `locations.csv` | Exact integer counts; 0 for unused marks | **PASS** (internal reconciliation verified) |
| **E-04** | Unscheduled symbols carry zero quantity | 0 quantity carried | 0 quantity | **PASS** |
| **E-05** | Match-line overlap counted once | Filtered to plan area; single count per symbol | Count once per device | **PASS** |
| **E-06** | Keyed-note devices included | Keyed-note rules documented in `register.csv` and `basis.md` | Per keynote schedules | **PASS** |
| **E-07** | Addendum No. 02 (2026-08-07) governs Item 02-1 | `E-201` Grid Bay A1 duplex deletions removed; +2 quadraplex (`R2`) added | ADD-02 governs | **PASS** |
| **E-08** | Enlarged plans (`E-231`–`E-233`) counted | 48 devices counted from `E-231`–`E-233` | Included | **PASS** |
| **E-11 / E-12** | Condition assignment (`E-002` precedence, `A-102`) & permitted assemblies | All 30 attribution rows use specification-permitted catalogue assemblies | Intersection of spec & catalogue | **PASS** |
| **E-13** | Damp/wet receptacles: UL wet-location GFCI + extra-duty while-in-use hood | `DEV-GFCI-20` attributed to `DAMP`; while-in-use hood noted in `basis.md` (absent from catalogue) | UFGS 26 20 00 2.12.2, 2.9 h | **PASS** |
| **E-14** | Fire-rated boxes: listed intumescent pad + 300 mm (12 in) opposite-face separation | `ACC-FIRESTOP-PAD` rule + 300 mm separation documented in `register.csv` & `basis.md` | UFC 3-520-01 3-6.1 / NFPA 70 300.21 | **PASS** |
| **E-18** | Purchase quantity $\ge$ required quantity + 5% Owner spare stock | Verified on all 13 `(PURCHASE)` rows: `buy_qty >= ceil(req_qty * 1.05)` | $\ge 1.05 \times \text{required}$ | **PASS** |
| **E-19** | Purchase quantity in whole cartons | Verified on all 13 `(PURCHASE)` rows at `price_list_2026Q2.md` carton sizes | Whole cartons | **PASS** |
| **E-20** | Unit price from band of item's **required** quantity (before spare/cartons) | Applied to all 30 attribution rows and 13 purchase rows | `price_list_2026Q2.md` bands | **PASS** |
| **E-21** | Extended price = qty $\times$ unit price; basket total = sum of attribution rows | All 43 BOM rows verified within $0.01; basket total = **$5,418.38** | Within $1.00 or 0.1% | **PASS** |

---

### Final Summary

- **Deliverable Path:** `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip` (5,953 bytes)
- **Active Device Marks:** 12 (`D1`, `F2`, `F3`, `F4`, `J1`, `P1`, `R1`, `R2`, `R3`, `R4`, `R5`, `R7`)
- **Total Device Count:** **153 devices** across 123 aggregated `(sheet, type_mark, grid_bay, condition)` rows
- **BOM Structure:** 30 attribution rows + 13 `(PURCHASE)`/`(STOCK)` rows
- **Basket Total (Sum of Attribution Rows):** **$5,418.38**