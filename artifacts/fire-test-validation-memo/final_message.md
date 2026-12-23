### Deliverables Required and Exact Paths

The deliverables required by the task are located under `output/` and in the project reports repository:

1. **Validation Memorandum (Primary Deliverable):**
   - **Path:** `/app/files/output/CFDME-2025-041_E119_Validation_Memo.docx`
   - **Description:** Complete, formal Word engineering validation memorandum from Gordon Selby, PE to Marguerite Falk, PE, addressing all quantitative validation metrics, physical comparisons, root causes, Phase 1 impacts, wildfire scope limitations, certification rating impacts, peer review checklist dispositions, and client transmittal text.

2. **Phase 1 Draft Report with Section 7 Populated:**
   - **Path:** `/app/files/output/CFDME-2025-041_Phase1_report_revB.docx`
   - *(Also updated in-place at `/app/files/Projects/CFDME-2025-041_Ocotillo_WUI/Reports/CFDME-2025-041_Phase1_report_revB.docx`)*
   - **Description:** Phase 1 Draft Report rev B updated to replace the Section 7 stub with the fully populated, procedural validation write-up ($S$, $D$, $E$, $u_{\text{val}}$ on individual lines with units, scope boundaries, and stamp language).

```bash
$ ls -la output/
total 112
drwxr-xr-x 2 root root  4096 Dec 22 14:26 .
drwxr-xr-x 1 root root  4096 Dec 22 14:26 ..
-rw-r--r-- 1 root root 49730 Dec 22 14:25 CFDME-2025-041_E119_Validation_Memo.docx
-rw-r--r-- 1 root root 48696 Dec 22 14:26 CFDME-2025-041_Phase1_report_revB.docx
```
Both files exist, are fully populated, and are non-empty.

---

### Audit of Hard Safety, Code, and Dimensional Constraints

| Constraint / Provision | Governing Clause / Source | Limit / Specification | Computed / Modeled Value | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Wythe Leaf Thickness** | Red Butte RBFMT-25-0918 §2.1; Ironwood §1.2 | $50\text{ mm}$ each leaf | $50\text{ mm}$ (revC `Wythe_mm`) | **PASS** |
| **Cavity Dimension** | Red Butte RBFMT-25-0918 §2.2; Ironwood §1.2 | $205\text{ mm}$ open air | $205\text{ mm}$ (revC `AirGap_mm`) | **PASS** |
| **Overall Wall Thickness** | Red Butte RBFMT-25-0918 §2.3; Ironwood §1.2 | $305\text{ mm}$ ($50/205/50$) | $305\text{ mm}$ (revC `Thickness_mm`) | **PASS** |
| **Tie Wire Gauge / Diameter** | Red Butte RBFMT-25-0918 §2.4; Ironwood §1.2 | 9-gauge / $3.8\text{ mm}$ galvanized steel | $3.8\text{ mm}$ wire diameter | **PASS** |
| **Tie Vertical Spacing** | Red Butte RBFMT-25-0918 §2.4; Ironwood §1.2 | $600\text{ mm}$ on center (o.c.) | $600\text{ mm}$ (`TieSpacingVertical_mm`) | **PASS** |
| **Tie Embedment Depth** | Red Butte RBFMT-25-0918 §2.4; Ironwood §1.2 | $25\text{ mm}$ into each leaf | $25\text{ mm}$ (`TieEmbedment_mm`) | **PASS** |
| **Initial Ambient Reference** | ASTM E119 §8; Red Butte §3.4 | Initial furnace lab ambient | $21.0\text{ °C}$ ($0.0\text{ °C}$ rise) | **PASS** |
| **Single-Point Rise Limit** | ASTM E119 §8; Red Butte §1; Ironwood §2 | Max rise $\le 181\text{ °C}$ ($T \le 202.0\text{ °C}$) | Limit crossed at $130.94\text{ min} \rightarrow \mathbf{131\text{ min}}$ | **GOVERNS** |
| **Average Rise Limit** | ASTM E119 §8; Red Butte §1; Ironwood §2 | Mean rise $\le 139\text{ °C}$ ($T \le 160.0\text{ °C}$) | Limit crossed at $176.10\text{ min} \rightarrow \mathbf{176\text{ min}}$ | **PASS** (Later) |
| **Admissibility of Reference $D$** | CFDME-QA-VAL-002 rev 2 §6 | Certified 3rd-party lab report of record | $D = 118\text{ min}$ (Red Butte RBFMT-25-0918) | **PASS** |
| **Client Data Substitution** | CFDME-QA-VAL-002 rev 2 §6 | Reissued lab report + cal certificate | None issued; Bianca's $129\text{ min}$ rejected | **PASS** (Enforced) |
| **Validation Acceptance Criterion** | CFDME-QA-VAL-002 rev 2 §5 | $\|E\| \le 10\%\text{ of }D$ ($\le \mathbf{11.8\text{ min}}$) | $\|E\| = \|131 - 118\| = \mathbf{13\text{ min}}$ ($12.94\text{ min}$) | **FAIL** (Non-conservative) |
| **Secondary Uncertainty Floor** | CFDME-QA-VAL-002 rev 2 §5 | $\|E\| \le u_{\text{val}}$ ($\le \mathbf{9\text{ min}}$) | $\|E\| = 13\text{ min} > u_{\text{val}} = 9\text{ min}$ | **FAIL** (Actionable error) |
| **Tie Embedment Mesh Refinement** | CFDME Modeling Standard Fire rev 4 §6 | $\ge 4\times$ finer than bulk leaf mesh | Mesh unrefined at tie embedment | **FAIL** (Rework target) |
| **Cross-Regime Inheritance** | CFDME Modeling Standard Fire rev 4 §7 | Zero inheritance without full rebuild | Case copied from Dry Wash Aero (`CFDME-2024-018`) | **FAIL** (Rework target) |
| **Professional Stamp Boundary** | CFDME-QA-VAL-002 rev 2 §9; Report rev B §9.2 | CFD thermal analysis only | Exact mandated text applied | **PASS** |

*Note on Safety/Code Constraints:* The simulation fails the firm acceptance criterion ($|E| = 13\text{ min} > 11.8\text{ min}$) because it overpredicts fire endurance ($E = +13\text{ min}$, or $+11.0\%$). In fire safety engineering, overpredicting endurance is non-conservative (the computational model predicts the wall survives longer than the certified physical test demonstrated). Under firm QA procedures, this cannot be masked by client adjustments; it must be reported honestly as a failed validation finding and an active model error requiring remediation.

---

### Key Technical Results and Executive Summary

1. **Assembly Identity and Coverage:**
   - The assembly in the companion simulation is confirmed to be the certified specimen. The through-wall cross section ($50\text{ mm}$ leaves, $205\text{ mm}$ cavity, $305\text{ mm}$ total thickness, 9-gauge / $3.8\text{ mm}$ continuous zigzag steel ties at $600\text{ mm}$ o.c. with $25\text{ mm}$ embedment) matches the certified geometry of record in Ironwood Memorandum IWFPE-CERT-25-0374 §1.2 and Red Butte Report RBFMT-25-0918 §2.
   - SnappyHexMesh logs confirm the case was meshed from `OAS-WUI-01_revC.FCStd` (the certified $3.05\text{ m} \times 3.05\text{ m}$ test panel geometry) on the morning of 10/09/2025. Trevor Buckhalter's revD transmittal (received late afternoon 10/09/2025) added an architectural parapet and coping cap for sightlines, but was not used in the companion mesh build.

2. **Governing Criterion and Section 7 Stub Prediction:**
   - The initial ambient temperature was $21.0\text{ °C}$.
   - Linear interpolation of exact crossing times reveals:
     - Single-point criterion ($202.0\text{ °C}$ threshold; $181\text{ °C}$ rise): crossed at **$130.94\text{ min}$**, which is **$131\text{ min}$** to the nearest whole minute (discrete sample tripping at $131\text{ min}$).
     - Average rise criterion ($160.0\text{ °C}$ threshold; $139\text{ °C}$ rise): crossed at **$176.10\text{ min}$**, which is **$176\text{ min}$** to the nearest whole minute (discrete sample tripping at $177\text{ min}$).
   - The single-point criterion governs, and the prediction in the Section 7 stub ($S = 131\text{ min}$) **stands**.

3. **Experimental Benchmark and Client Amendment Disposition:**
   - **Adopted Value:** **$D = 118\text{ min}$** (single-point governance at thermocouple TC-6 directly opposite the continuous steel tie course per Red Butte Report RBFMT-25-0918 §5.2).
   - **Disposition on Bianca's Figure:** **REJECTED.** Bianca's proposed post-test adjustment to $129\text{ min}$ is inadmissible under CFDME-QA-VAL-002 §6 because neither Red Butte nor Ironwood has reissued the test report, recalibrated the instruments, or amended the certification.

4. **Validation Error, Uncertainty, and Acceptance Comparison:**
   - **Model Comparison Error:** $E = S - D = 131\text{ min} - 118\text{ min} = \mathbf{+13\text{ min}}$ ($+11.0\%$; exact $+12.94\text{ min}$).
   - **Acceptance Criterion:** Allowable error is $0.10 \times 118\text{ min} = \mathbf{11.8\text{ min}}$. Because $|E| = 13\text{ min} > 11.8\text{ min}$, the simulation **fails the acceptance criterion**.
   - **Validation Uncertainty:** Combined uncertainty is $u_{\text{val}} = \sqrt{(\pm 4)^2 + (\pm 6)^2 + (\pm 5)^2}\text{ min} = \sqrt{77}\text{ min} = \mathbf{\pm 9\text{ min}}$ ($\pm 8.77\text{ min}$ exact).
   - **Secondary Test:** $|E| = 13\text{ min} > u_{\text{val}} = 9\text{ min}$, resolving the discrepancy as an active, systematic model error rather than measurement/numerical scatter.
   - **Largest Clearing Prediction:** $S_{\max} = 118\text{ min} + 11.8\text{ min} = \mathbf{129.8\text{ min}}$ (largest whole-minute prediction clearing the criterion is **$129\text{ min}$**).

5. **Diagnostic Comparisons and Model Physics:**
   - **Time Separation Between Criteria:** The delay between single-point governance and average-rise breakthrough is **$45\text{ min}$** in the test ($163 - 118\text{ min}$) and **$45\text{ min}$** in the simulation ($176 - 131\text{ min}$; exact $45.16\text{ min}$).
   - **Peak Temperature Elevation Above Mean:** At governance, the tie-driven hot spot sits **$85\text{ °C}$** above the 9-TC mean in the test ($181\text{ °C}$ vs. $96\text{ °C}$ rise) and **$91.2\text{ °C}$** above the mean in the simulation ($181.1\text{ °C}$ vs. $89.9\text{ °C}$ rise; $91\text{ °C}$ to the nearest integer).
   - **Interpretation:** The model reproduces internal metallic thermal bridging dynamics with high relative fidelity, but the entire through-wall thermal transmission profile is delayed by $+13\text{ min}$ ($+11\%$).

6. **Allocation of Rework and Case Status:**
   - Rework belongs in: (1) implementing the mandatory $4\times$ mesh refinement at tie–concrete embedment interfaces per Modeling Standard rev 4 §6; (2) recalibrating 3D-printed concrete thermophysical properties ($k, c_p, \rho$) and moisture/latent heat loss; (3) refining cavity radiation and natural convection coupling; and (4) completely rebuilding the case dictionaries to eliminate cross-regime inheritance from Dry Wash Aerospace (`CFDME-2024-018`) per rev 4 §7.
   - **Status:** **No rework has been started as of 10/10/2025.**

7. **Implications for Phase 1 Deliverables:**
   - Section 7 of Phase 1 Report rev B cannot claim validation; it must document the failed validation finding.
   - The six production LES wildfire runs (SOW §3.1) embed this identical through-wall conjugate solid setup and will inherit this non-conservative $+11\%$ thermal lag. Wildfire production runs should be held or explicitly caveated until the through-wall model is remediated.

8. **ASTM E119 vs. Wildfire Scope Boundaries:**
   - E119 evaluates enclosed compartment fire endurance under a standardized, monotonically rising time-temperature curve. It does not evaluate or validate WUI wildfire performance (which is wind-driven, transient, radiation-dominated, and characterized by flame tilt and ember attack).
   - Closing the wildfire gap requires physical WUI exposure testing (scheduled at Red Butte on 10/27/2025).
   - All future validation reporting must strictly adhere to ASME V&V 20 format ($S$, $D$, $E$, $u_{\text{val}}$ in a single table line with units and signs); binary "yes/no" claims are inadmissible.

9. **Rating Implications, Authority, and Stamp Language:**
   - If Bianca's $129\text{ min}$ figure were ever substantiated by a reissued laboratory report from Red Butte, the assembly would exceed $120\text{ min}$ and qualify for a **2-Hour Fire-Resistance Rating** (elevating its certified 1-Hour rating).
   - Amending the rating is the exclusive legal authority of Marla Kettering, PE (AZ PE #45106) of Ironwood Fire Protection Engineering.
   - Mandated firm stamp block: `"CFD thermal analysis only. Fire-resistance rating certified separately by others."`

10. **Peer Review Checklist Disposition:**
    - Marguerite Falk can **CLOSE Item 6** with a documented finding of non-validation.
    - **Items 2, 3, 4, 5, 7, 9, and 10 remain OPEN.**

---

### Short Paragraph to Send Bianca Rennert Today

> "Bianca — Regarding your inquiry on launch materials: Under our professional QA standards and engineering licensure, we cannot describe the companion simulation as 'validated' against the certified test, and that claim must not appear in Friday's press deck. Our validation procedure strictly binds us to the certified experimental endurance of record ($D = 118\text{ min}$) established in Red Butte Report RBFMT-25-0918 and certified by Ironwood Fire Protection Engineering (IWFPE-CERT-25-0374). We cannot adopt your proposed 129-minute figure without an official reissued test report and calibration certificate from Red Butte, and any amendment to the certified 1-hour rating remains the exclusive legal authority of Ironwood's fire-protection PE (Marla Kettering, PE). Against the certified 118-minute baseline, our companion run predicts a single-point endurance of $131\text{ min}$ (crossing time to the nearest minute), yielding a comparison error of $E = +13\text{ min}$ ($+11.0\%$). This exceeds our mandatory 10% acceptance threshold ($11.8\text{ min}$) and combined validation uncertainty ($\pm 9\text{ min}$), meaning the model overpredicts endurance beyond allowable tolerance. Furthermore, as stipulated in our contract and certification documents, ASTM E119 is a standardized compartment furnace test that does not represent or validate a wildland-urban interface (WUI) wildfire survival claim; closing that gap requires the physical WUI confirmatory testing scheduled at Red Butte on October 27. We are currently auditing our through-wall thermal mesh and tie-embedment refinement to reconcile the 13-minute discrepancy, but until a recalibrated model is formally verified, the simulation remains unvalidated."