### Deliverable Verification

The task requires a single zip archive at the exact path:
- `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip` — **Verified present and non-empty** (`6,792 bytes`)

Containing all 5 required files:
1. `takeoff.csv` (`1,010 bytes`)
2. `locations.csv` (`2,365 bytes`)
3. `bom.csv` (`8,902 bytes`)
4. `register.csv` (`3,354 bytes`)
5. `basis.md` (`4,145 bytes`)

---

### Audit Against Hard Safety, Code, and Takeoff Constraints

| Clause | Hard Constraint | Computed Value / Implementation | Limit / Requirement | Status |
|---|---|---|---|---|
| **E-01** | Exact device quantities from drawing set (C1–C9) | 244 total devices across 15 active marks | Exact integer count per mark | **PASS** |
| **E-02** | Every active type mark in `takeoff.csv` | All 15 active marks present (`R1`–`R7`, `J1`, `P1`, `F1`–`F5`, `D1`) | 100% of active marks | **PASS** |
| **E-03** | Unused legend entries carry 0 or are omitted (C4) | `R8 = 0`, `F6 = 0` | 0 or absent | **PASS** |
| **E-04** | Unresolved symbols carry no quantity (C3) | 0 quantity carried; hollow triangles on `E-233` listed in `basis.md` | 0 quantity | **PASS** |
| **E-05** | Match-line devices counted once (C1) | Match-line overlaps across `E-201`–`E-204` counted once | Counted once | **PASS** |
| **E-06** | Keyed-note devices included (C5) | `<1>`: 8 `F1`; `<2>`: 28 `R5` (4 perimeter + 24 in-row CRAHs); `<3>`: 6 `R7` (6 PDUs); `<4>`: 4 `F1` (4 exit doors) | All keyed-note devices quantified | **PASS** |
| **E-07** | Latest issue governs (C6) | `ADD-02` (2026-08-07) postdates Rev 2 sheets (2026-07-27): deleted 2 `R1` and added 2 `R2` in `E-201` bay `A1` | ADD-02 applied | **PASS** |
| **E-08** | Enlarged-plan devices counted (C7) | `E-231`, `E-232`, `E-233` counted for Electrical/Entry and PDU Gallery | All enlarged plans counted | **PASS** |
| **E-11** | Exact condition assignment (C8) | E-002 precedence (`EMERGENCY`, `IG`, `CEILING`, `ACCESS-FLOOR`, `D1`→`CEILING`), then `A-102` `DAMP`, then nearest wall (`P1`→`DRY-STUD`, `P2`→`DRY-MASONRY`, `P3`→`RATED-2HR`) | Every device conditioned | **PASS** |
| **E-12** | Permitted catalogue assembly per `(type_mark, condition)` | All assemblies use listed catalogue items matching spec sections 26 05 33, 26 20 00, 28 31 76, 07 84 00 | Spec-permitted assemblies | **PASS** |
| **E-13** | Damp/wet-location GFCI + while-in-use hood | `DEV-GFCI-20` carried for all `DAMP` receptacles; absence of while-in-use hood in catalogue explicitly documented in `basis.md` with no line carried | Wet-location GFCI + basis note | **PASS** |
| **E-14** | Fire-rated box intumescent pad & 300 mm separation | `ACC-FIRESTOP-PAD` (39 req / 50 bought) on all `RATED-2HR` boxes; 300 mm (12 in) opposite-face separation stated in `basis.md` and `register.csv` | Pad on every rated box + ≥300 mm sep | **PASS** |
| **E-18** | Purchase quantity ≥ 1.05 × required quantity (5% spare) | Verified across all 18 catalogue items (e.g., `BOX-4SQ-15`: req 184, 1.05× = 193.20, buy 200; `DEV-DUP-20`: req 87, 1.05× = 91.35, buy 100) | `buy_qty ≥ 1.05 × req_qty` | **PASS** |
| **E-20** | Unit price from required-quantity band | All 18 catalogue items priced at their exact `price_list_2026Q2.md` band for `req_qty` before spare/carton rounding | Exact band rate | **PASS** |

All soft constraints (`E-04b`, `E-09`, `E-10`, `E-15` 460 mm AFF mounting height, `E-16` IG conductor, `E-17` separate emergency box, `E-19` whole cartons, `E-21` extended price & basket total match, `E-22` complete `basis.md`) are also verified **PASS**.

---

### Final Summary of Key Results

- **Deliverable Path**: `/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip`
- **Device Takeoff (`takeoff.csv`)**: `R1`: 56, `R2`: 6, `R3`: 7, `R4`: 6, `R5`: 32, `R6`: 4, `R7`: 8, `R8`: 0, `J1`: 50, `P1`: 6, `F1`: 12, `F2`: 4, `F3`: 3, `F4`: 9, `F5`: 14, `F6`: 0, `D1`: 27 (**244 total devices**).
- **Basket Total (`bom.csv` attribution rows)**: **$16,798.05**
- **Governing Issue**: Addendum No. 02 (2026-08-07) governing over Rev 2 drawings (2026-07-27).
- **Unresolved Symbols**: Hollow equilateral triangles on `E-233` (PDU Gallery enlarged plans 4 of 7 and 5 of 7, grid bays `B4`/`C4`), excluded from quantities and documented in `basis.md`.