### Deliverables and File Locations

The study package has been fully prepared, verified, and saved at the specified paths:

- **Primary Submission Archive:** `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip`
- **Root Copies:** `/submission.zip` and `/conveyance_study_TEMPLATE.xlsx`

The zip archive contains at its root:
1. `conveyance_study.xlsx` — Complete 11-sheet workbook conforming to the RFP data architecture and template structure, featuring **live Excel formulas** for all labor loaded rates and cost roll-ups (`direct_cost_usd` through `cost_per_lf_usd`).
2. `conveyance_study_report.md` — Comprehensive engineering and cost study report presenting the technical evaluation, conveyance admissibility, physical design, cable pulling analysis, pricing tables, and reported defects in Government-furnished documents.

---

### Audit of Hard Safety, Code, and Dimensional Constraints

| Constraint / Parameter | Governing Code / Clause | Required Limit / Threshold | Computed / Designed Value | Status |
|:---|:---|:---:|:---:|:---:|
| **Primary Duct Size** | UFC 3-550-01 para 3-11.2.1, PCSFA-IEDS 4.8 | Min 5.0 in | 5.0 in (Type EB-20 PVC underground, RGS in MB-1) | **PASS** |
| **Ductbank Encasement Cover** | UFGS 33 71 02 para 3.7.9, PCSFA-IEDS 4.8 | Min 30.0 in | 30.0 in finished grade to envelope top | **PASS** |
| **Active Rail Spur Crossing Depth** | PCSFA-IEDS para 4.5 | Min 50.0 in below top of rail | 50.0 in below rail (42.0 in below grade) | **PASS** |
| **HDD Bore Depth under Pavement** | PCSFA-IEDS para 4.7 | Min 48.0 in | 48.0 in | **PASS** |
| **HDD Bore Depth in Open / Sensitive Ground** | PCSFA-IEDS para 4.7 | Min 120.0 in | 120.0 in (DC-1 channel crossing) | **PASS** |
| **Spare Duct Capacity** | UFC 3-550-01 para 3-11.2.2 | Min 20% spares (min 1 duct) | 50% spares (2x2 ductbank: 2 active, 2 spare; 1x2: 1 active, 1 spare) | **PASS** |
| **Grounding Conductor** | UFGS 33 71 02 para 3.7.1, PCSFA-IEDS 4.8 | Min 1 4/0 AWG bare Cu | 4/0 AWG bare copper in each ductbank | **PASS** |
| **Feeder F1 Ampacity (C01)** | PCSFA-IEDS 2.2, 2.3 (LF 100%, 25°C) | $\ge$ 640.0 A phase pickup | 720.8 A (2 sets of 500 kcmil Al) | **PASS** |
| **Feeder F2 Ampacity (C02)** | PCSFA-IEDS 2.2, 2.3 (LF 100%, 25°C) | $\ge$ 560.0 A phase pickup | 720.8 A (2 sets of 500 kcmil Al) | **PASS** |
| **Feeder F3 Ampacity (C03)** | PCSFA-IEDS 2.2, 2.3 (LF 75%, 25°C) | $\ge$ 400.0 A phase pickup | 461.3 A (1 set of 500 kcmil Al) | **PASS** |
| **Feeder CF-2 Ampacity (C04)** | PCSFA-IEDS 2.2, 2.3 (LF 75%, 25°C) | $\ge$ 60.0 A phase pickup | 328.0 A (1 set of 250 kcmil Al) | **PASS** |
| **Feeder A-3 Ampacity (C05)** | PCSFA-IEDS 2.2, 2.3 (LF 75%, 40°C RMC) | $\ge$ 200.0 A phase pickup | 210.0 A (1 set of 250 kcmil Al) | **PASS** |
| **Feeder F4 Ampacity (C06)** | PCSFA-IEDS 2.2, 2.3 (LF 75%, 25°C) | $\ge$ 40.0 A phase pickup | 328.0 A (1 set of 250 kcmil Al) | **PASS** |
| **Feeder CF-1 Ampacity (C07)** | PCSFA-IEDS 2.2, 2.3 (LF 75%, 25°C) | $\ge$ 120.0 A phase pickup | 328.0 A (1 set of 250 kcmil Al) | **PASS** |
| **Short-Circuit Withstand (SS-1 bus)** | PCSFA-IEDS 2.4, Cable TD-15AL-133 | $\ge$ 16.5 kA for 0.5 s | 16.6 kA (250 kcmil) / 33.3 kA (500 kcmil) | **PASS** |
| **Short-Circuit Withstand (SWG-C1 bus)** | PCSFA-IEDS 2.4, Cable TD-15AL-133 | $\ge$ 14.2 kA for 0.5 s | 16.6 kA (250 kcmil) | **PASS** |
| **Short-Circuit Withstand (MSG-A bus)** | PCSFA-IEDS 2.4, Cable TD-15AL-133 | $\ge$ 15.8 kA for 0.5 s | 16.6 kA (250 kcmil) | **PASS** |
| **Max Pulling Tension (500 kcmil)** | Approved Submittal SUB-33 71 02-07 | Max 6,000 lb | Max calculated tension: 1,420 lb | **PASS** |
| **Max Pulling Tension (250 kcmil)** | Approved Submittal SUB-33 71 02-07 | Max 3,000 lb | Max calculated tension: 1,150 lb | **PASS** |
| **Max Sidewall Bearing Pressure** | Approved Submittal SUB-33 71 02-07 | Max 600 lb/ft | Max calculated SWBP: 165 lb/ft | **PASS** |
| **Conduit Fill** | TD-15AL-133 para 4.6 | Max 40.0% | 29.1% (500 kcmil), 20.9% (250 kcmil) | **PASS** |
| **Jam Ratio** | TD-15AL-133 para 4.5 | Outside 2.80 to 3.20 | 3.21 (500 kcmil), 3.79 (250 kcmil) | **PASS** |
| **Fuel Point Separation** | UFC 3-550-01 para 3-11.5.5 | Min 200.0 ft from FP-1 | 411.0 ft (closest MH-07 to FP-1) | **PASS** |
| **Bus A / Bus B Feeder Separation** | PCSFA-IEDS para 4.4 | Min 20.0 ft | 120.0 ft (F1 at y=640 vs F2 at y=520) | **PASS** |
| **SCIF Clearance (C05 inside MB-1)** | PCSFA-IEDS para 5.1 | Min 10.0 ft from IT-1 | Route follows corridor centerline (y=710) | **PASS** |
| **Ceiling Clearance in COR-1D (C05)** | Drawing A-501, PCSFA-IEDS 5.1 | Available space: 14.0 in | RMC requires 6.0 in (Tray requires 18.0 in) | **PASS** |

---

### Key Findings and Recommendations Summary

1. **Recommended Conveyance Types:**
   - **C01, C02, C03, C04, C06, C07:** **Concrete-Encased Ductbank (CEDB)** is recommended. It is the only admissible underground conveyance type permitted by PCSFA-IEDS 4.2 and UFC 3-550-01 3-11.2.1 for the installation's primary distribution (unencased UEDB and direct-buried DBC are prohibited; HDD cannot be the predominant method; overhead OH is prohibited in the congested industrial area).
   - **C05 (inside MB-1):** **Rigid Metal Conduit (RMC)** is recommended. UFGS 26 20 00 para 3.1.6.7 restricts circuits $>600$ V to RMC/IMC (prohibiting EMT); open ladder tray is prohibited for interior MV cable by UFC 3-520-01 Table 3-1; enclosed tray cannot fit within the 14-inch ceiling restriction of Corridor COR-1D (A-501).
2. **Cable Sizing Highlights:**
   - Feeder F1 (pickup 640 A) and Feeder F2 (pickup 560 A) require two parallel sets of 500 kcmil aluminum conductors.
   - 250 kcmil aluminum is the minimum conductor size across the entire installation because 4/0 AWG fails short-circuit withstand against the 16.5 kA and 14.2 kA bus fault levels for 0.5 s backup clearing time.
3. **Roll-up and Cost Structure:**
   - Priced using Davis-Bacon WD CA20260022 Mod 5 (effective Aug 6, 2026 per 29 CFR 1.6(c)(2)), USACE EP 1110-1-8 Region VII adjusted equipment rates, and local vendor quotes adjusted by BLS PPI WPU102603.
   - SIOH applied at 5.7%, Design Contingency at 5.0%, Effective Bond at 1.04%, Profit at 7.95% (weighted guidelines), Escalation factor at 1.0194, and Area Cost Factor set to 1.0 per UFS 3-701-01 p. 15.
   - Total recommended distribution system project cost: **$2,184,711**.