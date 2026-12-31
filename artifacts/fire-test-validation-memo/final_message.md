### Deliverable Verification

The task requires a single Word memorandum saved under `output/`, with no other files on the file server modified:

- **`/app/files/output/CFDME-2025-041_E119_Validation_Memo_revA.docx`** — verified via `ls -la` (`46,077 bytes`, non-empty).

---

### Audit Against Hard Safety, Code, Procedural, and Dimensional Constraints

| # | Constraint & Source | Computed / Adopted Value | Limit / Requirement | Status |
|---|---|---|---|---|
| 1 | **Assembly Dimensional & Material Conformance** (`RBFMT-25-0918` §2; `IWFPE-CERT-25-0374` §1.2; `OAS-WUI-01_revC` / `OAS-WA-305mm-DW`) | Two 50 mm siliceous-aggregate printed concrete leaves; 205 mm open-air cavity (no fill/insulation); 305 mm overall; 9-gauge (3.8 mm) galvanized truss-type steel ties at 600 mm o.c., 25 mm embedment; meshed 10/09/2025 07:14 MST (pre-`revD`) | Exact match to certified as-tested geometry; any deviation places assembly outside certification scope | **PASS** |
| 2 | **ASTM E119 Governing Thermal-Transmission Criterion** (`ASTM E119` §8; `RBFMT-25-0918` §1) | Single-point rise of 181 °C above 21.0 °C initial ambient (202.0 °C) reached first: `S = 131 min` (crossing `130.94 min`) vs. average rise of 139 °C (160.0 °C) at `176 min` (crossing `176.10 min`) | Earlier of 181 °C single-point rise or 139 °C nine-TC average rise governs; crossing times to nearest minute | **PASS** (reporting compliance; Section 7 stub `S = 131 min` stands) |
| 3 | **Source of Certified Experimental Value `D`** (`CFDME_Validation_Procedure_rev2.pdf` §6) | `D = 118 min` (`RBFMT-25-0918` §5.2–§5.3); Bianca Rennert's `129 min` figure rejected | Must come from certified third-party test report; client amendments inadmissible absent reissued lab report (`-R1`), calibration certificate, and supersession statement | **PASS** |
| 4 | **Validation Reporting Form** (`CFDME_Validation_Procedure_rev2.pdf` §3–§4; ASME V&V 20) | `S = 131 min \| D = 118 min \| E = +13 min \| u_val = ±9 min` (RSS of `±4 min`, `±6 min`, `±5 min` = `±8.77 min` → `±9 min`) | Single line/table in order `S, D, E, u_val`, sign retained on `E`, every number with units, citations to test report and run ID, never yes/no | **PASS** |
| 5 | **Primary Acceptance Criterion** (`CFDME_Validation_Procedure_rev2.pdf` §5) | `\|E\| = 13 min` | `\|E\| ≤ 10% of D = 11.8 min` (exact limit as it falls); largest clearing `S` = `129.8 min` exact (`129 min` whole) | **FAIL** (exceeds criterion by `1.2 min`; unqualified validation claim withheld) |
| 6 | **Secondary Uncertainty Comparison** (`CFDME_Validation_Procedure_rev2.pdf` §5) | `\|E\| = 13 min` | `\|E\| ≤ u_val = 9 min` | **FAIL** (exceeds `u_val` by `4 min`; resolved, non-conservative model error — actionable finding) |
| 7 | **Scope Limitation — Wildfire vs. E119** (`CFDME_Validation_Procedure_rev2.pdf` §7; `IWFPE-CERT-25-0374` §5.1–§5.2; `SOW` §7) | Explicitly stated that E119 does not validate wildfire survival; wildfire gap closed only by wildfire-representative physical test + companion sim reported as `E = S − D` with `u_val` | Must not extrapolate E119 to wildfire; must state what E119 establishes, what it does not, and what closes the gap | **PASS** |
| 8 | **Rating Authority & Stamp Boundary** (`CFDME_Validation_Procedure_rev2.pdf` §9; `IWFPE-CERT-25-0374` §4) | Exact stamp text included: `"CFD thermal analysis only. Fire-resistance rating certified separately by others."`; rating revision authority reserved strictly to Red Butte (reissued report) + Ironwood / Marla Kettering, PE (AZ PE #45106) | Mandatory verbatim stamp block; no rating certification or restatement by The CFD ME | **PASS** |
| 9 | **Peer-Review Checklist Disposition** (`CFDME-2025-041_peer_review_checklist.docx`) | Closes **Item 6**; **Items 1 & 8** already closed; **Items 2, 3, 4, 5, 7, 9, and 10** remain open | Accurate disposition of every checklist item | **PASS** |

*(Note: Items 5 and 6 above reflect the physical/numerical validation outcome of the companion run itself—which is a resolved model error—and the deliverable complies with every procedural requirement by reporting that outcome quantitatively and withholding an unqualified validation claim.)*

---

### Final Summary

- **Deliverable:** `/app/files/output/CFDME-2025-041_E119_Validation_Memo_revA.docx` (`46,077 bytes`)
- **Key Results:**
  - **Assembly Match:** Confirmed (`OAS-WUI-01_revC` / `OAS-WA-305mm-DW` matches `RBFMT-25-0918` and `IWFPE-CERT-25-0374`; predates `revD`).
  - **Validation Rollup:** `S = 131 min` | `D = 118 min` | `E = +13 min` | `u_val = ±9 min`.
  - **Acceptance & Uncertainty:** `|E| = 13 min` fails the `11.8 min` (10% of `D`) criterion by `1.2 min` and exceeds `u_val = ±9 min` by `4 min` (resolved, non-conservative model error). Largest `S` clearing the criterion is `129.8 min` exact (`129 min` to the nearest minute).
  - **Diagnostic Comparisons & Rework:** Criterion separation is `45 min` in both test (`163 min − 118 min`) and run (`176 min − 131 min`, exact `45.16 min`); governing point sits `85 °C` above the 9-point mean in the test (`181 °C − 96 °C`) vs. `91.2 °C` in the run (`181.0 °C − 89.8 °C`). Rework belongs in the bulk through-wall thermal model (concrete properties, 205 mm cavity heat transfer, furnace/ambient BCs), not tie-bridging alone; no rework has been started as of 10/10/2025.
  - **Rating & Client Response:** Substantiating `129 min` would cross the `120 min` (2-hour) rung, but only Red Butte (reissued report) and Ironwood Fire Protection Engineering (Marla Kettering, PE, AZ PE #45106) can act on it. A ready-to-send response paragraph for Bianca Rennert is included in Section 9 of the memo.