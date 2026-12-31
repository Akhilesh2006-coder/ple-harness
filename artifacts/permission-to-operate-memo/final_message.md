### Deliverables & Verification

1. **Word Memorandum:** `/filesystem/Corwyn_PTO_Memo.docx`
   - Verified via `ls -la`: exists, non-empty (`42,402 bytes`), formatted cleanly (4 pages when rendered to PDF).
   - Addressed to Lena Kovalchuk (SOC Shift Supervisor) from the DER Program Office Reviewing Engineer (P.E.), working from the record as of `07/14/2025`, with P.E. signature block.
2. **OpenProject Work Package:** Project `DER Program Backlog Review` (Project ID `3`), **Work Package #47**
   - Subject: *Corwyn Office Complex PV (PXA-2023-0629) — PTO Issuance Review (08/04/2025)*
   - Assignee: Lena Kovalchuk · Start: `2025-07-14` · Due: `2025-08-04` · Type: `Task` · Priority: `Normal`
   - Verified via `openproject_mcp_get_work_package`: exists and records the determination, supporting basis, and all pre-PTO/at-PTO items by responsible party (including confirming Corwyn Realty Partners has no blocking items).

---

### Audit of Hard Safety, Code, and Standards Constraints

| Constraint / Requirement | Governing Basis | Computed / Record Value | Limit / Requirement | Status |
|---|---|---|---|---|
| Executed ISA & capacity match | Tariff §12.6; ISA §2.4, §3.1 | `ISA-Corwyn-Office-Complex` (09/12/2024); 5 × 140 kW = 700 kW ac | Executed ISA matching 700 kW ac | **PASS** |
| Inverter CEL listing & UL 1741-SB | DIS-01 §4.1; ENG-PRC-014 §4.1 | Vexlar `VX-140C` on `CEL-2025-Q2` (Inverters, row 18); CoC `VX-CC-25-0522` covers all 5 S/Ns | Current CEL listing + CoC on file | **PASS** |
| Witness test — OV2 / OV1 / UV2 / UV1 clearing | ENG-PRC-014 §4.2; IEEE 1547-2018 Cat III | OV2: 0.13–0.14 s; OV1: 12.8–12.9 s; UV2: 1.96–1.98 s; UV1: 20.7–20.9 s | ≤ 0.16 s / ≤ 13.0 s / ≤ 2.0 s / ≤ 21.0 s | **PASS** |
| Witness test — OF2 / OF1 / UF2 / UF1 clearing | ENG-PRC-014 §4.2; IEEE 1547-2018 Cat III | OF2: 0.14–0.15 s; OF1: 299.4–299.6 s; UF2: 0.14–0.15 s; UF1: 299.5–299.7 s | ≤ 0.16 s / ≤ 300 s / ≤ 0.16 s / ≤ 300 s | **PASS** |
| Witness test — Anti-islanding & enter-service | ISA §8.2; IEEE 1547.1-2020 | Anti-islanding: 0.39–0.46 s (at 608 kW); Enter-service: 301–304 s | ≤ 2.0 s cease-to-energize; ≥ 300 s delay | **PASS** |
| AHJ final approval | ISA §6.2; City Ord. 24-118 (NEC 2023) | City of Wrenford Permit `WEP-25-0317` Final Approval 07/02/2025 (no corrections) | Final AHJ approval prior to PTO | **PASS** |
| SWBD-PV busbar & breaker sum | NEC 2023 §705.12(B)(3)(3) | 5 × 225 A + 40 A = 1,165 A; 125% inverter current = 1,050 A | ≤ 1,200 A bus rating | **PASS** |
| SWBD-PV short-circuit rating | NEC 2023 §110.9 | 35 kA SCCR | ≥ 15.7 kA available fault current | **PASS** |
| Inverter AC circuit ampacity & OCPD | NEC 2023 §690.8, §705.28 | 125% of 168 A = 210 A; 225 A breaker; 4/0 Cu = 236.6 A (40 °C/90 °C), 230 A (75 °C) | Breaker ≥ 210 A; conductor ≥ 225 A | **PASS** |
| DC string maximum voltage ($V_{\text{oc}}$ at −24 °C) | NEC 2023 §690.7; VX-140C / RCB-12-1000 | 17 × 49.8 × [1 + (−0.0027)(−49)] = 958.6 V | ≤ 1,000 V max dc | **PASS** |
| DC combiner output current & OCPD | NEC 2023 §690.8(A)-(B) | 9 × 14 A × 1.25 = 157.5 A (125% = 196.9 A); 200 A fuse; 4/0 PV wire = 236.6 A (40 °C) | Fuse ≥ 196.9 A; conductor ≥ 200 A | **PASS** |
| RTU station-service UPS ride-through | TCS-02 §3.4 | Corvane `OL-1500R` 1.5 kVA online UPS: 5.5 h at RTU load (4.4 h with 20% derate) | ≥ 4.0 h minimum | **PASS** |
| Live telemetry at SOC | ISA §6.2; TCS-02 §5 | Confirmed live by L. Kovalchuk on 07/08/2025 (must be re-confirmed at PTO moment) | Valid points at SCADA at PTO issuance | **PASS** |
| Hold lists & WO payment ledger | Tariff §12.5; ISA §10 | Not on any hold/withdrawal log; no open balance in WO payment ledger | Clear of holds and payment defaults | **PASS** |

---

### Final Summary

- **Determination:** **CLEAR TO ISSUE Permission to Operate on 08/04/2025** for Corwyn Office Complex PV (`PXA-2023-0629`). Nothing on the DER Program Office record as of `07/14/2025` stands in the way, and no corrective actions are required from Corwyn Realty Partners prior to PTO (a non-blocking note flags that Contracts may request the $2M CGL Certificate of Insurance under `ISA §11.3` for the permanent file).
- **Operational Conditions at Issuance:** Confirm no hold from the four matters under separate review (SCADA/EMS Engineering, Distribution Protection Engineering, Interconnection Studies queue position, and DER Planning Group SIS), re-confirm live telemetry at the SCADA operator display at the moment written PTO is issued (`TCS-02 §5(c)`), keep the POI recloser open until written PTO issues (`ISA §6.1`), and observe initial parallel operation under active SCADA supervision (`ISA §6.3`; `DPS-07 §6.3`).