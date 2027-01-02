### Deliverable Verification

- **Required Deliverable:** Verification Memorandum for Package A Verification Register Item 051
- **Exact Path:** `/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx`
- **`ls -la` Confirmation:**
  ```
  -rw-r--r-- 1 gemini gemini 14207 Jan  2 09:17 /filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx
  ```
  Confirmed: file exists at the exact requested path, is non-empty (14,207 bytes), uses the attached Thelbridge memorandum template with all five required sections preserved, and is addressed from **Rahul Nimkar, Geotechnical Reviewer**, to **Adrian Vance, Project Engineer**, copied to **Rachel Marlbeck**.

---

### Audit Against Governing Safety, Code, and Dimensional Constraints

| Governing Requirement / Constraint | Source / Clause | Computed / Observed Value | Allowable Limit | Status |
|---|---|---|---|---|
| **Maximum total settlement** | Spec 31 20 00 Art. 3.6.A; CB-GEO-007 Cover; Verification Register | **$6.02\text{ in}$** (bilinear: $0.90\text{ in } S_i + 5.12\text{ in } S_c$) / **$6.32\text{ in}$** (GIR §8.1 NC eq.: $0.90\text{ in } S_i + 5.42\text{ in } S_c$); primary consolidation alone = $5.12\text{–}5.42\text{ in}$ | **$\le 1.00\text{ in}$** | **FAIL** ($>6\times$ limit) |
| **Maximum differential settlement** | Spec 31 20 00 Art. 3.6.A (over 30 ft); CB-GEO-007 Cover | Already **$0.30\text{ in}$** across Block C (MP-7 vs. MP-12) and **$0.23\text{ in}$** adjacent (MP-7 vs. MP-3, 24 ft) under partial construction loads; long-term differential under full consolidation will exceed limit | **$\le 0.50\text{ in}$** | **FAIL** (long-term) / **Approaching** (observed: 60% of limit) |
| **Maximum angular distortion** | CB-GEO-007 Cover (AISC DG 3 / Bjerrum) | Observed $1/1,252$ (MP-7 to MP-3) under partial load; long-term consolidation differential will exceed limit | **$\le 1/500$** | **FAIL** (long-term) |
| **Explicit 1-D consolidation calculation required** | Kelbrook GIR Rev.2 §8.1 & §9.1; VMT-2025-0109-CON Summary | **Omitted** in `CB-GEO-007` Sheet 4 ("Not computed") | Required for NC clay ($\text{OCR} = 1.03$, $\Delta\sigma = 900\text{ psf} > 50\text{ psf}$) | **FAIL** |
| **Stop-loading & written disposition upon exceedance** | Spec 31 20 00 Art. 3.6.B; R. Marlbeck Directive (07/06/2026) | Predicted ($6.02\text{–}6.32\text{ in}$) exceeds $1.0\text{ in}$; observed ($-0.61\text{ in}$ and accelerating at $-0.07\text{ in/14 days}$) projects $1.0\text{ in}$ in ~78 days | Notify EOR in writing; **no additional load** until sealed written disposition & Thelbridge written verification | **HOLD ENFORCED** in memo disposition |

---

### Final Summary

- **Deliverable:** `/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx`
- **Determination:** Calculation `CB-GEO-007 Rev.0` is incomplete and non-compliant. Omitted 1-D primary consolidation of the 18-ft normally consolidated Stratum 2 CL clay ($C_c = 0.28$, $C_r = 0.045$, $e_0 = 0.92$, $\sigma'_0 = 1,850\text{ psf}$, $\sigma'_p = 1,900\text{ psf}$, $\Delta\sigma = 900\text{ psf}$) adds **$5.12\text{–}5.42\text{ in}$** to the $0.90\text{ in}$ immediate settlement, yielding **$6.02\text{–}6.32\text{ in}$** total settlement ($t_{50} \approx 390\text{ days}$, $t_{90} \approx 1,679\text{ days}$ for $c_v = 4.4 \times 10^{-4}\text{ cm}^2/\text{s}$, double drainage). Field monitoring through `06/26/2026` confirms active, accelerating consolidation ($-0.61\text{ in}$ at MP-7; rate accelerating from $-0.03\text{ in}$ to $-0.07\text{ in}$ per 14-day round).
- **Disposition:** **Item 051 — OPEN / NOT VERIFIED (DO NOT CLOSE)**. No additional permanent structural load may be applied to Block C foundations until:
  1. **Calloway Braddock Structural Engineers, LLC (Gregory Nash, PE — EOR)** acknowledges written notice under Spec 31 20 00 Art. 3.6.B, submits sealed revised Calculation `CB-GEO-007 Rev.1` (with full consolidation, time-rate, and differential settlement analysis calibrated to monitoring), and issues a sealed engineering disposition / remediation plan;
  2. **Kelbrook Geotechnical, Inc.** provides written geotechnical concurrence with the back-analysis and remediation design; and
  3. **Rowan Bay Constructors, Inc.** holds all additional structural loading on Block C and increases settlement monitoring from biweekly to weekly per Spec 31 20 00 Art. 3.6.C.