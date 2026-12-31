### Deliverable Audit

| Required Deliverable | Exact Full Path | Exists & Non-Empty (`ls -la`) |
|---|---|---|
| Verification Memorandum for Package A Register Item 051 | `/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx` | Confirmed (`14,253 bytes`, `-rw-r--r--`) |

**Format & Header Compliance:**
- Built from `/filesystem/Thelbridge_Verification_Memo_TEMPLATE_v1.docx`, preserving the Thelbridge letterhead and all five template sections (`1. PURPOSE`, `2. DOCUMENTS REVIEWED`, `3. BASIS OF REVIEW`, `4. FINDINGS`, `5. CONCLUSION AND RECOMMENDATION`).
- Issued from **Rahul Nimkar, Geotechnical Reviewer**, to **Adrian Vance, Project Engineer**, copied to **Rachel Marlbeck**, dated **07/20/2026**.
- Uses Thelbridge register disposition terminology (**NOT VERIFIED**); does not use the word "approved."

---

### Audit Against Hard Safety, Code, and Dimensional Constraints

| Constraint / Criterion | Source Clause | Computed / Observed Value | Governing Limit | Pass / Fail |
|---|---|---|---|---|
| **Allowable Net Bearing Pressure (Stratum 1 SP-SM Sand)** | Kelbrook GIR `KGI-2024-0417 Rev.2`; DBM Rev.2 §9; `CB-GEO-007` Sheet 2 | $3,450\text{–}3,730\text{ psf}$ (max $3,730\text{ psf}$ at F-C6) | $\le 4,000\text{ psf}$ | **PASS** |
| **Completeness of Settlement Analysis (1D Consolidation of Stratum 2 CL Clay)** | Kelbrook GIR `KGI-2024-0417 Rev.2` §§1, 8.1, 9.1 | Omitted in `CB-GEO-007` Rev.0 Sheet 4 (*"Not computed"*) | Must be explicitly computed using $C_c = 0.28$ | **FAIL** |
| **Maximum Total Settlement** | Spec Section 31 20 00 Rev.3, Art. 3.6.A; DBM Rev.2 §7.3; `CB-GEO-007` Cover | $S_i = 0.90\text{ in}$ + $S_c = 5.12\text{–}5.42\text{ in}$ $\Rightarrow$ **$6.02\text{–}6.32\text{ in}$** | $\le 1.0\text{ in}$ | **FAIL** ($>6\times$ limit) |
| **Maximum Differential Settlement** | Spec Section 31 20 00 Rev.3, Art. 3.6.A; DBM Rev.2 §7.3 | Monitored $0.30\text{ in}$ overall / $0.23\text{ in}$ adjacent as of `06/26/2026`; long-term predicted $\gg 0.5\text{ in}$ | $\le 0.5\text{ in}$ over $30\text{ ft}$ | **FAIL** (long-term) / Increasing |
| **Angular Distortion Limit** | `CB-GEO-007` Cover (AISC Design Guide 3 / Bjerrum) | Monitored $1/1,252$ (24 ft) to $1/1,357$ (26 ft) as of `06/26/2026`; long-term predicted $\gg 1/500$ | $\le 1/500$ | **FAIL** (long-term) |
| **Field Settlement Monitoring & Hold Trigger** | Spec Section 31 20 00 Rev.3, Art. 3.6.B–C; Owner Directive `07/06/2026` | $-0.61\text{ in}$ at MP-7 on `06/26/2026`, accelerating ($-0.07\text{ in}$ / 14 days = $-0.005\text{ in/day}$; breaches $1.0\text{ in}$ in ~78 days) | Notify EOR in writing; **no additional load** until written disposition | **HOLD TRIGGERED** |

*(Because this is an independent verification review of an existing non-conforming design rather than a new design, the failing constraints are properly documented and enforced through a **NOT VERIFIED** disposition and mandatory loading hold.)*

---

### Final Summary

- **Deliverable & Location:** `/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx`
- **Disposition:** **NOT VERIFIED** — Item 051 cannot be closed by the `07/20/2026` deadline; no additional load may be applied to Block C per Spec 31 20 00 Article 3.6.B until a written engineering disposition is issued and verified.
- **Key Results:**
  - `CB-GEO-007` (Rev.0) computes only immediate settlement ($S_i = 0.70\text{–}0.90\text{ in}$) and leaves Sheet 4 (*Consolidation*) uncomputed.
  - Independent 1D consolidation analysis of the 18-ft (216-in) normally-consolidated Stratum 2 CL clay ($C_c = 0.28$, $C_r = 0.045$, $e_0 = 0.92$, $\sigma'_0 = 1,850\text{ psf}$, $\sigma'_p = 1,900\text{ psf}$, $\Delta\sigma = 900\text{ psf}$) yields $S_c = \mathbf{5.12\text{ in}}$ (two-branch) to $\mathbf{5.42\text{ in}}$ (GIR §8.1 NC formula), giving total settlement $S_{\text{total}} = \mathbf{6.02\text{–}6.32\text{ in}}$ against the **1.0 in** limit.
  - Time-rate analysis ($c_v = 4.4 \times 10^{-4}\text{ cm}^2/\text{s}$, $H_{dr} = 9\text{ ft}$) yields $t_{50} \approx 390\text{ days}$ ($1.07\text{ yr}$) and $t_{90} \approx 1,679\text{ days}$ ($4.60\text{ yr}$), consistent with the active, accelerating field settlement recorded in `SM-BLKC-2026-Rev14` ($-0.61\text{ in}$ at MP-7 on `06/26/2026`).
- **Required Actions Before Closure:**
  1. **Calloway Braddock Structural Engineers, LLC (Gregory Nash, PE — EOR):** Issue sealed `CB-GEO-007 Rev.1` completing Sheet 4 (1D consolidation, time-rate, differential settlement, and angular distortion) and a formal written foundation remediation disposition and sealed remediation design.
  2. **Kelbrook Geotechnical, Inc.:** Provide written geotechnical concurrence with the EOR's revised consolidation analysis, remediation parameters, and aquitard-sealing details (per `KGI-2024-0417 Rev.2` §9.6).
  3. **Rowan Bay Constructors, Inc. (Marcus Whitfield / Dennis Halloran, PLS):** Suspend additional loading on Block C and increase settlement monitoring (MP-1 through MP-12) from biweekly to weekly with immediate transmittal per Spec 31 20 00 Article 3.6.B–C.