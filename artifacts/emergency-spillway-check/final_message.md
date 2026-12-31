### 1. Required Deliverable & Verification

The task requires one deliverable:
- **`/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx`** — Technical memorandum to Callaway Land Partners (Garrett Nokes, VP Land Development) for Max Braddock's signature, dated October 31, 2026.

`ls -la` confirmation:
```text
-rw-r--r-- 1 gemini gemini 45082 Dec 31 05:44 /filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx
```
The file exists at the exact required path, is non-empty (45,082 bytes), and was verified via `python-docx` (43 paragraphs, 4 structured tables).

---

### 2. Audit Against Hard Safety, Code, and Dimensional Constraints

| Hard Safety / Code / Dimensional Constraint | Source Record / Clause | As-Drawn Sheet C-9 Value | Revised Sheet C-9 Value | Limit / Requirement | Status (Revised) |
|---|---|---|---|---|---|
| **Emergency Spillway Design Discharge (Plugged Principal Outlet)** | `DSR_Master_Drainage_Study.pdf` (App. C-2, D-1); `DSR_Ph3_Hydrology_Worksheet.xlsx` (Peak Flows); CCRFCD HCDDM | **31.04 cfs** at $H = 0.7000\text{ ft}$ ($C = 2.65\text{ ft}^{1/2}/\text{s}$, $L = 20.0\text{ ft}$) — **FAIL** (57.36 cfs short) | **88.4 cfs** at $H = 0.6761\text{ ft}$ ($C = 2.65\text{ ft}^{1/2}/\text{s}$, $L = 60.0\text{ ft}$) | $\ge 88.4\text{ cfs}$ without overtopping berm | **PASS** |
| **Freeboard Above Emergency Spillway WSEL** | CCRFCD HCDDM; `CC-PW_1stReview_Comments_10092026.pdf` (Comment G-4) | **−0.71 ft** (WSEL 2,859.91 ft overtops 2,859.20 ft berm) — **FAIL** | **1.0239 ft** (1.02 ft; berm 2,860.20 ft − spillway WSEL 2,859.1761 ft) | $\ge 1.00\text{ ft}$ | **PASS** |
| **Freeboard Above 100-Year WSEL** | CCRFCD HCDDM; `CC-PW_Ph2_Comments_1st_2nd.pdf` (Comment G-3) | **1.29 ft** (2,859.20 ft − 2,857.91 ft) | **2.29 ft** (2,860.20 ft − 2,857.91 ft) | $\ge 1.00\text{ ft}$ | **PASS** |
| **Internal Elevation / Freeboard Arithmetic Consistency** | `DSR_Ph3_Improvement_Plans_C1-C9.pdf` (Sheet C-9 Storage Table, Detail, Notes) | Detail: **0.71 ft**; Note 5: **0.60 ft**; Actual: **0.59 ft** — **FAIL** | **0.59 ft** (2,858.50 ft − 2,857.91 ft) reconciled everywhere | Exact match across table, detail, and notes | **PASS** |
| **Phase 3 Detention Storage Allocation** | `DSR_Master_Drainage_Study.pdf` (Table 4-1, App. D-2); `FCD_MDS_Acceptance_Letter.pdf` (02/28/2022) | **6.40 ac-ft** at 100-yr WSEL 2,857.91 ft | **6.40 ac-ft** at 100-yr WSEL 2,857.91 ft (unchanged) | $\ge 6.4\text{ ac-ft}$; fixed at CCRFCD acceptance | **PASS** |
| **Shared Outfall 100-Year Discharge Cap** | `DSR_Master_Drainage_Study.pdf` (§5.2); `FCD_MDS_Acceptance_Letter.pdf` | $Q_{100} \le 78\text{ cfs}$ (140.0 ac site) | $Q_{100} \le 78\text{ cfs}$ (unchanged; principal outlet unchanged) | $\le 78\text{ cfs}$ | **PASS** |
| **Storm Drain HGL Tailwater & Freeboard** | `DSR_Ph3_StormDrain_HGL.xlsx` (Inputs & HGL Summary tabs) | Design TW **2,857.91 ft**; Sensitivity TW **2,858.50 ft** (min. FB 1.29 ft at S-15) | Design TW **2,857.91 ft**; Sensitivity TW **2,858.50 ft** (unchanged) | $\ge 0.50\text{ ft}$ freeboard at all structures | **PASS** |
| **MDS Amendment Trigger Avoidance** | `FCD_MDS_Acceptance_Letter.pdf` (p. 2); `DSR_Master_Drainage_Study.pdf` (§4.4, §7.3) | Prelim file `DSR_Ph3_Detention_Calc_prelim.xlsx` (65% imp., 66.5 ac, 8.1 ac-ft) would trigger amendment | Quarantined prelim file; held 40.0 ac, 42% imp., 2.38/3.18 in., 6.40 ac-ft | No departure from accepted MDS parameters | **PASS** |
| **Spillway Width Fit on East Berm** | `DSR_Ph3_Improvement_Plans_C1-C9.pdf` (Sheets C-6 & C-9) | $L = 20.0\text{ ft}$ on 195 ft east berm | $L = 60.0\text{ ft}$ on 195 ft east berm | $L \le 195\text{ ft}$ | **PASS** |
| **Downstream Apron & Cutoff Protection** | `CC-PW_1stReview_Comments_10092026.pdf` (G-4); Sheet C-6 Note 5 (Clark County SD-402) | 15 ft × 20 ft grouted rip-rap, no chute section or cutoff walls — **FAIL** | 60.0 ft wide 3H:1V armored chute + 60.0 ft × 15.0 ft grouted rip-rap apron ($D_{50} = 12\text{ in.}$, 24 in. thick) + 3.0 ft concrete cutoff walls | Full width & scour protection per SD-402 / HCDDM | **PASS** |

---

### 3. Final Summary of Deliverable & Key Results

- **Deliverable:** `/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx` (Technical Memorandum from Max Braddock, PM, Sundial Engineering & Survey, to Garrett Nokes, VP Land Development, Callaway Land Partners, dated 10/31/2026).
- **Q1 — Can we answer G-4 with Sheet C-9 today?** **NO.** The as-drawn 20.0 ft weir passes only **31.04 cfs** at top of berm (**2,859.20 ft**) and overtops by **0.71 ft** under the **88.4 cfs** 100-year peak inflow (plugged-outlet condition). Sheet C-9 also has conflicting elevation math (**0.71 ft** vs. **0.60 ft** vs. actual **0.59 ft**) and omits sizing calculations, chute profile, and apron scour details.
- **Q2 — Do the revisions trigger a Master Drainage Study amendment?** **NO**, provided we hold strictly to the accepted February 2022 MDS parameters (**40.0 ac**, **42%** impervious, **6.40 ac-ft** at **2,857.91 ft**, spillway crest **2,858.50 ft**, **$Q_{100} \le 78\text{ cfs}$** shared outfall cap) and formally quarantine MRO's 09/25/2026 preliminary detention workbook (`DSR_Ph3_Detention_Calc_prelim.xlsx`).
- **Q3 — Required revised Sheet C-9 spillway detail and basin notes:** Hold spillway crest at **2,858.50 ft** (**0.59 ft** above 100-yr WSEL **2,857.91 ft**), widen the broad-crested weir to **$L = 60.0\text{ ft}$**, and raise the top of berm to **2,860.20 ft** (+1.00 ft), yielding $H = 0.6761\text{ ft}$ (spillway WSEL **2,859.18 ft**) and **1.02 ft** of freeboard above the emergency spillway WSEL (**2.29 ft** above 100-yr WSEL). Add dimensioned longitudinal/transverse sections, on-sheet sizing calculations, **60.0 ft** wide armored 3H:1V chute and **60.0 ft × 15.0 ft** grouted rip-rap apron ($D_{50} = 12\text{ in.}$) with **3.0 ft** cutoff walls, and reconcile all C-9 notes, storage table, sections, outlet headwall, access ramp, and Sheet C-6.
- **Q4 — Where overflow ends up:** Overflow exits the east berm weir (**2,858.50 ft**), drops **5.50 ft** down the 3H:1V armored chute to the apron at natural grade (**2,853.00 ft**), flows through a downstream open swale within HOA-maintained **Common-Area Parcel "E"**, exits at the **Windmill Lane** gutter line, and travels west to the southwest shared outfall to the CCRFCD regional facility. Revised Sheets C-6 and C-9 must add a dimensioned Parcel "E" overflow swale section (sized for **88.4 cfs**) and curb/sidewalk discharge detail to confirm containment within Parcel "E" and safe Windmill Lane conveyance.