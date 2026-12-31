### Required Deliverable and Verification

The task requires one compressed submittal archive containing five exact files:

* **Archive path:** `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip`
  * Verified via `ls -la`: `-rw-r--r-- 1 root root 48071 Dec 31 10:46 output/submission.zip` (non-empty).
* **Archive entries (all 5 verified non-empty and parseable):**
  1. `lateral_schedule.xlsx` (23,363 bytes) — 9 worksheets (`DeckZones`, `ChordSchedule`, `Piers`, `ShearWalls`, `Diaphragm`, `Chords`, `Drift`, `Convergence`, `Cost`), exact template column headings, zero blank/TBD/N/A cells.
  2. `diaphragm_plan.dxf` (66,400 bytes) — 238 entities on the building grid in feet, all 7 required layers (`S-DIAP-SHEAR`, `S-DIAP-ZONE`, `S-WALL-REAC`, `S-CHRD`, `S-COLL`, `S-ANNO-TEXT`, `S-GRID`), both `TRANSVERSE` (W01) and `LONGITUDINAL` (W03) plan views, and explicit `ASD (0.6W)` statement.
  3. `constraint_register.xlsx` (8,775 bytes) — sheet `Register` with 54 rows citing only governing issued documents and exact clauses (zero superseded archive revisions or other-building studies).
  4. `calculations.pdf` (8,249 bytes) — 3 pages, 8.50 × 11.00 in portrait, stating `ASD (0.6W)` on its face and covering all 7 required sections (design basis/wind pressures, parapet cantilever transfer, DIAPH-MT VE-1 verification & mesh convergence, diaphragm reactions/shear wall loads, diaphragm shears/deck zones, chord/collector forces, panel connections/stability/cost).
  5. `design_basis.md` (4,807 bytes) — both required summary tables (`item | value | source` with all 9 exact item names, and `line | governing scenario`) plus prose documenting every resolved conflict between issued documents.

---

### Audit Against Hard Safety, Code, and Dimensional Constraints

| Constraint | Governing Source | Computed Value | Limit | Status |
| :--- | :--- | :--- | :--- | :--- |
| **DIAPH-MT 1.0 VE-1 Verification** | EOR-NDDC-A2-S01 §9.8 | 240 elems / 273 nodes; 185.2 plf; 2.57 k; 0.1669 in | Exact match to published VE-1 | **PASS** |
| **Mesh Convergence (L2 vs L3, W01 Line W)** | EOR-NDDC-A2-S01 §9.7 | 47.792 k vs 47.875 k (**0.174%**) | ≤ 5.0% | **PASS** |
| **Diaphragm Unit Shear (all 12 zones, all 12 scenarios)** | EOR-NDDC-A2-S01 §7.2; CDS-B36 Note 2 ($\Omega_d = 2.35$) | Max zone D/C ≤ 0.78 (all zones ≤ ASD cap: 417.0 / 842.6 plf) | D/C ≤ 1.00 | **PASS** |
| **Distinct Roof Deck Types** | OBD-NDDC-A2 §4.6 | **2** (`D22-36/4-2`, `D22-36/7-4`) | ≤ 4 types | **PASS** |
| **Zone Z22 Span Adjustment** | SJ-201 Note 2; CDS-B36 Note 4; EOR §7.3 | $G'_{\text{used}} = 1.15 \times 32.6 = 37.49\text{ k/in}$; capacity unchanged | 1.15× stiffness only | **PASS** |
| **Roof Diaphragm Relative Deflection (X & Y)** | OBD-NDDC-A2 §4.4; EOR-NDDC-A2-S01 §8.2 | Max X = **0.2803 in**, Max Y = **0.5047 in** | ≤ 0.55 in | **PASS** |
| **Precast Pier Drift** | EOR-NDDC-A2-S01 §8.3 | Max = **0.0529 in** | ≤ $h/400 = 0.8400\text{ in}$ | **PASS** |
| **Chord & Collector Tension / Compression** | EOR-NDDC-A2-S01 §10.2; KRS-CH Table 1 | Max conservative D/C = **0.444** | ≤ 1.00 | **PASS** |
| **Panel Base Shear Capacity (Type B1)** | EOR-NDDC-A2-S01 §5.7; KRS-CN §3.1 | Max panel demand `E201` = **13.97 k** (cap 14.00 k); all 63 panels ≤ 1.40 kip/ft | ≤ 1.40 kip/ft | **PASS** |
| **Deck-to-Panel Embeds (Type E1)** | KRS-CN §2.1, §2.3 | All 63 panels ≥ $\max(2, \lceil L/8 \rceil, \lceil V/4.20 \rceil)$ | 4.20 k/ea; ≤ 8 ft o.c.; ≥ 2/panel | **PASS** |
| **Panel Overturning Stability (0.6D + 0.6W)** | EOR-NDDC-A2-S01 §5.8; KRS-CN §4.2 | T1 tie-downs (88 kips at lever arm $L$) provided on all panels where $M_{ot} > M_{res}$ | $M_{res} \ge M_{ot}$ | **PASS** |
| **As-Built Geometry & Leg Cutoff** | EOR-NDDC-A2-S01 §5.3–5.4; SR-2026-118 §5.2 | Net roof area = 39,600 sf; 73 active piers; `S14` 1.5 ft leg neglected; `N108–N111` top = 36.0 ft | Exact as-built IFC & scan | **PASS** |
| **Total Installed Lateral Package Cost** | OBD-NDDC-A2 §4.7 | **$230,725.54** | ≤ $310,000.00 | **PASS** |

---

### Summary of Key Design Results

- **Wind Basis (ASD, `0.6W`):** $V = 115\text{ mph}$ (Risk Category III, Exposure C), $K_d = 0.85$, $K_{zt} = 1.19$, $K_e = 0.8671$ ($z_g = 3940.0\text{ ft}$), $q_h(28\text{ ft}) = 28.75\text{ psf}$, $q_p(31\text{ ft}) = 29.37\text{ psf}$, $q_p(36\text{ ft}) = 30.31\text{ psf}$.
- **Deck Zones:** `D22-36/4-2` in Z12, Z21, Z31 (10,800 sf); `D22-36/7-4` in Z11, Z13, Z22, Z23, Z32, Z33, Z41, Z42, Z43 (28,800 sf).
- **Chords & Collectors:** `PL10x3/4` on `C-E2` (40 ft); `PL3x3/8` on all other 11 chord and collector lines.
- **Total Installed Cost:** **$230,725.54** (Roof deck + Chords/collectors + E1 embeds + T1 tie-downs), well within the $310,000.00 cap.