### Required Deliverables & Verification

- **Deliverable**: `/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx`
  - **File check (`ls -la`)**: Exists, non-empty (`14,504 bytes`), built directly from `/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx` using `python-docx`.

---

### Hard Safety, Code, and Specification Constraint Audit (Spec Section 31 20 00, Rev. 3)

| Constraint / Clause | Governing Limit / Requirement | Computed / Observed Value | Status |
|---|---|---|---|
| **Laboratory Reference Standard** (Art. 1.2.A.1–2, 2.1.A, 2.1.D, 3.4.B) | ASTM D1557 Method C (Modified Proctor); ASTM D698 expressly prohibited for acceptance | SF-26-0708 used ASTM D698 Method A (`VMT-2024-0403-P1B`, $\gamma_{d,\max}=118.6\text{ pcf}$, $w_{\text{opt}}=12.1\%$) | **FAIL** |
| **Placed-Material Correspondence** (Art. 1.3.E, 1.4.C, 2.1.D, 3.7.A.2, 3.7.C) | ASTM D1557 Method C Proctor & gradation on the **material actually placed** | Placed fill = **stockpile north of Block C** (RFI 079, subject to gradation retest); Proctor on file (`VMT-25-0918-P04`) is for **Larchwood Pit**; no Block C stockpile Proctor or gradation retest on file | **FAIL** |
| **Dry Density Criterion** (Art. 3.4.B, vs. `VMT-25-0918-P04` $\gamma_{d,\max}=128.4\text{ pcf}$) | $\ge 95.0\%$ ($\ge 121.98\text{ pcf}$ / $122.0\text{ pcf}$ ref.) at each test location | FD-14: $124.8\text{ pcf}$ ($97.2\%$)<br>FD-15: $123.5\text{ pcf}$ ($96.2\%$)<br>FD-16: $122.9\text{ pcf}$ ($95.7\%$)<br>FD-17: $126.1\text{ pcf}$ ($98.2\%$) | **PASS** (provisional pending stockpile Proctor) |
| **Moisture Content Criterion** (Art. 3.4.B, vs. `VMT-25-0918-P04` $w_{\text{opt}}=9.2\%$) | $-1\%$ to $+2\%$ of $w_{\text{opt}}$ ($8.2\%$ to $11.2\%$) at each test location independently | FD-14: $6.1\%$ ($\Delta w=-3.1\%$, **FAIL**)<br>FD-15: $9.8\%$ ($\Delta w=+0.6\%$, PASS)<br>FD-16: $10.4\%$ ($\Delta w=+1.2\%$, PASS)<br>FD-17: $5.8\%$ ($\Delta w=-3.4\%$, **FAIL**) | **FAIL** (2 of 4 tests fail) |
| **Dual-Criterion Evaluation & Reporting** (Art. 1.5.B.1, 3.4.D, 3.7.B) | Report D1557 denominators, $\Delta w$, and dual-criterion disposition; no density-only acceptance | SF-26-0708 omitted moisture criterion, omitted $\Delta w$, and issued "accepted for density" | **FAIL** |
| **Loose Lift Thickness** (Art. 3.3.A) | $\le 12\text{ in}$ loose thickness | $8\text{ in}$ loose ($\sim 7.2\text{ in}$ compacted) per `RB-FPR-BA-2026` | **PASS** |
| **Field Test Method & Equipment** (Art. 1.2.A.3, 1.4.B, 3.4.B) | ASTM D6938 direct transmission; calibrated gauge & daily standard counts; operator competency documented | Troxler 3440 S/N 34-047162, 6-in direct transmission, calibrated 02/06/2026, daily counts verified 07/08/2026; operator qualification records not attached | **PARTIAL** (missing operator docs) |
| **Testing Frequency** (Art. 3.4.B, 3.7.A.1) | 1 test per $5,000\text{ sf}$ per lift, min. 3 tests/lift ($\lceil 11,400/5,000\rceil = 3$) | 4 tests in Lift 6 (and 3 tests/lift in Lifts 1–5) | **PASS** (Spec Rev. 3 governs over earlier RFI 065) |
| **24-Hour Reporting Turnaround** (Art. 3.7.B) | Issued within 24 hours of testing | Tested 07/08/2026, issued 07/09/2026 | **PASS** |
| **Prior Lift Verification** (Art. 1.6.B, 3.7.C) | Each lift tested and accepted per Art. 3.4.B before next lift placed | `FDR-BA-01` through `FDR-BA-05` referenced in `RB-FPR-BA-2026` but not in Package A materials file for audit | **INCOMPLETE** |
| **Pre-Placement Prerequisites** (Art. 1.6.A, 3.2.B, 3.4.A) | Witnessed proof-roll with written acceptance; witnessed production test strip | Proof-roll 06/18/2026 (`TPM-26-063`); test strip 06/19/2026 documented in `RB-FPR-BA-2026` | **PASS** |

---

### Final Summary

- **Deliverable Path**: `/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx` (confirmed present and non-empty).
- **Determination**: **REJECTED** (Verification Register Item 054; hold-point for permanent construction on Block A slab-on-grade fill is **not released**).
- **Key Findings**:
  1. Vantree's Report `SF-26-0708` evaluated Tests FD-14 through FD-17 against the wrong Proctor standard (ASTM D698 Method A, `VMT-2024-0403-P1B`, $118.6\text{ pcf}$ / $12.1\%$) instead of ASTM D1557 Method C (`VMT-25-0918-P04`, $128.4\text{ pcf}$ / $9.2\%$) and improperly issued a density-only acceptance.
  2. Re-evaluated against `VMT-25-0918-P04` ($\ge 121.98\text{ pcf}$ dry density; $8.2\%$–$11.2\%$ moisture), all four tests pass density ($95.7\%$–$98.2\%$), but **FD-14 ($6.1\%$, $-3.1\%$)** and **FD-17 ($5.8\%$, $-3.4\%$)** fail moisture.
  3. Rowan Bay's placement log (`RB-FPR-BA-2026`) shows the placed material came from the **on-site stockpile north of Block C** (RFI 079), not Larchwood Pit, with no ASTM D1557 Method C Proctor or RFI 079 gradation retest on file for that stockpile, and Lifts 1–5 reports (`FDR-BA-01` through `FDR-BA-05`) are missing from the materials file.
- **Required Before Permanent Work Proceeds**: (1) Block C stockpile gradation/Atterberg/USCS and ASTM D1557 Method C Proctor verification; (2) rework and ASTM D6938 retest of failing Lift 6 areas (FD-14, FD-17, and any others failing against the verified stockpile Proctor); (3) reissued `SF-26-0708` and retest report with full Art. 3.7.B dual-criterion reporting and Art. 1.4.B operator qualifications; (4) audit of `FDR-BA-01` through `FDR-BA-05`; and (5) fill protection per Art. 3.8 until Thelbridge issues a subsequent signed **ACCEPTED** Materials Acceptance Record.