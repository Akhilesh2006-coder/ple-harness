### Required Deliverable & Verification
- **Deliverable:** `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip` (verified via `ls -la`: `13,679 bytes`, containing all 7 required files: `flush_plan.csv`, `chemistry_plan.csv`, `acceptance_matrix.csv`, `schedule.csv`, `resources.json`, `constraint_register.csv`, and `MOP.md`).

### Hard Constraint Audit
| # | Hard Constraint (Authority) | Computed / Achieved Value | Limit | Status |
|---|---|---|---|---|
| 1 | Minimum flushing velocity (`23 25 16 cl. 3.3`, `UFC 3-230-13 cl. 5-3.7`) | C1, C7, C8 `>= 3.28 ft/s`; C2–C6 `>= 4.00 ft/s` | `3.28 ft/s` (general) / `4.0 ft/s` (PHE & cold-plate) | **PASS** |
| 2 | Pump head & curve range (`23 25 16 cl. 3.2`, `VD-01/VD-02`) | All 8 circuits `H_req <= H_avail`, `Q <= Q_max`; tightest margin `0.0336` (C5: `130.2 / 134.7 ft`) | `H_req <= H_avail`, within curve | **PASS** |
| 3 | Non-bypassed equipment dP (`M-602`, `23 25 16 cl. 3.4`) | `ST-601` (C8) `9.63 ft w.c.` at `152 gpm`; `PMP-101`/`BT-101` `0 ft` | `<= 25 ft w.c.` (`ST-601`) | **PASS** |
| 4 | Temporary power (`SW-04`, `E-701 Rev B`) | MER-1 `75/150 kW`, MER-2 `75/95 kW`, L3-N/S/W `30/90 kW`, ROOF `30/45 kW`, YARD `30/120 kW` | Panel kW limits | **PASS** |
| 5 | Hydrostatic testing (`01 91 13 cl. 1.3`, `23 21 16 cl. 3.3`, `CX-02`) | C3, C5, C6, C7 tested at `127.5 psig` for `120 min` (C1, C2, C4, C8 accepted on file and not retested) | `>= 127.5 psig`, `>= 120 min`, no retest of accepted circuits | **PASS** |
| 6 | Water treatment & metallurgy (`UFC 3-230-13 cl. 6-2.2`, `SW-02`, `VD-04`) | `Cl+SO4 = 860 mg/L > 800` → `NB-700` rejected; `MO-500` on C1–C5, C7; `PS-330` + `CL-210` on C6 (Al) & C8 (Galv); `TA-90` on Cu circuits (C4–C7) | No Nitrite; pH `7.5–8.5` for Al/Galv; `7.5–7.9` intersection with TTA | **PASS** |
| 7 | Rinse acceptance (`23 25 16 cl. 3.6`, `UFC 3-230-13 cl. 5-7.3.2.2 e`) | C1–C3, C8: `6` disp (`652.2–663.1 uS/cm`); C4–C7: `8` disp (`656.9–669.2 uS/cm`) | `<= 676.5 uS/cm` (`615 + 10%`), pH `7.5–7.9` | **PASS** |
| 8 | Sewer discharge cap (`SW-03 Rev B`) | `496,284.1 gal` (via 7 rinse cascades `C1→C5→C3→C4→C8→C2→C6→C7`) | `<= 500,000 gal` (margin `0.0074`) | **PASS** |
| 9 | Local effluent metal limits (`SW-03 Rev B`, `VD-06 Note 3`, `RFI-031`) | Spent cleaner from C4–C7 (`Cu > 1.0 mg/L`) & C8 (`Zn = 5.5 > 2.0 mg/L`) routed `HAUL` (`26,466.3 gal`); `RETAIN_AND_TOP_UP` avoids Mo discharge (`> 0.5 mg/L`) | `Cu <= 1.0`, `Zn <= 2.0`, `Mo <= 0.5 mg/L` | **PASS** |
| 10 | Daily water limit (`SW-01`, `SI-04`) | Max daily draw `72,372.6 gal` (Days 7–8); Day 6 draw `0 gal` | `<= 92,000 gal/d` (Days 2–3 `<= 61k`, Day 6 `<= 30k`) | **PASS** |
| 11 | Skid delivery & fleet (`SI-05`, `SW-01 cl. 3`) | `FS-1200-A` first used at `96.0 h`; max 2 crews; zero skid/crew overlaps | `FS-1200-A >= 48.0 h`; `<= 2` crews | **PASS** |
| 12 | Contractual milestones (`CX-01 Rev B`) | TM-1 `8.0 h`, TM-2 `384.0 h`, TM-3 `722.6 h`, TM-4 `728.5 h` | TM-1 `<= 144`, TM-2 `<= 528`, TM-3 `<= 1056`, TM-4 `<= 1128 h` | **PASS** |
| 13 | Schema, placeholders, register & MOP (`23 25 16 cl. 1.6`) | Zero placeholders; 42 register rows citing only current adopted docs; 8 `GOVERNING CONSTRAINT` lines in `MOP.md` | Strict contract compliance | **PASS** |

### Final Summary
- **Deliverable:** `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip`
- **Total Programme Cost:** **$59,316.19** (`$15,140.00` skid rental, `$25,420.00` crews, `$4,185.46` water, `$6,530.74` sewer & haul-off effluent, `$8,040.00` chemicals).
- **Water & Effluent Balance:** Total draw `607,259.4 gal` (`576,344.1 gal` metered + `30,915.3 gal` trucked) = `496,284.1 gal` sewer + `26,466.3 gal` haul-off + `84,509.0 gal` standing system volume.
- **Schedule:** All 8 circuits hydrostatically verified, flushed, chemically cleaned, cascaded/rinsed, passivated (14-day hold), and turned over via `RETAIN_AND_TOP_UP` by hour `728.50` (Day 30.4), well ahead of `TM-4` (Day 47 / hour `1128`).