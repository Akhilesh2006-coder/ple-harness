### Deliverable Verification

- **Required deliverable:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`
- **File check (`ls -la`):** `-rw-r--r-- 1 gemini gemini 47826 Dec 31 07:08 /filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx` — **EXISTS, NON-EMPTY (47,826 bytes), valid `.docx`**.

---

### Audit Against Hard Safety, Code, and Dimensional Constraints

| Constraint / Requirement | Governing Clause / Source | Computed / Specified Value | Limit / Requirement | Status |
|---|---|---|---|---|
| **Document date & format** | Task statement | `10/10/2025`, Word `.docx` on firm letterhead with reviewer/stamp block & stamp boundary language | Dated `10/10/2025`, letterhead, reviewer/stamp block, stamp boundary language | **PASS** |
| **No steady-state substitution** | `CFDME_Modeling_Standards_Fire_rev4` §§3.6, 4 | Attempt 4 steady-solve **rejected**; transient `fireFoam` LES authorized | Steady RANS/SIMPLE forbidden for fire cases in scope | **PASS** |
| **Adaptive time-stepping** | `CFDME_Modeling_Standards_Fire_rev4` §4 | `adjustTimeStep yes` | Mandatory `adjustTimeStep yes` | **PASS** |
| **Courant number ceiling (`maxCo`)** | `CFDME_Modeling_Standards_Fire_rev4` §4 | `maxCo 0.9` | Mandatory `maxCo 0.9` | **PASS** |
| **Time-step ceiling (`maxDeltaT`)** | `CFDME_Modeling_Standards_Fire_rev4` §4; `fireFoam_transient_controlDict.txt` | `maxDeltaT 0.01 s` | Reference dictionary ceiling `0.01 s` | **PASS** |
| **Write control mode** | `CFDME_Modeling_Standards_Fire_rev4` §4 | `writeControl adjustableRunTime` | Mandatory `adjustableRunTime` | **PASS** |
| **Write interval (`writeInterval`)** | `CFDME_Modeling_Standards_Fire_rev4` §4; task formatting | `0.0461 s` (`25.05` samples/period at `T = 1.1547 s`; 4 decimals) | Largest interval with `>= 25` samples/period; 4 decimals | **PASS** |
| **Minimum simulated end time (`endTime`)** | `CFDME_Modeling_Standards_Fire_rev4` §4; SOW §3.1; task formatting | `31.09 s` (`8.00 s` startup + `23.09 s` = 20 full puffing cycles; 2 decimals) | `>= 20` puffing cycles after initial transient clears; 2 decimals | **PASS** |
| **LES turbulence closure** | `CFDME_Modeling_Standards_Fire_rev4` §5 | WALE (preferred for thermally loaded walls) or Dynamic Smagorinsky (`2·dx` test filter) | RAS `kEpsilon` forbidden; LES WALE or Dynamic Smagorinsky required | **PASS** |
| **Combustion & Radiation** | `CFDME_Modeling_Standards_Fire_rev4` §§3.3, 3.4, App. A | Finite-rate EDC (coupled every step); `fvDOM` with 2 bands split at `2.5 µm` & S4-equivalent quadrature | EDC + `fvDOM` per Appendix A reference table | **PASS** |
| **Multi-region CHT & solid properties** | `CFDME_Modeling_Standards_Fire_rev4` §§3.5, 6, App. A | 4-region CHT (`outerLeaf`, `cavity`, `innerLeaf`, discrete `ties`) with `chtMultiRegion*` BCs, Appendix A properties/emissivities, `>= 4×` tie-interface refinement | Mandatory multi-region CHT for double-wythe cavity-wall assemblies with metallic ties | **PASS** |
| **Plume resolution (`D*/dx`)** | `CFDME_QA_Verification_Standard_rev3` §5.1 | `7.52` (`D* = 3.76 m`, `dx = 0.5 m`) | Band `[5, 10]` (fluid-only study; production CHT gaps explicitly noted) | **PASS** |
| **Pope resolved-TKE fraction** | `CFDME_QA_Verification_Standard_rev3` §5.2 | `84%` on fluid-only fine grid; post-solve confirmation required on production mesh | `>= 80%` | **PASS** |
| **SI units & decimal precision** | Task statement | SI units on every value; simulated time to 2 decimals (`31.09 s`, `8.00 s`, `23.09 s`, `40.00 s`); wall clock in `h m` (`4 h 28 m`, `26 h 49 m`, `6 h 41 m`, `5 h 45 m`); `f`/`T` to 2 decimals (`0.87 Hz`, `1.15 s`); `writeInterval` to 4 decimals (`0.0461 s`) | Exact formatting compliance throughout | **PASS** |

---

### Final Summary

- **Deliverable:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx` (dated `10/10/2025`, firm letterhead, Gordon Selby, PE AZ #48213 seal & stamp boundary language *"CFD thermal analysis only. Fire-resistance rating certified separately by others."*, and Marguerite Falk, PE AZ #42798 reviewer concurrence).
- **Attempt 3 Diagnosis:** The residual plateau is the physical buoyant-plume puffing instability, not numerical stalling. Cetegen–Ahmed predicts **`f = 0.87 Hz`** / **`T = 1.15 s`** (`0.8660 Hz` / `1.1547 s`); Attempt 3 observed **`T = 1.15 s`** / **`f = 0.87 Hz`** (**`0.41%`** difference). No steady solution exists; Attempt 4 is **rejected**.
- **Authorized Transient LES Setup:** `fireFoam` transient LES (WALE or Dynamic Smagorinsky), 4-region CHT, finite-rate EDC, 2-band `fvDOM` (`2.5 µm` split), and `system/controlDict` with `startFrom latestTime`, `endTime 31.09 s`, `deltaT 0.001 s`, `adjustTimeStep yes`, `maxCo 0.9`, `maxDeltaT 0.01 s`, `writeControl adjustableRunTime`, `writeInterval 0.0461 s`, and `writePrecision 8` (all 9 differing entries tabled against Mulshi's delivered `controlDict`).
- **Mesh & Verification:** Attempt 3 ran on the `11,214,862`-cell `OAS-WUI-01_revC` production mesh (`dx = 0.5 m`, `z_top = 40 m`). The fluid-only study (`11,196,000` cells, `z_top = 60 m`) covers `D*/dx = 7.52` and Pope TKE `84%` for the fluid plume only, not the conjugate wall/tie regions, `z = 40 m` domain height, production-mesh Pope TKE, or wall `y+`.
- **Wall-Clock Cost & Basis Audit:** On the firm's linear-scaling basis (`8.625 min/s` from `40.00 s` in `5 h 45 m`), one authorized case (`31.09 s`) projects to **`4 h 28 m`** and the 6-case SOW §3.1 matrix projects to **`26 h 49 m`** (solver wall clock only). Conditions 1 and 2 of the firm basis are **not met** (fluid-only study vs. CHT production mesh/solver/core allocation), and `max Co = 0.90` (zero Courant margin, average `deltaT = 2.2e-03 s`) means finer tie/wall cells and `12.0 m/s` wind cases will push actual runtime higher—making `4 h 28 m` / `26 h 49 m` a **lower-bound planning floor** only. Attempt 3 consumed **`6 h 41 m`** (`64` cores, `424.3` CPU-h)—**`1.50×`** (`+2 h 13 m`) one authorized case—with **none** of its flow/thermal solution usable downstream.