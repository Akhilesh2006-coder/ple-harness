### 1. Deliverables Required and Confirmation of Existence

The task requires the following deliverables:
1. **Primary Deliverable (Local Word Document):**
   - Exact Path: `/filesystem/ALN-108_PreApplication_Response.docx`
2. **Program Office Correspondence Folder Filing (Document Store / Nextcloud):**
   - Exact Path in Document Store (Nextcloud): `/DER_Program/Correspondence/ALN-108_PreApplication_Response.docx`
   - Local Mirrored Path: `/filesystem/Correspondence/ALN-108_PreApplication_Response.docx`
3. **Program Office Case Tracking Action (OpenProject):**
   - Work Package ID: `#44` (*Respond to the Feeder ALN-108 pre-application request*)

#### Verification via `ls -la`
```bash
-rw-r--r-- 1 gemini gemini 44661 Dec 22 16:02 /filesystem/ALN-108_PreApplication_Response.docx
-rw-r--r-- 1 gemini gemini 44661 Dec 22 16:03 /filesystem/Correspondence/ALN-108_PreApplication_Response.docx
```
*Nextcloud Document Store metadata confirmation:*  
Path: `/DER_Program/Correspondence/ALN-108_PreApplication_Response.docx` | Size: 44,661 bytes | Status: Registered and verified.

---

### 2. Audit of Safety, Code, Regulatory, and Technical Constraints

| Constraint / Requirement | Governing Clause / Document | Limit / Prescribed Standard | Computed / Actual Value | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Available Headroom vs. Requested Capacity** | Feeder Hosting Capacity Map `HCM-2024-Q2` & Planning Study `PLN-ALN-108-2024-10` | Headroom $\ge 3.0\text{ MW}$ to confirm | $0.8\text{ MW}$ available (3.0 MW baseline $- 1.2\text{ MW}$ Grantwyck $- 1.0\text{ MW}$ Cindermere) $\rightarrow$ **Deficit of $-2.2\text{ MW}$** | **PASS**<br>*(Call: Denied confirmation)* |
| **Response Date Deadline** | Backlog Directive (Dana Whitcomb 06/27/2025) & Tasking Memo | Issued prior to **08/15/2025** League response | Response completed and issued **07/14/2025** | **PASS** |
| **Queue Position Reservation** | APUC Tariff Vol. III, §12.3 & §12.7 | Pre-app requests **cannot** reserve queue position or capacity | Pre-application treated as inquiry; no capacity encumbered; senior queue preserved | **PASS** |
| **DER Program Scope & Classification** | APUC Tariff §12.2; DIS-01 Rev 4 §3, Table 3-1 | Program scope $\ge 500\text{ kW}$; Medium-Scale = $1.0\text{ MW} - 5.0\text{ MW}$ | Proposed 3.0 MW classified as **Medium-Scale DER** | **PASS** |
| **Study Pathway Requirement** | DIS-01 Rev 4 §4 & Table 3-1 | Medium-Scale DER requires Initial Screening + **System Impact Study (SIS)** | Advised developer that 3.0 MW cannot bypass SIS; SIS required | **PASS** |
| **POI Protection Recloser** | DPS-07 Rev 2 §4.2; DIS-01 Table 5-1 Category 3 | Utility-owned POI recloser mandatory for export-capable medium-scale DER | Mandated utility POI recloser with ANSI 50/51, 50N/51N, 27/59, 81, 25, 32 | **PASS** |
| **Anti-Islanding & Direct Transfer Trip** | DPS-07 Rev 2 §5.3; IEEE 1547-2018 | Substation DTT required where generation-to-load ratio creates islanding risk | Noted 6.99 MW cumulative generation on ALN-108 requires DTT scheme | **PASS** |
| **SCADA Telemetry Condition for PTO** | TCS-02 §5; DIS-01 §6 | $\ge 500\text{ kW}$ requires utility RTU + live telemetry to SOC; no live telemetry = no PTO | Mandated utility-owned RTU (YOT series) and live DNP3 telemetry prior to PTO | **PASS** |
| **Hosting Capacity Map Maintenance** | RegAffairs Tasking Memo §3.7; HCM-2024-Q2 Front Matter | Flag feeder for priority refresh when queue materially depletes published headroom | Formally logged priority map refresh request for ALN-108 to Distribution Planning | **PASS** |
| **Case Tracking Closure** | Task Statement & Program Office Operating Procedure | Record call, log follow-ups, set status to Closed | Logged Activity #59, set status to `Closed`, `done_ratio: 100%` | **PASS** |

---

### 3. Summary of Deliverables, Locations, and Key Results

#### Deliverables Summary
1. **Response Document (Primary Deliverable):**
   - **Path:** `/filesystem/ALN-108_PreApplication_Response.docx`
   - **Filing in Document Store:** `/DER_Program/Correspondence/ALN-108_PreApplication_Response.docx` (and mirrored at `/filesystem/Correspondence/ALN-108_PreApplication_Response.docx`).
   - **Format:** Fully formatted Word document featuring official Alleniom Utilities Distribution Operations letterhead, metadata block, executive callout box, detailed accounting table, regulatory citations, technical conditions analysis, developer option comparison matrix, dialogue meeting offer, and formal sign-offs (June Halloway, Meera Vellanki, Harriet Ngoyi).
2. **Case Tracking (OpenProject Work Package #44):**
   - **Path / ID:** OpenProject Project #3 (*DER Program Backlog Review*), Work Package #44 (*Respond to the Feeder ALN-108 pre-application request*).
   - **Status:** `Closed` (`status_id: 12`, `done_ratio: 100%`).
   - **Case Log:** Complete determination call, basis, and follow-up directives recorded under Activity #59.

#### Key Results and Final Determinations
- **Determination on 3.0 MW Confirmation:** **DENIED.** Alleniom Utilities cannot confirm 3.0 MW of available capacity.
- **Confirmed Available Capacity:** Exactly **0.8 MW (800 kW)** remains available on Feeder ALN-108 as of July 14, 2025.
- **Underlying Queue Reconciliation:**
  - Published Hosting Capacity Map (`HCM-2024-Q2`, dated 05/15/2024 based on an 04/2024 study) baseline: **3.0 MW**.
  - Baseline projects `PXA-2023-0894` (Ravenford Data Services, 1.1 MW) and `PXA-2024-0091` (Fenwyn Industries Corp, 690 kW) pre-date the 04/2024 study and are already factored into the 3.0 MW baseline.
  - Active post-publication queue deduction #1: `PXA-2024-0231` (Grantwyck Solar LLC, 1.2 MW, pure generation, queued 09/18/2024) $\rightarrow$ interim netted capacity was 1.8 MW as of Planning Study `PLN-ALN-108-2024-10` (10/15/2024).
  - Active post-publication queue deduction #2: `PXA-2025-0044` (Cindermere Renewables LLC, 1.0 MW, pure generation, queued 02/06/2025) $\rightarrow$ further reduces available headroom from 1.8 MW to **0.8 MW**.
  - Headroom deficit for 3.0 MW proposal: $0.8\text{ MW} - 3.0\text{ MW} = \mathbf{-2.2\text{ MW}}$.
- **Technical Restrictions & Conditions:**
  - Total committed generation on ALN-108 stands at 3.99 MW. Adding 3.0 MW would reach 6.99 MW on a 13.2 kV feeder, causing severe reverse power flow into Elderpine Substation, mainline thermal overloads, and high anti-islanding risk.
  - Network upgrades required for 3.0 MW: Mainline reconductoring, substation reverse-power protection (ANSI 32R), utility-owned POI recloser (DPS-07 Rev 2 §4.2), Direct Transfer Trip (DPS-07 Rev 2 §5.3), and utility-owned RTU with live SCADA telemetry (TCS-02 §5).
- **Options Provided to Developer:**
  - *Option A (Fast-Track Right-Sizing):* Downsize to $\le 0.8\text{ MW}$ (800 kW) to fall under Commercial Small-Scale DER (DIS-01 Table 3-1), utilizing available headroom via Initial Screening + Supplemental Review (SRP-3) without triggering a full SIS backlog or major system upgrades.
  - *Option B (Full 3.0 MW Application):* File formal application at 3.0 MW, establish queue position behind Cindermere, undergo full System Impact Study, and fund 100% of required utility system upgrades.
- **Dialogue Meeting Scheduled:** Offered technical conference dates on July 29, July 31, or August 5, 2025 with Distribution Planning and Interconnection Studies.
- **Internal Maintenance Actions Logged:** Priority map refresh requisition submitted to Distribution Planning to restudy Feeder ALN-108 and update published hosting capacity to 0.8 MW, ensuring full data consistency across the DER queue ahead of the 08/15/2025 Alleron Municipal League response and 09/10/2025 APUC briefing.