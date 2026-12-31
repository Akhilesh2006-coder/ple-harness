### Required Deliverables (Verified via `ls -la`)
- **`/app/files/dc_model__hall_seed000_d000__mep_routing/output/solution.py`** (`24,254` bytes): Self-contained Python script using `ifcopenshell==0.8.4` and `numpy` only (no network, no PNG reads, deterministic, headless runtime < 1 s). Writes the IFC4 model to `sys.argv[1]` (default `output/model.ifc`).
- **`/app/files/dc_model__hall_seed000_d000__mep_routing/output/model.ifc`** (`258,639` bytes): Generated IFC4 coordinated 3D model (millimetre project units, 2D profile extrusions, prescribed spatial hierarchy `IfcProject` → `IfcSite` → `IfcBuilding` → `IfcBuildingStorey`, exact element classes, `Pset_DCM_*` property sets).
- **`/app/files/dc_model__hall_seed000_d000__mep_routing/output/reconciliation.json`** (`588` bytes, optional diagnostic side file): Numeric drawing-note reconciliation log.

---

### Full Constraint & Code Compliance Audit
| Constraint | Computed Value | Task / Code Limit | Result |
| :--- | :--- | :--- | :--- |
| **IFC4 Schema & EXPRESS Rules** (`express_rules=True`) | `0` errors | `0` errors | **PASS** |
| **Hard Clashes** (MEP vs. MEP & MEP vs. background, incl. 25.4 mm pipe insulation) | `0` overlaps > 2 mm | `0` overlaps > 2 mm | **PASS** |
| **Minimum Clear Headroom** (lowest overhead service bottom: Busway `PB-1`) | `2650.0 mm` | `≥ 2600.0 mm` | **PASS** |
| **Clearance Below Ceiling Sprinkler Deflectors** (`Z = 3750 mm` to Tray top `3220 mm`) | `530.0 mm` | `≥ 460.0 mm` | **PASS** |
| **Cable Tray – Busway Separation** (vertical clear gap `3120 - 2790 mm`) | `330.0 mm` | `≥ 300.0 mm` (≥ 1 axis) | **PASS** |
| **CHW Pipe in 1800 mm PDU Dedicated Space** (`Z = 1950..3750 mm` above PDU footprint) | `0` violations | `0` violations | **PASS** |
| **Wide-Run Sprinkler Rule** (max service width: Cable Tray `450 mm`) | `450.0 mm` | `≤ 1200.0 mm` (or heads below) | **PASS** |
| **Under-Containment Sprinklers** (below CAC roofs at `Z = 2400 mm`) | Installed at `Z = 2250 mm` | Required beneath CAC roofs | **PASS** |
| **Connectivity — Cable Tray (`CT-1`)** | `13/13` segments in 1 component | 1 connected network from entry | **PASS** |
| **Connectivity — Power Busway (`PB-1`)** | `13/13` segments in 1 component | 1 connected network from entry | **PASS** |
| **Connectivity — Chilled Water (`CHW-1`)** | `23/23` segments in 1 component | 1 connected network from entry | **PASS** |

### Key Model & Routing Summary
- **Background Fit-Out**: `27000 × 21000 mm` hall (`SOFFIT = +3900 mm`, `SLAB = -900 mm`, `35 mm` access floor), 4 full-height structural columns (`400 × 400 mm`), 128 cabinets across rows A–F (`600 × 1200 × 2000 mm`), 2 cold aisle containment roofs, CRAHs, 6 PDUs, and ceiling + under-containment sprinkler heads.
- **Overhead MEP Tiers**:
  - **Power Busway (`PB-1`, `160 × 140 mm`)**: `Z = 2720 mm` (bottom `2650 mm`, top `2790 mm`).
  - **Chilled Water Pipe (`CHW-1`, `OD 114.3 mm + 25.4 mm` insulation = `165.1 mm`)**: `Z = 2900 mm` (bottom `2817.45 mm`, top `2982.55 mm`), serving all 6 rack rows plus East, West, and South perimeter CRAHs while routing clear of all PDU footprints.
  - **Telecom Cable Tray (`CT-1`, `450 × 100 mm`)**: `Z = 3170 mm` (bottom `3120 mm`, top `3220 mm`).