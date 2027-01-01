### Deliverable Verification
The required deliverable exists and is non-empty at the exact path specified:
- `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip` (13,652 bytes compressed; 7 files, 50,051 bytes uncompressed):
  1. `flush_plan.csv` (11,404 bytes, 52 rows)
  2. `chemistry_plan.csv` (3,958 bytes, 40 rows)
  3. `acceptance_matrix.csv` (7,573 bytes, 80 rows)
  4. `schedule.csv` (3,753 bytes, 55 rows)
  5. `resources.json` (6,492 bytes)
  6. `constraint_register.csv` (8,335 bytes, 44 rows)
  7. `MOP.md` (8,536 bytes)

---

### Hard Constraint Audit
| Constraint | Governing Basis | Computed Value | Limit | Status |
|---|---|---|---|---|
| Hydrostatic test pressure & hold | 23 21 16 cl.3.3; 01 91 13 cl.1.3 | 127.5 psig, 120 min (C3, C5, C6, C7); C1, C2, C4, C8 not retested | $\ge 125$ psig, $\le 150$ psig, $\ge 120$ min | **PASS** |
| Minimum flushing velocity | 23 25 16 cl.3.3; UFC 3-230-13 5-3.7 | C1: 3.282, C2: 4.002, C3: 4.003, C4: 4.009, C5: 4.007, C6: 4.009, C7: 3.287, C8: 3.298 ft/s | $\ge 4.0$ ft/s (C2–C6); $\ge 3.28$ ft/s (C1, C7, C8) | **PASS** |
| Skid head vs. required head | 23 25 16 cl.3.2; VD-01/VD-02 | C1: 88.31/119.52; C2: 48.82/185.68; C3: 56.71/176.30; C4: 99.15/154.05; C5: 130.17/134.70; C6: 102.23/154.05; C7: 107.28/163.35; C8: 67.41/175.83 ft w.c. | $h_{\text{req}} \le h_{\text{avail}}$ and $Q_{\text{skid}} \le Q_{\max}$ | **PASS** |
| Temporary power at tie-in | SW-04; E-701 | C1–C2: 75/150 kW; C3: 75/95 kW; C4–C6: 30/90 kW; C7: 30/45 kW; C8: 30/120 kW | Connected kW $\le$ panel limit | **PASS** |
| Chemical cleaning contact & dispersant | 23 25 16 cl.3.4; UFC 5-7.3.2.2, 5-3.7 | 24.0 h occupied contact; `PD-45` at 4.0 ppm active polymer on $V_s$; `CL-100` (C1–C5, C7), `CL-210` (C6, C8) | $\ge 24$ h; 4–5 ppm polymer | **PASS** |
| Rinse conductivity endpoint | 23 25 16 cl.3.6; UFC 5-7.3.2.2 e | $C_n \in [652.2, 669.2]\ \mu\text{S/cm}$ ($n_r = 6$ for C1–C3, C8; $n_r = 8$ for C4–C7) | $\le 676.5\ \mu\text{S/cm}$ ($615 \times 1.10$) | **PASS** |
| Treatment programme & passivation | 23 25 16 cl.3.5; UFC 6-2.2.5, Table 5-14/5-15 | Polysilicate-Azole (`PS-330` 40 ppm $\text{SiO}_2$ passivate, 14 d / 336 h hold, 80 ppm maintain; `TA-90` 10 ppm TTA on C4–C7); pH $\le 8.5$ on Al/Galv | Cl+SO$_4$ = 860 > 800 ppm disqualifies nitrite; 14–21 d hold | **PASS** |
| Sanitary sewer cap & local limits | SW-03 Rev B; 40 CFR 403; RFI-031 | Sewer = 496,284.1 gal; Cu/Zn-bearing spent cleaner (26,466.3 gal, C4–C8) hauled; pH 6.0–9.0; T = 68 °F | $\le 500,000$ gal sewer; Cu $\le 1.0$, Zn $\le 1.0$, Mo $\le 0.5$ mg/L; T $\le 104$ °F | **PASS** |
| Daily water draw & utility works | SW-01; SI-04 | Max daily draw within metered + 30,000 gal/day trucked limit (3,279.6 gal trucked total; 0 gal on Day 6) | $\le 62,000$ metered (31k Days 2–3, 0 Day 6) + $\le 30,000$ trucked | **PASS** |
| Fleet, crew, delivery & milestones | SW-01; SI-05; CX-01; 01 91 13 cl.1.7 | 0 skid/crew overlaps; `FS-1200-A` $\ge 48$ h; TM-1: 4.0 h, TM-2: 384.25 h, TM-3: 723.0 h, TM-4: 723.75 h | $\le 2$ crews; TM-1 $\le 144$ h, TM-2 $\le 528$ h, TM-3 $\le 1056$ h, TM-4 $\le 1128$ h | **PASS** |
| Water balance & schema integrity | 23 25 16 cl.3.9; Task schema | Draw 607,259.2 gal vs. Effluent + $\sum V_s$ = 607,259.1 gal ($\Delta = 0.1$ gal); 0 placeholders; 0 banned docs in register | Exact balance; 0 fatal placeholders; 0 superseded docs in register | **PASS** |

---

### Final Summary
- **Deliverable:** `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip`
- **Total Programme Cost:** **$65,885.02** (Skids: $15,930.00 | Crews: $30,340.00 | Water: $3,809.61 | Effluent: $9,111.41 | Chemicals: $6,694.00)
- **Key Engineering Outcomes:** Unified Polysilicate-Azole treatment (`PS-330` + `TA-90` on C4–C7) with `RETAIN_AND_TOP_UP` turnover, 7-link rinse cascade (`C1 -> C5 -> C3 -> C4 -> C8 -> C2 -> C6 -> C7`) keeping sewer discharge at 496,284.1 gal (0.74% margin under the 500,000 gal `SW-03 Rev B` cap), and full completion at hour 723.75 (Day 30.2) ahead of contractual turnover TM-4 (Day 47).