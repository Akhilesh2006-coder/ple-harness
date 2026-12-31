### Deliverable Confirmation

The task requires one deliverable:
- **`/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx`** — Confirmed present and non-empty (`17,695 bytes`, verified via `ls -la` and reopened with `python-docx`). Built on `/filesystem/Thelbridge_Verification_Memo_TEMPLATE_v2.docx`, addressed to Rachel Marlbeck, signed under Adrian Vance dated `07/20/2026`, preserving all five template sections (`1. PURPOSE`, `2. DOCUMENTS REVIEWED`, `3. BASIS OF REVIEW`, `4. FINDINGS`, `5. CONCLUSION AND RECOMMENDATION`).

---

### Audit Against Hard Safety, Code, and Dimensional Constraints

| Constraint / Check | Governing Basis | Computed Value | Limit / Requirement | Status |
|---|---|---|---|---|
| **Base heave (unpumped, El. 738.0)** | CB-DBM-001 Rev.2 §6.2; GIR §§8.2, 9.4 | $FS = 648.0 / 1{,}123.2 = 0.58$ | $FS_{\text{heave}} \ge 1.50$ | **FAIL** (confirms relief wells required) |
| **Base heave (controlled, El. 726.5)** | CB-DBM-001 Rev.2 §6.2; GIR §§8.2, 9.4 | $FS = 648.0 / 405.6 = 1.60$ | $FS_{\text{heave}} \ge 1.50$ | **PASS** (arithmetic; dewatering plan & NPDES missing) |
| **Base heave at stop-work trigger (El. 727.0)** | CB-DBM-001 Rev.2 §6.2; Rev.2 §R2.7 | $FS = 648.0 / 436.8 = 1.48$ | $FS_{\text{heave}} \ge 1.50$ ($\le \text{El. } 726.92$) | **FAIL** (trigger must be $\le \text{El. } 726.8$) |
| **Layered lateral loading above subgrade** | Rev.2 §R2.3; GIR §§6.1–7.3 | $P = 19{,}609.4\text{ lb/ft}$; $M_D = 237{,}275\text{ ft-lb/ft}$ | Matches Rev.2 ($19{,}610\text{ lb/ft}$; $237{,}293\text{ ft-lb/ft}$) | **PASS** (carry forward) |
| **CL clay undrained shear strength ($s_u$)** | CB-DBM-001 Rev.2 §9; GIR Rev.2 §6.3 | Used $1{,}400\text{ psf}$ (Rev.1 §3.2) | $s_u = 900\text{–}1{,}100\text{ psf}$ (GIR governs) | **FAIL** |
| **Sheet-pile toe embedment ($D = 6.5\text{ ft}$)** | USACE EM 1110-2-2504; USS Manual | $FS_{\text{toe}} = 0.81$ ($s_u=1{,}100$), $0.56$ ($1{,}000$), $0.31$ ($900$) | $FS_{\text{toe}} \ge 1.50$ | **FAIL** (rotational toe kickout) |
| **Tieback bond-zone stratum** | Rev.1 §10.1; Rev.2 §R2.5; GIR §6.1 | El. $736.95$ to El. $728.74$ (100% in CL clay) | Seated in SW-GW below El. $720.0$ (needs $74.6\text{ ft}$ free at 20°) | **FAIL** |
| **Tieback bond capacity ($FS_{\text{anchor}}$)** | FHWA-IF-99-015 Table 4 | $1.93$ (on Kesterline's 20 psi / 56.2k); $0.48\text{–}0.97$ in CL clay (5–10 psi); corrected demand $89.4\text{–}111.5\text{ kips}$ | $FS_{\text{anchor}} \ge 2.00$ | **FAIL** |
| **Global overturning & sliding (Rev.1 §8)** | Rev.1 §8; Rev.2 Table 1 | Stale dry-case ($M_o = 177.6\text{ kip-ft/ft}$) | Must reflect Rev.2 wet loading & geometry | **FAIL** |
| **Flexure (R2.6), deflection (R2.7), wale (§11.4)** | AISC 360-16 Ch. F; Rev.1 §§11.4, 12.3 | $FS_{\text{flex}} = 1.94$; $\delta = 1.3\text{ in} < 1.44\text{ in}$ (under invalid R2.4/R2.5) | Re-verify under redesigned toe & anchor loads | **FAIL** (cannot carry forward as final) |
| **Dewatering design & Ohio EPA NPDES permit** | GIR §9.6; 31-DW-A Rev.1 Arts. 1.2, 4.1–4.2 | Not submitted (31-DW-A excludes Block B) | Required prior to aquifer depressurization | **FAIL** |
| **Consolidation / downdrag on Block B piles** | GIR §§8.1, 8.3; Spec 31 20 00 §3.6 | $+1.48\text{ in}$ incremental ($2.43\text{ in}$ standalone; $8.76\text{ in}$ total w/ fill) | Spec 31 20 00 §3.6 ($1.0\text{ in}$ total / $0.5\text{ in}$ diff.); Item 049 pile capacity | **FAIL** (unassessed; compounds Item 049) |

---

### Full Summary

- **Deliverable:** `/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx`
- **Determination:** Submittal 31-SH-B Rev.1 as supplemented by Rev.2 (`KE-L-2026-0713`, sealed 07/13/2026) is **NOT VERIFIED** and is **REJECTED (Revise and Resubmit)**.
- **Register Response (A. Vance, 07/20/2026):** **Status = `Open`** (not closed; verification date remains `—`). The Block B plant-room excavation hold-point is **not released**.
- **Impact on Permanent Work at Block B:** The 11.5 ft confined-aquifer depressurization (El. 738.0 $\to$ El. 726.5) increases mid-depth effective stress in the normally-consolidated CL clay by $358.8\text{ psf}$ ($\Delta u = 717.6\text{ psf}$ at El. 720.0), inducing $+1.48\text{ in}$ incremental virgin consolidation settlement ($2.43\text{ in}$ standalone) and compounding downdrag on the 48 already-driven Block B pipe piles (open Item 049), while risking settlement at adjacent Block C footings and the Block A/B mat. Shoring instability (R2.4/R2.5) further threatens adjacent Block B pile caps and piles.
- **Prerequisites & 08/10/2026 Start:** Excavation cannot start until (1) **Kesterline Engineering, PC** (via Rowan Bay) submits sealed **Submittal 31-SH-B Rev.3**; (2) **Rowan Bay Constructors, Inc.** submits a **Block B Depressurization/Dewatering Plan** and **Ohio EPA NPDES permit**; (3) **Calloway Braddock** and **Kelbrook Geotechnical** issue written concurrence on depressurization-induced downdrag and settlement; and (4) **Thelbridge** verifies and closes **Items 048, 049, and the groundwater component of Item 056**. The planned **08/10/2026 excavation start cannot be met** and must be rescheduled.