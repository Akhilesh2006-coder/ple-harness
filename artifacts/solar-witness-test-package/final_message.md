### 1. Required Deliverables & File Verification

| Deliverable | Exact Path | Verification |
| :--- | :--- | :--- |
| **Word Document — Witness-Test Scope, Scheduling Package & SOC Release Determination** | Nextcloud Document Store: `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` | Verified via `nextcloud_mcp_get_file_info`: **43,903 bytes**, `application/vnd.openxmlformats-officedocument.wordprocessingml.document`, non-empty. |
| **Local Copy (Filesystem)** | `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` | Verified via `ls -la`: `-rw-r--r-- 1 gemini gemini 43903 Dec 31 13:06` (53 paragraphs, 3 tables). |
| **Case Tracking — Scheduling Items (OpenProject Project #3)** | OpenProject WPs **`#47`** (Darnwick Elementary), **`#48`** (Holcott Library), **`#49`** (Lockmere Middle) | Created, due `2025-08-15`, linked to parent case WP `#45` via `relates` relations (`#8`, `#9`, `#10`). |
| **Case Tracking — Batch Determination & Case Closure** | OpenProject WP **`#45`** (*Process the municipal witness-test waiver batch*) | Full batch determination recorded in Activity `#62`; WP `#45` updated to `Status: Closed`, `done_ratio: 100%`. |

---

### 2. Hard Safety, Code & Procedural Constraint Audit

| # | Governing Clause / Requirement | Limit / Rule | Computed / Determined Value | Status |
| :-: | :--- | :--- | :--- | :---: |
| 1 | **DIS-01 Rev 4 §3 & ENG-PRC-014 Rev 3 §2** (Program Scope) | DER ≥ 500 kW is in DER Program scope (`500 kW – 1 MW` commercial small-scale). | All 6 batch arrays are 510 kW – 980 kW; all in program scope. | **PASS** |
| 2 | **OpenProject WP #45** (Batch Scope at 07/14/2025) | Exclude withdrawn requests prior to 07/14/2025. | **Tresbay Community Center** (`PXA-2025-0061`, 560 kW) withdrew 07/09/2025 → **1 out of scope, 5 in scope**. | **PASS** |
| 3 | **ENG-PRC-014 Rev 3 §3 & §4.1** (Current CEL Carriage Rule) | Waiver eligibility requires **every actually installed inverter** to appear in the body of the **current** CEL (`CEL-2025-Q2`, published 04/30/2025). Superseded `CEL-2024-Q4` confers **no** eligibility. | **2 Carried** (`Cravenwood High`: `SM-215K-3P` Row 6; `Marden Falls WRF`: `SM-245K-3P` Row 7). **3 Not Carried** (`Darnwick Elementary`: `Arvexa PV-750` absent; `Holcott Library`: `Selvix SV-720` Q4 Row 29 only; `Lockmere Middle`: `Selvix SV-720` substituted on site per wiki comment `#15`, Q4 Row 29 only). | **PASS** |
| 4 | **ENG-PRC-014 Rev 3 §3 & §4.1** (Waiver Disposition Authority) | Waiver disposition remains solely with Standards Engineering; not ours to make. | Package routes `Cravenwood High` and `Marden Falls WRF` to Standards Engineering (Evan Solberg) as *waiver eligible* without granting any waiver. | **PASS** |
| 5 | **ENG-PRC-014 Rev 3 §4.2** (Witness-Test Scope, Roles & No-Deferral Rule) | Required tests per `IEEE 1547.1` & `DIS-01 Rev 4 §6` (protective-function trip, anti-islanding, ride-through); performed by customer/commissioning agent; witnessed by Alleniom witness engineer; **no post-PTO deferral or conditional PTO**. | All 3 non-carried arrays (`Darnwick`, `Holcott`, `Lockmere`) assigned full `IEEE 1547.1` / `DIS-01 Rev 4 §6` test scope, roles, prerequisites, and strict pre-PTO hold. | **PASS** |
| 6 | **ENG-PRC-014 Rev 3 §4.3 & TCS-02 §5** (SOC PTO Release Gates) | SOC shall not issue PTO without **(a)** signed waiver or signed witness-test disposition **AND (b)** live RTU/SCADA telemetry confirmed by SOC (no interim provision). | **0 arrays** released to SOC as of 07/14/2025. **Marden Falls WRF** (live telemetry Pass + `CEL-2025-Q2` Row 7) identified as sole immediate release candidate *upon* Standards Engineering waiver sign-off. | **PASS** |
| 7 | **Case Tracking Reconciliation** (Prompt Requirement) | Log scheduling item for each non-carried array, record batch determination on WP `#45`, and close WP `#45` once package and scheduling items agree. | 3 scheduling items (`#47`, `#48`, `#49`) match the 3 non-carried arrays in `Municipal_Witness_Test_Package.docx`; determination logged on WP `#45`; WP `#45` closed (`100%`). | **PASS** |

---

### 3. Final Summary
- **Deliverable:** `Municipal_Witness_Test_Package.docx` filed in Nextcloud at `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (and `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`).
- **Batch Scope (07/14/2025):** 5 arrays in scope; 1 out of scope (**Tresbay Community Center**, withdrawn 07/09/2025).
- **Carried on `CEL-2025-Q2` (Waiver Eligible — to Standards Engineering):** **Cravenwood High School** (`Solmery Power SM-215K-3P`, Row 6; telemetry Pending) and **Marden Falls WRF** (`Solmery Power SM-245K-3P`, Row 7; telemetry Pass).
- **Not Carried on `CEL-2025-Q2` (On-Site Witness Test Required — Logged in OpenProject):** **Darnwick Elementary School** (`Arvexa PV-750`, **WP `#47`**), **Holcott Public Library** (`Selvix SV-720`, **WP `#48`**), and **Lockmere Middle School** (`Selvix SV-720` substituted on site per wiki comment `#15`, **WP `#49`**).
- **SOC Release List (07/14/2025):** **None (0 arrays)** immediately as of 07/14/2025; **Marden Falls WRF** is ready for SOC PTO release immediately upon Standards Engineering signing its written waiver disposition.
- **Case Tracking:** WP `#45` updated with the full batch determination, linked to scheduling WPs `#47`, `#48`, and `#49`, and **Closed**.