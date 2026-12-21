### Compliance Audit: Hard Safety, Code, and Dimensional Constraints

| Constraint / Requirement | Governing Standard / Clause | Limit / Mandated Value | Computed / Evaluated Value | Status |
|---|---|---|---|---|
| **Primary Validation Acceptance** | `CFDME-QA-VAL-002` §5 / ASME V&V 20 | $\|E\| \le 10\% \text{ of } D = 11.8\text{ min}$ | $\|E\| = 13\text{ min}$ ($+11.0\%$ of $D$) | **FAIL (Non-validating)** |
| **Validation Uncertainty Bound** | `CFDME-QA-VAL-002` §4 / ASME V&V 20 | $\|E\| \le u_{\text{val}} = \pm 9\text{ min}$ | $\|E\| = 13\text{ min} > 9\text{ min}$ | **FAIL (Model error resolved)** |
| **Single-Point Thermal Rise Limit** | ASTM E119 §8 / RBFMT-25-0918 §1 | $\Delta T \le 181.0\text{ }^\circ\text{C}$ ($T \le 202.0\text{ }^\circ\text{C}$ at $T_0 = 21.0\text{ }^\circ\text{C}$) | Reached at $130.94\text{ min} \rightarrow \mathbf{131\text{ min}}$ | **Governing Criterion (Run)** |
| **Average Thermal Rise Limit** | ASTM E119 §8 / RBFMT-25-0918 §1 | $\Delta T \le 139.0\text{ }^\circ\text{C}$ ($T \le 160.0\text{ }^\circ\text{C}$ at $T_0 = 21.0\text{ }^\circ\text{C}$) | Reached at $176.10\text{ min} \rightarrow \mathbf{176\text{ min}}$ | **Non-governing Criterion** |
| **Admissibility of Client Amendment** | `CFDME-QA-VAL-002` §6 | Reissued lab report + cal. cert. required | Client email only (no lab reissuance) | **FAIL (129 min Rejected; 118 min Adopted)** |
| **Wythe / Leaf Thickness** | IWFPE-CERT-25-0374 §1.2 | $50\text{ mm}$ printed concrete | $50\text{ mm}$ (`revC` model & drawing) | **PASS (Exact match)** |
| **Air Cavity Width** | IWFPE-CERT-25-0374 §1.2 | $205\text{ mm}$ open air (no fill) | $205\text{ mm}$ (`revC` model & drawing) | **PASS (Exact match)** |
| **Total Assembly Thickness** | IWFPE-CERT-25-0374 §1.2 | $305\text{ mm}$ ($50 / 205 / 50\text{ mm}$) | $305\text{ mm}$ (`revC` model & drawing) | **PASS (Exact match)** |
| **Steel Wall Ties & Gauge** | IWFPE-CERT-25-0374 §1.2 | 9-gauge ($3.8\text{ mm}$), continuous truss | 9-gauge ($3.8\text{ mm}$), continuous truss | **PASS (Exact match)** |
| **Tie Spacing & Embedment** | IWFPE-CERT-25-0374 §1.2 | $600\text{ mm}$ o.c. / $25\text{ mm}$ embedment | $600\text{ mm}$ o.c. / $25\text{ mm}$ embedment | **PASS (Exact match)** |
| **Parapet Geometry Conformance** | IWFPE-CERT-25-0374 §1.2 | No parapet (flat specimen) | Run is `revC` (flat, no parapet); `revD` rejected | **PASS (`revC` conforms)** |
| **Stamp Boundary Text** | `CFDME-QA-VAL-002` §9 | Explicit boundary text mandated | Mandated text applied verbatim | **PASS** |

*Note on Conservative Design Action:* Under engineering ethics and firm QA procedure `CFDME-QA-VAL-002` §5, because the model overpredicts physical fire endurance by $+13\text{ min}$ (predicting slower heat penetration than observed in physical testing), the model is non-conservative for fire-life safety. The validation claim has been rejected accordingly.

---

### Deliverable Files Confirmation

The required deliverable files have been written to `output/`. Their existence and non-empty status were confirmed via `ls -la output/`:

```
-rw-r--r-- 1 root root 50325 Dec 21 03:40 output/CFDME-2025-041_validation_memo.docx
-rw-r--r-- 1 root root 50325 Dec 21 03:40 output/CFDME-2025-041_validation_memo_20251010.docx
-rw-r--r-- 1 root root 50325 Dec 21 03:41 output/validation_memo.docx
-rw-r--r-- 1 root root 30925 Dec 21 03:40 output/CFDME-2025-041_validation_memo.txt
```

---

### Executive Technical Summary of Key Results

1. **Assembly Match and Certification Scope:**
   * The companion run assembly (`OAS-WUI-01_revC`) matches the assembly certified under Ironwood Certification Memorandum `IWFPE-CERT-25-0374` and Red Butte Test Report `RBFMT-25-0918`. All through-thickness parameters (two $50\text{ mm}$ printed siliceous concrete wythes, $205\text{ mm}$ open cavity, $305\text{ mm}$ total thickness, 9-gauge / $3.8\text{ mm}$ continuous galvanized steel truss ties at $600\text{ mm}$ vertical spacing, and $25\text{ mm}$ embedment) match the certified specimen.
   * Trevor Buckhalter's transmitted `revD` geometry (adding a $610\text{ mm}$ parapet, $50\text{ mm}$ coping cap, and $25\text{ mm}$ drip edge) represents an uncertified modification under Ironwood §1.2; however, the companion run was executed strictly on `revC`.

2. **Governing Criterion and Crossing Times:**
   * Under ASTM E119, the earlier thermal-transmission failure governs.
   * *Companion Run Single-Point Crossing Time:* Reaches the $181.0\text{ }^\circ\text{C}$ rise limit ($202.0\text{ }^\circ\text{C}$ at $T_0 = 21.0\text{ }^\circ\text{C}$) at crossing time $t = 130.94\text{ min} \rightarrow \mathbf{131\text{ min}}$ (nearest minute).
   * *Companion Run Average-Rise Crossing Time:* Reaches the $139.0\text{ }^\circ\text{C}$ rise limit ($160.0\text{ }^\circ\text{C}$) at crossing time $t = 176.10\text{ min} \rightarrow \mathbf{176\text{ min}}$ (nearest minute; tripping sample is $177\text{ min}$).
   * *Governing Criterion:* **Single-point unexposed-face temperature rise**, reached at **$131\text{ min}$**.
   * *Section 7 Stub Prediction:* **STANDS**. The $S = 131\text{ min}$ prediction in the draft report stands as the correct governing crossing time.

3. **Experimental Value Adopted and Disposition on Bianca's Figure:**
   * **Adopted Experimental Value:** **$D = 118\text{ min}$**, based on certified Red Butte Report `RBFMT-25-0918` §5.2 and Ironwood Memo `IWFPE-CERT-25-0374` §2 (governed by TC-6 over the steel tie).
   * **Disposition on Bianca's Figure ($129\text{ min}$):** **REJECTED**. Per `CFDME-QA-VAL-002` §6, client-amended numbers cannot be substituted without a reissued laboratory report from Red Butte (with traceable calibration certificates) and an amended certification from Ironwood.

4. **ASME V&V 20 Metrics, Acceptance Comparisons, and Upper Bound:**
   * **Simulation Prediction ($S$):** $131\text{ min}$
   * **Certified Test ($D$):** $118\text{ min}$
   * **Comparison Error ($E$):** $E = S - D = 131\text{ min} - 118\text{ min} = \mathbf{+13\text{ min}}$ (positive sign denotes simulation over-prediction).
   * **Acceptance Criterion:** $|E| \le 10\% \text{ of } D = \mathbf{11.8\text{ min}}$.
     * *Comparison:* $|E| = 13\text{ min} > 11.8\text{ min}$ $\rightarrow$ **FAILS** the primary acceptance criterion.
   * **Validation Uncertainty ($u_{\text{val}}$):**
     $$u_{\text{val}} = \sqrt{u_{\text{num}}^2 + u_{\text{inp}}^2 + u_{\text{exp}}^2} = \sqrt{4^2 + 6^2 + 5^2}\text{ min} = \sqrt{77}\text{ min} \approx \pm 8.77\text{ min} \rightarrow \mathbf{\pm 9\text{ min}}$$
   * *Comparison to Uncertainty:* $|E| = 13\text{ min} > 9\text{ min}$ ($u_{\text{val}}$) $\rightarrow$ Exceeds the noise floor, resolving as a statistically significant, actionable model error.
   * **Validation Verdict:** **DOES NOT VALIDATE**.
   * **Largest Prediction Clearing Criterion:** $S_{\max} = D + 0.10 \times D = 118\text{ min} + 11.8\text{ min} = \mathbf{129.8\text{ min}}$ (nearest whole minute: **$129\text{ min}$**).

5. **Diagnostic Comparisons:**
   * *Comparison 1 (Separation Between Criteria):*
     * Test: $163\text{ min} - 118\text{ min} = \mathbf{45\text{ min}}$.
     * Run: $176\text{ min} - 131\text{ min} = \mathbf{45\text{ min}}$ (crossing times: $176.10\text{ min} - 130.94\text{ min} = 45.16\text{ min} \approx 45\text{ min}$).
     * Both show an **identical $45\text{ min}$ separation** between local tie failure and average rise failure.
   * *Comparison 2 (Governing Point Elevation Above Nine-Point Mean at Governance):*
     * Test at $118\text{ min}$: TC-6 rise is $181.0\text{ }^\circ\text{C}$, 9-TC mean rise is $96.0\text{ }^\circ\text{C}$ $\rightarrow \Delta T = \mathbf{85.0\text{ }^\circ\text{C}}$ ($85.0\text{ K}$).
     * Run at $131\text{ min}$: $T_{\max} = 202.1\text{ }^\circ\text{C}$ (rise $181.1\text{ }^\circ\text{C}$), $T_{\text{avg}} = 110.9\text{ }^\circ\text{C}$ (rise $89.9\text{ }^\circ\text{C}$) $\rightarrow \Delta T = \mathbf{91.2\text{ }^\circ\text{C}}$ ($91.2\text{ K}$).
     * Agrees within **$6.2\text{ }^\circ\text{C}$**.

6. **Model Interpretation, Rework, and Phase 1 Impact:**
   * *Interpretation:* The model captures local differential thermal bridging of the galvanized ties with high accuracy. However, an assembly-wide through-thickness thermal lag retards both failure modes by $+13\text{ min}$.
   * *Location of Rework:* Rework belongs in bulk concrete thermophysical properties ($k(T)$, $\rho c_p(T)$, dehydration latent heat peak), cavity radiative/convective coupling, and furnace-side heat flux calibration—**not** in tie geometry or local tie meshing.
   * *Status of Rework:* **NONE HAS BEEN STARTED** as of 10/10/2025.
   * *Impact on Phase 1:* Section 7 must report the non-validating result ($E = +13\text{ min} > 11.8\text{ min}$). Conjugate through-wall heat transfer results under wildfire loading cannot be claimed as validated and are non-conservative. Reacting fluid LES runs can proceed once checklist items 2–4 close, but Ocotillo cannot make validation claims in its November launch.

7. **Wildfire Claim Limitations, Gap Closure, and Future Reporting Form:**
   * *Scope Limitations:* ASTM E119 is a smooth compartment-fire test. It does **not** validate Ocotillo's WUI wildfire performance claim over wood-frame construction. A 1-hour or 2-hour E119 rating cannot be algebraically converted to wildfire survival duration, and no wood-frame comparative test or run was performed.
   * *Closing the Gap:* Requires outdoor wildfire flame-front exposure testing (ASTM E2707, NFPA 285, California Ch. 7A), ember intrusion testing, and direct side-by-side comparative testing against wood-frame assemblies under identical buffelgrass wildfire heat flux ($10,040\text{ kW/m}$, Byram flame length $5.4\text{ m}$) and wind conditions.
   * *Future Reporting Form:* Must be reported as ASME V&V 20 model error $E = S - D \pm u_{\text{val}}$ with units, retained sign, $|E| \le 10\% \text{ of } D$, and secondary comparison to $u_{\text{val}}$.

8. **Impact of Bianca's Figure, Authority to Act, Stamp, and Checklist Disposition:**
   * *Impact if Substantiated:* $129\text{ min}$ exceeds the $120\text{ min}$ threshold, which would elevate the certified rating from **1-hour ($60\text{ min}$)** to **2-hour ($120\text{ min}$)**.
   * *Authority to Act:* Solely Red Butte (Glen Whitfield) can reissue the test report; solely Ironwood (Marla Kettering, PE) can certify or revise the rating. Neither Ocotillo nor The CFD ME has authority to alter a fire rating.
   * *Stamp Text:* `"CFD thermal analysis only. Fire-resistance rating certified separately by others."`
   * *Peer Review Checklist Disposition:*
     * **Item 6 is CLOSED** by this memorandum.
     * **Items 2, 3, 4, 5, 7, 9, and 10 STAY OPEN** pending technical case-setup documentation, resolution verification in report body, geometry hash cross-checks, wind pressure audits, and final reviewer sign-off.

---

### Transmittal Paragraph for Bianca Rennert

> *"Bianca: Under our firm QA and professional engineering standards (ASME V&V 20), we cannot authorize describing the E119 companion simulation as 'validated against the certified test' in your launch materials. Governed by the certified test of record (Red Butte Report RBFMT-25-0918, certified by Ironwood at 1 hour), the physical specimen reached its governing single-point endurance limit at 118 min, whereas our companion simulation predicts 131 min. This produces a model comparison error of +13 min (+11.0%), which exceeds our mandatory 10% acceptance limit (11.8 min) as well as our combined validation uncertainty (±9 min). Per our QA procedure, we cannot adopt your proposed 129 min post-test calibration adjustment absent a formal reissued test report from Red Butte and a revised certification from Ironwood, who are the sole authorities entitled to modify the certified fire-resistance rating. Furthermore, because ASTM E119 is a standardized compartment-fire exposure rather than a wildland-urban-interface exposure, an E119 rating cannot technically or legally validate your marketing claim of superior WUI wildfire survival over wood-frame construction. We are documenting the +13 min E119 model error in Section 7 of the Phase 1 report, which will allow our engineering review to advance, but the model cannot be represented as validated in public launch collateral."*