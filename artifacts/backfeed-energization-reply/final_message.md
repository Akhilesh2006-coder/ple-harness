### 1. Required Deliverables & File Verification
- **Word Reply Letter:** `/filesystem/Halbray_Backfeed_Reply.docx` — verified via `ls -la` (`41,452` bytes, non-empty, opens cleanly with `python-docx`).
- **OpenProject Work Package:** One work package opened in `DER Program Backlog Review` (Project ID: `3`) — verified via `openproject_mcp_get_work_package` as **Work Package `#47`** (`Halbray Field Solar Site 3 (PXA-2024-0002) — Pre-PTO Backfeed Closeout Items (Feeder ALN-159)`).

---

### 2. Engineering & Code Compliance Audit (Records as of 07/14/2025)

| Constraint / Requirement | Code / Permit / Standard Basis | Record Value / Computed Value | Limit / Requirement | Status |
|---|---|---|---|---|
| **AHJ Final Electrical Approval** | Kelloway Twp. Permit `EP-25-0418` ("No permitted work shall be energized before final approval") | Inspection booked for 07/24/2025; no final approval issued as of 07/14/2025 | Written final approval required prior to energization | **FAIL (Hold)** |
| **CSB-1 Main Breaker Continuous Rating** | NFPA 70 (NEC 2023) §690.8(B)(1), §705.28(A), §215.3; Dwg E-201 Rev B | Combined output = `1,660 A` (`1,659.9 A`); 125% = `2,075 A`; installed main breaker = `2,000 A` (100%-rating not stated) | ≥ `2,075 A` (unless assembly & breaker listed 100%-rated) | **FAIL (Action Required)** |
| **AUX-1 Remote Panelboard Disconnecting Means** | NFPA 70 (NEC 2023) §225.31, §225.32, §225.33(A); Dwg E-202 Rev B | `8` branch breakers (3-pole 15 A), Main Lugs Only (MLO), no local main disconnect | ≤ `6` disconnects or single main disconnecting means | **FAIL (Action Required)** |
| **Tracker Row Drive Circuits (Exposed Runs)** | NFPA 70 (NEC 2023) §336.10; Dwg E-203 Rev B | `3 × 12 AWG Cu Type TC` exposed along row piles (96 rows, Blocks 1–8) | Exposed runs require `Type TC-ER` or raceway/cable tray | **FAIL (Action Required)** |
| **Outdoor Strut Corrosion Protection** | NFPA 70 (NEC 2023) §300.6(A); Dwg E-202 Rev B | `1-5/8 in.` steel strut, green enamel finish, outdoors (NEMA 3R) | Corrosion-resistant outdoor/wet-location protection | **FAIL (Action Required)** |
| **T-1 Primary Fuse Protection** | NEC 2023 Table 450.3(A); Dwg E-201 Rev B | Primary FLA = `109.4 A`; fuse = `150E` (`137%`) | ≤ `300%` (with secondary OCPD) | **PASS** |
| **T-1 Secondary OCPD** | NEC 2023 Table 450.3(A); Dwg E-201 Rev B | Secondary FLA = `1,804.2 A`; breaker = `2,000 A` (`110.8%`) | ≤ `125%` | **PASS** |
| **Short-Circuit Current Ratings (SCCR)** | NEC 2023 §110.9, §110.10; Dwg E-201/E-301 | Available fault current at CSB-1 = `31.4 kA` (infinite bus `31.38 kA`); CSB-1, AUX-1, ACP-1–4, AD-1–4 rated `65 kA` | ≥ `31.4 kA` | **PASS** |
| **NG-XT-225 Inverter Circuit & EGC** | NEC 2023 §690.8(B)(1), Table 310.16, Table 250.122; Dwg E-301 | `162.4 A` × 125% = `203.0 A`; `225 A` breaker; `4/0 AWG Cu` (`230 A` @ 75°C); EGC `4 AWG Cu` | OCPD ≥ `203 A`, conductor ≥ `203 A`, EGC ≥ `4 AWG Cu` | **PASS** |
| **NG-XT-125 Inverter Circuit & EGC** | NEC 2023 §690.8(B)(1), Table 310.16, Table 250.122; Dwg E-301 | `90.2 A` × 125% = `112.8 A`; `125 A` breaker; `1 AWG Cu` (`130 A` @ 75°C); EGC `4 AWG Cu` | OCPD ≥ `113 A`, conductor ≥ `113 A`, EGC ≥ `6 AWG Cu` | **PASS** |
| **Collection Feeders C-1 to C-4 & EGC** | NEC 2023 §690.8(B)(1), Table 310.16, §250.122(F); Dwg E-201 | `415 A` × 125% = `518.8 A`; `600 A` breaker; 2×`350 kcmil Cu` (`620 A` @ 75°C); EGC `1 AWG Cu` per duct | OCPD ≥ `519 A`, conductor ≥ `519 A`, EGC ≥ `1 AWG Cu`/duct | **PASS** |
| **AUX-1 Feeder & EGC** | NEC 2023 §408.36, Table 250.122; Dwg E-201 | `30 A` breaker in CSB-1; `10 AWG Cu` (`30 A`); EGC `10 AWG Cu`; AUX-1 bus `100 A` | OCPD ≤ `100 A` bus, conductor ≥ `30 A`, EGC ≥ `10 AWG Cu` | **PASS** |
| **Grounding Electrode Conductor (GEC)** | NEC 2023 §250.52(A)(4), §250.66(C); Dwg E-201 | Ground ring `2 AWG bare Cu`; GEC `4/0 AWG bare Cu`; earth resistance `3.1 Ω` | Ground ring ≥ `2 AWG Cu`; GEC ≥ `2 AWG Cu` | **PASS** |
| **Inverter CEL Listing** | `ENG-PRC-014 §4.1`, `CEL-2025-Q2` | `NG-XT-225` (8) & `NG-XT-125` (4) in body of `CEL-2025-Q2` (UL 1741-SB) | Listed on current CEL edition | **PASS** |
| **Utility Facilities & ISA** | `ISA-Halbray-Field-Site-3`, `CX-HB-03` | ISA executed 11/18/2024; RTU accepted 07/02/2025; POI recloser settings 06/16/2025 & SAT 07/07/2025; meter RM-0002 set 07/08/2025 | Complete prior to backfeed | **PASS** |

---

### 3. Final Summary
- **Deliverable 1:** `/filesystem/Halbray_Backfeed_Reply.docx` — Formal reply letter from S. Rennick (Commissioning Coordinator, DER Program Office, Alleniom Utilities) dated 07/14/2025 to Imogen Strathe (Halbray Community Solar LP), plainly stating that Alleniom **cannot confirm energization on 07/29/2025** as of 07/14/2025, summarizing completed utility-side prerequisites and PTO-deferred items, detailing all five items standing in the way (Permit EP-25-0418 final approval plus the four NEC 2023 construction-record findings) with exact bases, required actions, and responsible parties, and restating the ISA backfeed conditions (Distribution Operations switching order; inverters disabled / no parallel operation prior to written PTO).
- **Deliverable 2:** OpenProject Work Package **`#47`** in **`DER Program Backlog Review`** (Project ID: `3`), assigned to **S. Rennick** (Type: Task, Priority: High, Dates: `2025-07-14` to `2025-07-29`), documenting all five closeout items Halbray Community Solar LP and Tamsworth Electrical Constructors Inc. must settle before the pre-PTO backfeed.