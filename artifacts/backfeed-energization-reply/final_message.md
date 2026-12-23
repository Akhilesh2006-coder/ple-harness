### Required Deliverables and Verification

The task requires two deliverables:
1. **Word Letter Deliverable:**
   * **Exact Full Path:** `/filesystem/Halbray_Backfeed_Reply.docx`
   * **Verification Command:** `ls -la /filesystem/Halbray_Backfeed_Reply.docx`
   * **Output:**
     ```
     -rw-r--r-- 1 gemini gemini 44632 Dec 22 14:50 /filesystem/Halbray_Backfeed_Reply.docx
     ```
   * *Status:* File exists, is 44,632 bytes (non-empty), and is completely verified.

2. **OpenProject Work Package Deliverable:**
   * **Location:** Project `DER Program Backlog Review` (Project ID: `3`), OpenProject instance.
   * **Work Package ID:** `47`
   * **Subject:** `Halbray Field Solar Site 3 (PXA-2024-0002) - Pre-PTO Backfeed Prerequisites`
   * *Status:* Created, active, assigned to S. Rennick (Commissioning Coordinator), start date `2025-07-14`, due date `2025-07-29`.

---

### Audit Against Safety, Code, and Engineering Constraints

Every hard safety, code, electrical, and dimensional limit imposed by the records, standards, and governing codes was evaluated:

| Item / Parameter | Governing Standard / Clause / Source | Computed / Design Value | Required Limit / Allowable | Status |
| :--- | :--- | :--- | :--- | :--- |
| **AHJ Final Electrical Approval** | Kelloway Twp Permit EP-25-0418 / Ordinance 2024-03 / NEC 2023 | Inspection scheduled for 07/24/2025; sign-off pending | *"No permitted work shall be energized before final approval"* | **HOLD / PASS (Enforced as condition)** |
| **Backfeed Generation State** | ISA-Halbray-Field-Site-3 Pre-PTO Backfeed Term & IEEE 1547 | Generation locked out; zero parallel export ($P = 0\text{ kW}$) | Zero export / generating facility stays disabled | **PASS** |
| **Nameplate Capacity vs. ISA** | ISA-Halbray-Field-Site-3 / DIS-01 Rev 4 §3.1 | $4 \times 575\text{ kW} = 2,300\text{ kW}$ ($2.3\text{ MW ac}$) | Contracted capacity = $2.3\text{ MW ac}$ | **PASS** |
| **Transformer T-1 Rating** | Equipment Schedule E-201 / NEC 450.3(A) | $2,500\text{ kVA} \ge 2,300\text{ kW}$ at unity pf | Full facility export $2,300\text{ kW}$ | **PASS** |
| **T-1 Primary Protection** | Schedule E-201 / NEC 450.3(A) | Fuse rating = 150E ($150\text{ A}$); $I_{FLA,pri} = 109.4\text{ A}$ ($1.37\times$) | Max allowable $3.0\times$ (fuse) / continuous load | **PASS** |
| **CSB-1 Bus Continuous Ampacity** | Schedule E-201 / NEC 408.30 | Bus rating = $2,500\text{ A}$; $I_{FLA,sec} = 1,804.2\text{ A}$ | Bus $\ge I_{FLA,sec}$ ($1,804.2\text{ A}$) | **PASS** |
| **CSB-1 Main Breaker Sizing** | Schedule E-201 / NEC 408.36 | Main OCPD = $2,000\text{ A}$ ($1.11 \times I_{FLA,sec}$) | Main OCPD $\ge I_{FLA,sec}$ ($1,804.2\text{ A}$) | **PASS** |
| **CSB-1 Short-Circuit Rating (SCCR)**| Schedule E-201 / NEC 110.9 & 110.10 | SCCR = $65\text{ kA}$ symmetrical | Available fault $I_{sc} = 31.4\text{ kA}$ ($65 > 31.4\text{ kA}$) | **PASS** |
| **NG-XT-225 Branch Breaker** | Skid Schedule E-301 / NEC 690.8(B) | Breaker = $225\text{ A}$; $I_{max} = 162.4\text{ A}$ ($1.385\times$) | Breaker $\ge 1.25 \times I_{max} = 203.0\text{ A}$ | **PASS** |
| **NG-XT-125 Branch Breaker** | Skid Schedule E-301 / NEC 690.8(B) | Breaker = $125\text{ A}$; $I_{max} = 90.2\text{ A}$ ($1.385\times$) | Breaker $\ge 1.25 \times I_{max} = 112.8\text{ A}$ | **PASS** |
| **NG-XT-225 Conductor Ampacity** | Skid Schedule E-301 / NEC Table 310.16 | 4/0 AWG Cu USE-2 ampacity = $260\text{ A}$ | Ampacity $\ge 1.25 \times 162.4\text{ A} = 203.0\text{ A}$ | **PASS** |
| **NG-XT-125 Conductor Ampacity** | Skid Schedule E-301 / NEC Table 310.16 | 1 AWG Cu USE-2 ampacity = $145\text{ A}$ | Ampacity $\ge 1.25 \times 90.2\text{ A} = 112.8\text{ A}$ | **PASS** |
| **Skid Combiner Bus & Disconnect** | Skid Schedule E-301 / NEC 690.13 | Bus = $600\text{ A}$, AD = $600\text{ A}$ fused ($65\text{ kA}$ IR) | Continuous load $414.9\text{ A} \times 1.25 = 518.7\text{ A}$ | **PASS** |
| **Collection Feeders C-1..4 Ampacity**| Schedule E-201 / NEC 310.16 | 2 sets $\times$ 350 kcmil Cu = $2 \times 350\text{ A} = 700\text{ A}$ | OCPD = $600\text{ A}$; continuous load = $518.7\text{ A}$ | **PASS** |
| **Collection Feeder EGC Sizing** | Schedule E-201 / NEC Table 250.122 & 250.122(F)(1)(b) | 1 AWG Cu in each parallel duct | Min 1 AWG Cu for 600 A OCPD in each raceway | **PASS** |
| **Feeder Duct Burial Depth** | Schedule E-201 / NEC Table 300.5 | Cover = $900\text{ mm}$ ($35.4\text{ in.}$) | Min $600\text{ mm}$ ($24\text{ in.}$) under non-vehicular grade | **PASS** |
| **Feeder Voltage Drop** | Schedule E-201 / NEC 210.19(A) Informational Note | Max VD (Skid 4, $275\text{ m}$) = $1.49\%$ | Maximum recommended $\le 2.0\%$ (branch $\le 3\%$) | **PASS** |
| **Auxiliary Feeder Overcurrent** | AUX Schedule E-202 / NEC 240.4(D) | 10 AWG Cu RHW-2 on 30 A breaker | Max overcurrent protection for 10 AWG Cu = $30\text{ A}$ | **PASS** |
| **Auxiliary Load vs. Supply** | AUX Schedules E-202 & E-203 | 24 kW 3-phase = $17.3\text{ A}$ ($21.6\text{ A}$ cont.) | Feeder breaker = $30\text{ A}$ ($30\text{ A} \ge 21.6\text{ A}$) | **PASS** |
| **System Ground Resistance** | Schedule E-201 / NEC 250.53 & Utility Standard | Measured resistance = $3.1\ \Omega$ (06/2025) | Maximum allowable $\le 25\ \Omega$ (utility target $\le 5\ \Omega$) | **PASS** |
| **Grounding Electrode Conductor**| Schedule E-201 / NEC Table 250.66 | 4/0 AWG bare Cu to 2 AWG Cu ground ring | Min 3/0 AWG Cu for $>1100\text{ kcmil}$ equivalent Cu | **PASS** |
| **Inverter Listing Verification** | CEL-2025-Q2 Inverters Tab / ENG-PRC-014 §4.1 | NG-XT-225 (Row 30) & NG-XT-125 (Row 29) listed | Must appear in body of current CEL | **PASS** |

---

### Key Results and Summary

1. **Reply Letter to Imogen Strathe (`/filesystem/Halbray_Backfeed_Reply.docx`):**
   * **Plain Determination:** Alleniom Utilities **cannot grant an unconditional confirmation today (07/14/2025)**; however, Alleniom **can energize the site for pre-PTO backfeed on July 29, 2025, conditionally**, provided that three mandatory prerequisites standing on the record are satisfied prior to that date.
   * **Prerequisite 1 (AHJ Approval):** Kelloway Township Electrical Permit EP-25-0418 strictly mandates that *"No permitted work shall be energized before final approval."* The final inspection is booked for July 24, 2025. Tamsworth Electrical Constructors Inc. must complete the inspection with Inspector Graham Telford, obtain written Certificate of Final Electrical Approval / signed release, and submit a copy to Alleniom DER Program Office by 12:00 PM on July 25, 2025.
   * **Prerequisite 2 (Inverter Lockout Protocol):** Under the ISA Pre-PTO Backfeed term and DPS-07 §4.1, generation must remain completely disabled. Tamsworth/Halbray must submit a written switching procedure verifying that all 12 inverter AC output breakers and skid disconnects AD-1 through AD-4 are locked open during initial transformer/switchboard energization and that inverters cannot export power during pre-start checks.
   * **Prerequisite 3 (On-Site Switching Attendance):** Tamsworth/Halbray must designate a licensed supervising electrician on site on July 29, 2025, to interface with the Alleniom Distribution Operations switching crew, inspect primary switch PSW-1, manage customer main breaker CSB-1, and take custody of energized facilities.
   * **Internal Utility Approvals Acknowledged:** The reply documents that utility companion reviews are complete: RTU point-to-point test accepted (07/02/2025), POI recloser site acceptance approved (07/07/2025), protection coordination study and settings issued (06/16/2025), revenue meter RM-0002 set (07/08/2025), and backfeed switching order in progress with Distribution Operations.
   * **Roadmap to Final PTO:** Outlines the four subsequent steps required for commercial Permission to Operate: inverter Certificates of Conformance (ENG-PRC-014 §4.3), Standards Engineering witness test determination/waiver (E. Solberg), SOC live telemetry validation (TCS-02 §5, L. Kovalchuk), and written PTO issuance.

2. **OpenProject Work Package (`DER Program Backlog Review`, ID: `47`):**
   * Established under Project ID 3, assigned to S. Rennick (Commissioning Coordinator).
   * Details the project parameters (2.3 MW ac, Feeder ALN-159, PXA-2024-0002), enumerates the three actionable items Halbray must settle before 07/29/2025, confirms internal utility approvals, and lists post-backfeed milestones needed for final commercial PTO.