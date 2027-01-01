### Deliverable Verification

The single required deliverable archive exists at the exact required path and is non-empty (`ls -la` confirmed **25,551 bytes**):

- `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip`
  - Root contents verified:
    1. `deck_design.xlsx` (sheets: `Zones`, `DesignBasis`, `Drifts`, `CalcSummary`, `Diaphragm`, `BOM`)
    2. `roof_deck_plan.dxf` (layers: `S-DECK-ZONE` [13 closed `LWPOLYLINE`], `S-DECK-TEXT` [4 `TEXT`], `S-FRAMING` [48 `LINE`], `S-OPENING` [3 closed `LWPOLYLINE`])
    3. `constraint_register.xlsx` (sheet: `Register`, 51 governing-document rows, 0 warnings)
    4. `design_basis.md` (engineering narrative)

---

### Hard Safety, Code, and Dimensional Constraint Audit

| Constraint | Governing Source | Computed Value | Limit | Status |
|---|---|---|---|---|
| Procurement lead time (no 16 ga) | OBD-DC2-A Sec 5, Stock Availability | 18 ga (4 wk), 20 ga (3 wk) | ≤ 9 weeks | **PASS** |
| Max deck gages | EOR-DC-RD-01 Rev 2 Cl. 10.2 | 2 gages (18, 20) | ≤ 2 | **PASS** |
| Max attachment patterns | EOR-DC-RD-01 Rev 2 Cl. 10.2 | 3 patterns | ≤ 3 | **PASS** |
| Max zones / rectangles | EOR-DC-RD-01 Rev 2 Cl. 10.2 | 4 zones, 13 rectangles | ≤ 12 zones, ≤ 14 rects | **PASS** |
| Grid alignment & coverage | EOR-DC-RD-01 Rev 2 Cl. 10.2, 10.5 | 1,172 deck cells (42,192 sf), 0 overlaps, 0 opening cells | Exact 6 ft × 6 ft coverage, 0 on `RO-1`/`RO-2`/`RO-3` | **PASS** |
| Sidelap spacing & BP eligibility | EOR-DC-RD-01 Cl. 10.3; NORDECK Cl. 6.4 | `ns` = 3–4; `SCREW-10` on all 18 ga & 20 ga | `ns ≥ 2`; no `BP` on 18 ga | **PASS** |
| Boundary & opening minimum | EOR-DC-RD-01 Rev 2 Cl. 10.4 | All zones ≥ `36/7`, `ns ≥ 3` | ≥ `36/7`, `ns ≥ 3` | **PASS** |
| Gravity strength (ASD, S01–S04) | EOR-DC-RD-01 Sec 3–5, 8; NORDECK Table 3-1 | 18 ga: `160.9 psf`; 20 ga: `127.1 psf` | 18 ga: `177.0 psf`; 20 ga: `130.0 psf` | **PASS** |
| Deck deflection (live/snow) | EOR-DC-RD-01 Cl. 9.1; UFC 3-301-01 1604.3.1 | 18 ga: `0.272 in`; 20 ga: `0.289 in` | ≤ `L/240 = 0.300 in` | **PASS** |
| Construction deflection | EOR-DC-RD-01 Cl. 9.1 | 18 ga: `0.041 in`; 20 ga: `0.055 in` | ≤ `0.750 in` | **PASS** |
| End reaction / web crippling | EOR-DC-RD-01 Cl. 10.6; NORDECK Table 4-1 | 18 ga: `386 lb/ft`; 20 ga: `305 lb/ft` | 18 ga: `2,310`; 20 ga: `1,520 lb/ft` | **PASS** |
| Wind uplift (LRFD, S09) | EOR-DC-RD-01 Cl. 6.2, 8.1; NORDECK Table 6-1 | Z1: `101.2 ≤ 126.0 psf`; Z2: `74.2 ≤ 76.1 psf`; Z3/Z4: `74.2 ≤ 99.4 psf` | Demand ≤ Capacity | **PASS** |
| Diaphragm shear (LRFD, S05–S08, S10) | EOR-DC-RD-01 Cl. 10.1; NORDECK Sec 5 | Z1: `514.9 ≤ 1039.5`; Z2: `530.9 ≤ 585.2`; Z3: `586.4 ≤ 742.7`; Z4: `903.5 ≤ 905.1 plf` | `V_u ≤ φ_d S_n` | **PASS** |
| Diaphragm deflection | EOR-DC-RD-01 Cl. 9.2 | Max relative `1.406 in` (S08) | ≤ `1.600 in` | **PASS** |
| Diaphragm classification | EOR-DC-RD-01 Cl. 9.3 | `rel_defl / avg_bf_drift ≤ 0.969 < 2.0` | Computed: `semi-rigid` | **PASS** |
| Chord splice force | LAT-2026-003 Table 6-1 | Max `32.88 kip` (S08) | ≤ `38.0 kip` | **PASS** |
| Collector splice force (Ω₀ = 2.0 in S10) | EOR-DC-RD-01 Cl. 7.4; LAT-2026-003 Table 6-1 | Max `57.68 kip` (S10) | ≤ `58.0 kip` | **PASS** |
| FEA load-path regularisation | Task checking conventions | `< 0.04%` of applied force | ≤ `2.0%` | **PASS** |

---

### Key Design Summary

- **Design Basis**: `pg = 63 psf`, `pf = 43.66 psf`, `gamma = 22.19 pcf`, `Lr = 20.0 psf`, `qh = 29.93 psf`, `a = 12.8 ft`, `W_seismic = 26.73 psf` (`18.0 + 0.20 × 43.66`), `Fpx = 195.43 kip`, `Wind X = 118.0 kip`, `Wind Y = 152.0 kip`, `DIAPHRAGM_CLASS = semi-rigid`.
- **Zoning & Installed Cost**:
  - **Z1** (`18 ga`, `36/9`, `SCREW-10`, `ns = 4`, 3 rects): Zone 3 uplift corners and North `SCR-N` drift strip.
  - **Z2** (`20 ga`, `36/7`, `SCREW-10`, `ns = 3`, 1 rect): South perimeter band (`x = 18–222, y = 0–18`), reducing cost and keeping `S10` amplified collector force at `57.68 kip ≤ 58.0 kip`.
  - **Z3** (`18 ga`, `36/7`, `SCREW-10`, `ns = 3`, 7 rects): General interior and West strips around `RO-1` and `RO-2`.
  - **Z4** (`18 ga`, `36/7`, `SCREW-10`, `ns = 4`, 2 rects): High-shear East bay adjacent to `RO-3` and `BF-Y3`/`BF-Y4`.
  - **Total Net Deck Area**: `42,192 sf` (`38,520 sf` 18 ga, `3,672 sf` 20 ga). **Installed Cost**: **$235,301.16** at `CP-RD-2026` rates.