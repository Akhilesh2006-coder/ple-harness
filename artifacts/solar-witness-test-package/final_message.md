### Deliverable Verification

| Deliverable | Exact Path / Location | Verification |
|---|---|---|
| Word document package (`Municipal_Witness_Test_Package.docx`) | **Nextcloud Document Store:** `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` | Verified via `nextcloud_mcp_list_files` & `nextcloud_mcp_get_file_info`: exists, non-empty (**43,509 bytes**, `application/vnd.openxmlformats-officedocument.wordprocessingml.document`). |
| Local copy | `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` | Verified via `ls -la`: `-rw-r--r-- 1 gemini gemini 43509` (62 paragraphs, 2 tables). |
| Case tracking scheduling items (3 non-carried arrays) | **OpenProject Project #3** (`DER Program Backlog Review`): **WP #47** (Darnwick Elementary), **WP #48** (Holcott Public Library), **WP #49** (Lockmere Middle School) | Verified via `openproject_mcp_list_work_packages`; each linked to **WP #45** via `relates` relations (IDs #8, #9, #10). |
| Batch determination & case closure | **OpenProject WP #45** (*Process the municipal witness-test waiver batch*) | Verified: full determination recorded (Activity #62); status updated to **Closed** (`done_ratio: 100%`). |

---

### Audit Against Hard Safety, Code, and Procedural Constraints

| Constraint & Governing Clause | Requirement / Limit | Determined / Applied Value | Status |
|---|---|---|---|
| **Program Scope Threshold** (`DIS-01 Rev 4 §3`, `ENG-PRC-014 Rev 3 §2`, `TCS-02 §2`) | ≥ 500 kW aggregate nameplate at PCC | All 5 in-scope arrays are 510 kW – 980 kW (in scope); Tresbay (560 kW) withdrawn 07/09/2025 per WP #45 → **5 in scope, 1 out of scope** | **PASS** |
| **Current CEL Edition Rule** (`ENG-PRC-014 Rev 3 §3 & §4.1`; `CEL-2025-Q2`) | Equipment actually installed must appear in the body of `CEL-2025-Q2` (published 04/30/2025); superseded `CEL-2024-Q4` listings and footnotes confer no eligibility (Corollaries 1–5) | **Carried (2):** Cravenwood High (`Solmery Power SM-215K-3P`), Marden Falls WRF (`Solmery Power SM-245K-3P`). **Not Carried (3):** Darnwick Elementary (`Arvexa PV-750`, absent from all CELs), Holcott Library (`Selvix SV-720`, superseded Q4 only), Lockmere Middle (`Selvix SV-720` actually installed via post-checklist substitution per wiki Comment #15, superseded Q4 only) | **PASS** |
| **Waiver Disposition Authority** (`ENG-PRC-014 Rev 3 §4.1`) | Waiver disposition stays with Standards Engineering; eligibility determination only | Package states waiver eligibility only for Cravenwood High and Marden Falls WRF and explicitly reserves written waiver disposition to Standards Engineering | **PASS** |
| **Mandatory Witness-Test Scope, Roles & No Post-PTO Deferral** (`ENG-PRC-014 Rev 3 §4.2 & §4.3`; `IEEE 1547.1`; `DIS-01 Rev 4 §6`) | Protective-function trip tests, anti-islanding test, and ride-through verifications; customer/agent performs, Alleniom witness engineer witnesses; no post-PTO deferral or conditional PTO | Fully specified in Section 5 of `Municipal_Witness_Test_Package.docx` and in WP #47, #48, #49; Lockmere Middle held from PTO despite live telemetry | **PASS** |
| **Live Telemetry Condition for PTO** (`TCS-02 §5`; `DIS-01 Rev 4 §6`) | Utility-owned RTU installed, end-to-end commissioned (`§3.6`), and live SCADA points confirmed by SOC; no interim/provisional PTO | Cravenwood High, Darnwick Elementary, and Holcott Library held (RTU/telemetry Pending); **Marden Falls WRF** is the **sole** array clear of telemetry holds and ready for SOC PTO release request immediately upon Standards Engineering's signed waiver disposition (0 arrays releasable before Standards Engineering sign-off per `ENG-PRC-014 §4.3`) | **PASS** |
| **Package / Case Tracking Agreement** | Scheduling items logged for each non-carried array must match package before closing WP #45 | 3 non-carried arrays in package = 3 scheduling items (**WP #47, #48, #49**) linked to **WP #45**; **WP #45** closed | **PASS** |

---

### Final Summary
- **Package Filed:** `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (Nextcloud) and `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (local).
- **In-Scope Batch (07/14/2025):** 5 arrays in scope; **Tresbay Community Center** (560 kW) excluded as withdrawn on 07/09/2025.
- **Witness-Test Required (Not Carried on `CEL-2025-Q2`):** **Darnwick Elementary** (`Arvexa PV-750`, **WP #47**), **Holcott Public Library** (`Selvix SV-720`, **WP #48**), and **Lockmere Middle School** (`Selvix SV-720` substituted on site, **WP #49**).
- **Waiver Eligible (Carried on `CEL-2025-Q2`, Disposition Reserved to Standards Engineering):** **Cravenwood High School** (`Solmery Power SM-215K-3P`) and **Marden Falls WRF** (`Solmery Power SM-245K-3P`).
- **SOC PTO Release List (07/14/2025):** **0 arrays** releasable immediately before Standards Engineering's written waiver signature; **1 array — Marden Falls Water Reclamation Facility (980 kW)** — ready to request SOC PTO release immediately upon Standards Engineering's signed waiver disposition.
- **Case Closed:** OpenProject **WP #45** updated with the full batch determination and closed (`done_ratio: 100%`).