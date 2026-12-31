### Required Deliverables & Verification

| Deliverable | Exact Path / Location | Verification |
|---|---|---|
| Word Reply Letter to Imogen Strathe | `/filesystem/Halbray_Backfeed_Reply.docx` | Confirmed via `ls -la`: exists, 41,408 bytes, non-empty (`python-docx` verified: 24 paragraphs, 1 summary table) |
| OpenProject Work Package | Project `DER Program Backlog Review` (ID `3`) — Work Package `#47` | Confirmed via `openproject_mcp_get_work_package`: Task, High priority, `2025-07-14` to `2025-07-29`, all five prerequisites listed |

---

### Engineering & Code Constraint Audit (as of 07/14/2025)

| Constraint / Code Clause | Computed / Record Value | Required Limit / Standard | Status |
|---|---|---|---|
| **AHJ Final Approval** — Kelloway Township Permit `EP-25-0418` (05/12/2025) | Final inspection booked `07/24/2025`; no final approval issued as of `07/14/2025` | *"No permitted work shall be energized before final approval."* | **FAIL (Blocker)** |
| **CSB-1 Main Breaker Continuous Duty** — NFPA 70 (NEC 2023) §705.28(A)–(B), §690.9(B) | $I = 2,300\text{ kW} / (\sqrt{3} \times 800\text{ V}) = 1,659.9\text{ A}$; $125\% \times I = 2,074.9\text{ A}$; installed main breaker = `2,000 A` (80%-rated = 1,600 A continuous) | $\ge 2,074.9\text{ A}$ (2,500 A standard size) unless 2,000 A breaker & assembly are UL-listed for 100% continuous duty | **FAIL (Blocker)** |
| **Inverter Output Conductors Aboveground** — NFPA 70 (NEC 2023) §338.12(B)(2), Table 310.4(A) | `2 kV Type USE-2` in rigid steel conduit on skids `SK-1`–`SK-4` (Drawing `E-301 Rev B`) | Single-rated Type USE-2 prohibited aboveground in raceways; must be dual-rated (e.g., `RHW-2/USE-2`) or `Type RHW-2` | **FAIL (Blocker)** |
| **Tracker Row Slew-Drive Cable** — NFPA 70 (NEC 2023) §336.10, §336.12(2) | `3 × 12 AWG Cu Type TC` run exposed along tracker row piles (Drawing `E-203 Rev B`) | Standard Type TC prohibited outside cable tray/raceway; requires listed `Type TC-ER` per §336.10(7) or raceway/tray | **FAIL (Blocker)** |
| **800 V Branch Circuits (`AUX-1` to `TC-1`–`TC-8`)** — NFPA 70 (NEC 2023) §210.6(D)–(E) | Eight 3-pole 15 A branch circuits at `800 V` (Drawing `E-202 Rev B`) | >600 V nominal branch circuits require documented qualified-person maintenance/supervision (§210.6(E)) and 800 V listings | **FAIL / Unverified (Blocker)** |
| **CSB-1 Busbar Rating** — NFPA 70 (NEC 2023) §705.12(B)(3)(3) | Sum of feeder/aux breakers = $4 \times 600 + 30 = 2,430\text{ A}$ | $\le 2,500\text{ A}$ busbar rating | **PASS** |
| **T-1 Overcurrent Protection** — NFPA 70 (NEC 2023) Table 450.3(A) | Primary fuse `150E` = 137% of $109.35\text{ A}$; secondary breaker `2,000 A` = 110.9% (or `2,500 A` = 138.6%) of $1,804.2\text{ A}$ | Primary $\le 300\%$; Secondary $\le 250\%$ ($Z = 5.75\% \le 6\%$) | **PASS** |
| **Short-Circuit Current Rating** — NEC §110.9 / §110.10 | Available fault current at CSB-1 = `31.4 kA` ($1,804.2\text{ A}/0.0575 = 31.38\text{ kA}$) | All equipment (`CSB-1`, `AUX-1`, `ACP-1`–`4`, `AD-1`–`4`) rated `65 kA` $\ge 31.4\text{ kA}$ | **PASS** |
| **Collection Feeders & EGCs (`C-1`–`C-4`)** — NEC Table 310.16, Table 250.122, §250.122(F)(1)(a) | 2 sets of `350 kcmil Cu RHW-2` = `620 A` (75 °C) vs. `600 A` breaker / `518.7 A` (125% skid); `1 AWG Cu` EGC in each duct | Ampacity $\ge 600\text{ A}$; EGC $\ge 1\text{ AWG Cu}$ in each parallel duct | **PASS** |
| **Inverter CEL Listing** — `CEL-2025-Q2`, `ENG-PRC-014 §4.1` | `8 × Nordreem NG-XT-225`, `4 × Nordreem NG-XT-125` | Listed on current `CEL-2025-Q2` (UL 1741-SB) | **PASS** |

---

### Final Summary
1. **`/filesystem/Halbray_Backfeed_Reply.docx`**: Formal reply letter dated `07/14/2025` to Imogen Strathe (Halbray Community Solar LP) stating plainly that Alleniom Utilities **cannot confirm or authorize pre-PTO backfeed energization on 07/29/2025** on the current record, detailing all five open items (Kelloway Township final approval under Permit `EP-25-0418` plus four NEC 2023 compliance items on Drawings `E-201`, `E-202`, `E-203`, and `E-301 Rev B`), their bases, required actions before `07/29/2025`, and responsible parties, while noting the utility/metering/CEL items already satisfied.
2. **OpenProject Work Package `#47`** in **`DER Program Backlog Review`** (Project ID `3`): Tracks all five pre-PTO backfeed prerequisites for Halbray Field Solar Site 3 (`PXA-2024-0002`, Feeder `ALN-159`) with a target due date of `2025-07-29`.