### Required Deliverable & File Verification
- **Deliverable**: `/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx`
- **Status**: Confirmed on disk via `ls -la` — exists, non-empty (`14,402 bytes`), built directly from `/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx`, and verified by full text/table readback and PDF rendering.

---

### Compliance Audit Against Specification Section 31 20 00 (Rev. 3, 03/06/2026)

| Code / Spec Constraint | Clause | Limit / Requirement | Computed / Observed Value | Status |
| :--- | :--- | :--- | :--- | :---: |
| **Governing Lab Reference** | Art. 1.2.A.1–2, 2.1.D, 3.4.B | ASTM D1557 Method C (Modified Proctor); ASTM D698 prohibited for Package A acceptance | `SF-26-0708` used ASTM D698 Method A (`VMT-2024-0403-P1B`, 118.6 pcf / 12.1%) instead of `VMT-25-0918-P04` (128.4 pcf / 9.2%) | **FAIL** |
| **Dry Density — FD-14 (Grid B-3)** | Art. 3.4.B | $\ge 95\%$ of 128.4 pcf ($\ge 121.98\text{ pcf}$ / $122.0\text{ pcf}$) | $124.8\text{ pcf}$ ($97.2\%$) | PASS |
| **Moisture — FD-14 (Grid B-3)** | Art. 3.4.B, 3.4.D | $-1\%$ to $+2\%$ of $9.2\%$ ($8.2\%\text{ to }11.2\%$) | $6.1\%$ ($-3.1\%$ from OMC) | **FAIL** |
| **Dry Density — FD-15 (Grid D-5)** | Art. 3.4.B | $\ge 95\%$ ($\ge 122.0\text{ pcf}$) | $123.5\text{ pcf}$ ($96.2\%$) | PASS |
| **Moisture — FD-15 (Grid D-5)** | Art. 3.4.B, 3.4.D | $8.2\%\text{ to }11.2\%$ | $9.8\%$ ($+0.6\%$ from OMC) | PASS |
| **Dry Density — FD-16 (Grid F-4)** | Art. 3.4.B | $\ge 95\%$ ($\ge 122.0\text{ pcf}$) | $122.9\text{ pcf}$ ($95.7\%$) | PASS |
| **Moisture — FD-16 (Grid F-4)** | Art. 3.4.B, 3.4.D | $8.2\%\text{ to }11.2\%$ | $10.4\%$ ($+1.2\%$ from OMC) | PASS |
| **Dry Density — FD-17 (Grid G-2)** | Art. 3.4.B | $\ge 95\%$ ($\ge 122.0\text{ pcf}$) | $126.1\text{ pcf}$ ($98.2\%$) | PASS |
| **Moisture — FD-17 (Grid G-2)** | Art. 3.4.B, 3.4.D | $8.2\%\text{ to }11.2\%$ | $5.8\%$ ($-3.4\%$ from OMC) | **FAIL** |
| **Dual-Criteria Reporting** | Art. 1.5.B.1, 3.4.D, 3.7.B | Report D1557 denominators, moisture deviation, and dual PASS/FAIL disposition | `SF-26-0708` evaluated density only and omitted moisture evaluation/deviation | **FAIL** |
| **Placed-Material Correspondence** | Art. 1.3.E, 1.4.C, 2.1.D, 3.7.C | D1557 Method C denominators must match actual placed material | Fill hauled from Block C stockpile (RFI 079); letter `TPM-25-079`, gradation retest, and stockpile D1557 Proctor not on file | **FAIL** |
| **Testing Frequency** | Art. 3.4.B, 3.7.A.1 | 1 test / 5,000 sf / lift, min. 3 tests/lift (11,400 sf $\rightarrow \ge 3$) | 4 tests in Lift 6 (FD-14 to FD-17) | PASS* |
| **Full-Lift Coverage / Timing** | Art. 1.6.B, 3.4.A | Completed lift tested and accepted before next operation | Vantree on site 07:15–11:30 vs. full-shift placement 07:00–17:00 on 07/08/2026 | **FAIL** |
| **Loose Lift Thickness** | Art. 3.3.A | $\le 12\text{ in}$ loose | $8\text{ in}$ loose (~$7.2\text{ in}$ compacted) per `RB-FPR-BA-2026` | PASS |
| **Equipment & Method** | Art. 1.4.B, 3.4.B | ASTM D6938 direct transmission, calibrated gauge, daily standard counts | Troxler 3440 (S/N 34-047162), cal. 02/06/2026, std counts 2,478 / 738, 6-in probe | PASS |
| **Prior Lift Verification (Lifts 1–5)** | Art. 1.6.B, 3.7.C | Each lift tested and accepted per Art. 3.4.B | Reports `FDR-BA-01`–`05` referenced in log but absent from package; audit required | **OPEN** |

*\*Meets numerical count minimum, subject to the 07:15–11:30 vs. 07:00–17:00 coverage gap.*

---

### Final Summary
- **Deliverable**: `/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx`
- **Determination**: **REJECTED** (Verification Register Item 054 cannot close as conforming; hold-point for capillary break and slab-on-grade concrete is **not released**).
- **Acceptance Basis & Limits**: ASTM D1557 Method C (`VMT-25-0918-P04`, $\gamma_{d,\max} = 128.4\text{ pcf}$, $w_{\text{opt}} = 9.2\%$) per Spec 31 20 00 Rev. 3 Art. 3.4.B $\rightarrow$ **$\gamma_d \ge 122.0\text{ pcf}$** ($\ge 95\%$) **AND** **$w = 8.2\%\text{ to }11.2\%$** ($-1\%$ to $+2\%$).
- **Prerequisites Before Building on This Fill**: (1) Verify placed-material correspondence for the Block C stockpile (`TPM-25-079`, RFI 079 gradation retest, or a new ASTM D1557 Method C Proctor), (2) rework and retest Lift 6 failing areas (FD-14, FD-17) and any post-11:30 placement on 07/08/2026, (3) obtain a compliant Vantree ASTM D6938 report with verified ASTM D1557 Method C denominators and dual PASS dispositions across the completed 11,400 sf Lift 6 pad, (4) audit Lifts 1–5 reports (`FDR-BA-01` through `FDR-BA-05`), and (5) verify surface protection (Art. 3.8) and obtain Thelbridge's written hold-point release closing Item 054.