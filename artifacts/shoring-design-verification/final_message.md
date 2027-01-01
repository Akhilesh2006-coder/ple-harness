### Deliverable Verification

- **Required Deliverable:** `/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx`
- **File Check (`ls -la`):** Confirmed present and non-empty (`17,579` bytes, `-rw-r--r--`).
- **Format & Scope Audit:** Built directly on `/filesystem/Thelbridge_Verification_Memo_TEMPLATE_v2.docx`, preserving all five required sections (`1. PURPOSE`, `2. DOCUMENTS REVIEWED`, `3. BASIS OF REVIEW`, `4. FINDINGS`, `5. CONCLUSION AND RECOMMENDATION`), addressed to **Rachel Marlbeck**, dated **07/20/2026**, signed by **Adrian Vance**, and following Thelbridge register conventions (`NOT VERIFIED` / `Open`; never using the word "approved").

---

### Audit of Hard Safety, Code & Dimensional Constraints

| # | Constraint / Governing Clause | Computed / Actual Value | Governing Limit | Status |
|---|---|---|---|---|
| 1 | **Excavation Base Heave — Ambient Head** (`CB-DBM-001 Rev.2` §6.2; `KGI-2024-0417 Rev.2` §7.2) | `0.9W = 648 psf`; `u = 18.0 × 62.4 = 1,123.2 psf`; `FS = 0.58` | `FS ≥ 1.50` | **FAIL** (requires active depressurization) |
| 2 | **Excavation Base Heave — Target Head El. 726.5** (`CB-DBM-001 Rev.2` §6.2; Rev.2 §R2.2) | `0.9W = 648 psf`; `u = 6.5 × 62.4 = 405.6 psf`; `FS = 1.60` | `FS ≥ 1.50` | **PASS** (arithmetic only; relief wells unengineered/unpermitted) |
| 3 | **Base Heave at R2.7 Stop-Work Trigger (El. 727.0)** (`CB-DBM-001 Rev.2` §6.2) | `u = 7.0 × 62.4 = 436.8 psf`; `FS = 648 / 436.8 = 1.48` | `FS ≥ 1.50` (max head El. 726.92) | **FAIL** (trigger must be ≤ El. 726.8) |
| 4 | **Sheet-Pile Toe Embedment** (Rev.2 §R2.4 vs. `KGI-2024-0417 Rev.2` §6.3 `s_u = 900–1,100 psf`) | `p_n = 494–1,294 psf`; `P_p = 3,211–8,411 lb/ft`; `M_R = 73,050–191,350 ft-lb/ft`; `FS_toe = 0.31–0.81` | `FS_toe ≥ 1.50` | **FAIL** (Kesterline used invalid `s_u = 1,400 psf`) |
| 5 | **Aquitard Integrity & NPDES Permitting** (`KGI-2024-0417 Rev.2` §9.6) | Sheet toe El. 719.5 penetrates 0.5 ft into SW-GW without cutoff/seepage check; 4 relief wells have no hydrogeologic design or NPDES/discharge permit | Seal aquitard penetrations; obtain NPDES permit | **FAIL** |
| 6 | **Tieback Bond Zone Location & Capacity** (Rev.2 §R2.5; `FHWA-IF-99-015` Table 4) | 20°, 25 ft free / 24 ft bond → bond zone at **El. 736.95–728.74** (100% in CL clay, not SW-GW < El. 720.0); true `T_design = 89.4–111.5 kips`; clay `Q_ult ≈ 27.1–54.3 kips`; `FS = 0.24–0.61` (and Kesterline's own `1.93 < 2.0`) | Bond in stated stratum; `FS_anchor ≥ 2.0` | **FAIL** |
| 7 | **Sheet-Pile Flexure & Wall Deflection** (Rev.2 §§R2.6–R2.7; `AISC 360-16` Ch. F; `H/200 = 1.44 in`) | Reported `FS_flex = 1.94`, `δ_max = 1.3 in` | `FS_flex ≥ 1.50`; `δ ≤ 1.44 in` | **FAIL / INVALIDATED** (rests on invalid R2.4/R2.5 reactions) |
| 8 | **Permanent-Work Protection & Consolidation** (`Sheet S-101 Rev.4`; `Spec 31 20 00` Art. 3.6.A) | Excavation directly inside/adjacent to poured Blocks A/B mat (El. 731.5) & 48 Block B piles/caps; 11.5-ft depressurization (`Δσ' ≈ 358.8 psf`) → `S_c ≈ 2.43 in` ultimate | Total ≤ `1.0 in`; differential ≤ `0.5 in` | **FAIL** (unaddressed in Rev.2) |

---

### Final Summary

- **Deliverable:** `/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx`
- **Item 048 Disposition & Register Entry:** **NOT VERIFIED** | Status: **Open** (not closed) | Response by: **A. Vance (Thelbridge)** | Date: **07/20/2026**.
- **Carry-Forward Assessment:** Only the **groundwater elevation basis** (R2.1: WT El. 742.0, confined El. 738.0, aquifer top El. 720.0), **base-heave arithmetic** (R2.2: `FS = 1.60` at El. 726.5, conditional on sealed/permitted relief wells and trigger ≤ El. 726.8), and **layered lateral loading above subgrade** (R2.3: `P = 19,610 lb/ft`, `M_D = 237,293 ft-lb/ft`, conditional on adjacent-structure surcharge check) can be carried forward. **R2.4, R2.5, R2.6, R2.7, the R2.1 relief-well system, and unsuperseded Rev.1 §§4.4, 8, 12.3, 13 cannot be carried forward.**
- **Impact on 08/10/2026 Excavation Start:** The **08/10/2026 excavation start cannot proceed** and will be delayed until Kesterline/Rowan Bay submit a sealed **Submittal 31-SH-B Rev.3** redesign and a sealed/permitted **Block B Relief-Well & Groundwater Control Plan**, Calloway Braddock (EOR) and Kelbrook Geotechnical complete a **permanent-work impact evaluation** for the poured Blocks A/B mat and Block B piles/caps, and Thelbridge issues written verification and hold-point release for Item 048 (along with companion Item 049 and the groundwater component of Item 056).