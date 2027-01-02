### Required Deliverables & File Verification
All deliverables exist at their exact required paths and are non-empty (verified via `ls -la`):
- **`output/solution.py`** (`22,777` bytes): Self-contained, deterministic Python script using `ifcopenshell==0.8.4` and `numpy` only; writes IFC4 to `sys.argv[1]` (default `output/model.ifc`), runtime ~2.8 s, no network, no runtime PNG reads.
- **`output/model.ifc`** (`251,146` bytes): Coordinated IFC4 model with millimetre project units, metre placement-matrix translations, 2D profile definitions, unique `IfcShapeRepresentation` per element, and `Pset_DCM_*` property sets.
- **`output/reconciliation.json`** (`819` bytes, optional diagnostic log): Extracted drawing dimensions, clearances, and tier elevations.

---

### Constraint & Code Compliance Audit
| Constraint | Computed Value | Limit / Requirement | Status |
|---|---|---|---|
| **IFC4 schema & EXPRESS rules** (`express_rules=True`) | **0 errors** | 0 errors | **PASS** |
| **Hard clashes (> 2 mm)** across all 279 elements | **0 clashes** | 0 clashes | **PASS** |
| **Overhead min headroom** (ANSI/TIA-942) | **2950.0 mm** (Busway bottom) | ≥ 2600.0 mm | **PASS** |
| **Ceiling sprinkler standoff** (NFPA 13 / F-101) | **477.6 mm** (deflector 3574.6 − top 3097.0) | ≥ 460.0 mm | **PASS** |
| **Tray–Busway separation** (ANSI/TIA-942 7.3.1) | **3023.0 mm** (vertical Z gap) | ≥ 300.0 mm on ≥ 1 axis | **PASS** |
| **Under-floor tray clearance** below `-35 mm` panel | **38.0 mm** (`-73.0 mm` top) | ≥ 20.0 mm | **PASS** |
| **CHW in PDU 1800 mm dedicated space** (NFPA 70 110.26(E)) | **0 segments** (CHW at `Z = -465.85 mm`) | 0 segments | **PASS** |
| **CHW insulation included in geometry** (ASHRAE 90.1 / M-101) | **168.3 mm OD** (ASTM C585 jacket) | 168.3 mm OD | **PASS** |
| **CHW reach to every CRAH** (18 in-row + 4 perimeter) | **716.0 mm max** | ≤ 2500.0 mm | **PASS** |
| **Row coverage (Rows A–F)** — Busway / Tray / CHW | **100.0% / 100.0% / 100.0%** | ≥ 80.0% within 2500 mm | **PASS** |
| **Network connectivity & entry reach** (`X=0, Y=9900`) | **8/8 BW, 8/8 CT, 9/9 CHW** (0.0 mm to entry) | 1 component per service | **PASS** |
| **Runtime limit** | **2.81 s** | ≤ 300 s | **PASS** |

---

### Summary of Key Results
- **Hall Fit-Out (279 geometric elements)**: 128 racks (`IfcFurniture`/`USERDEFINED`/`"Rack"` across Rows A–F with exact C1/N1 bay sequences and North/South facing rotations), 6 full-height structural columns (600×600 mm, `0..3600 mm`), 22 CRAHs (18 in-row + 4 perimeter), 6 PDUs, access floor slab (`-35..0 mm`), cold-aisle containment (`CAC-BC`, `CAC-DE` roof panels + end doors), and 79 sprinkler heads (63 ceiling + 16 in-aisle).
- **MEP Tiers**:
  - **Power Busway (`BW-1`, 128×147 mm)**: Overhead at centreline `Z = +3023.5 mm` (`+2950..+3097 mm`).
  - **Telecom Cable Tray (`CT-1`, 683×127 mm)**: Under-floor plenum at centreline `Z = -136.5 mm` (`-200..-73 mm`).
  - **Chilled Water Pipe (`CHW-1`, 168.3 mm insulated OD)**: Under-floor plenum at centreline `Z = -465.85 mm` (`-550..-381.7 mm`), serving all 6 rack rows (Rows C & F offset 800 mm south to clear columns) plus a south perimeter gallery header at `Y = 1200 mm` serving `CRAH-01..04`.