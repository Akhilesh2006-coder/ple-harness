### Required Deliverable & Verification

The task requires a single archive at the exact path:
- **`/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip`** — confirmed via `ls -la`: **26,233 bytes**, non-empty, containing exactly the 6 required files at archive root:
  1. `foundation_geometry.json` (25,148 bytes)
  2. `ground_improvement_plan.json` (921 bytes)
  3. `foundation_schedule.xlsx` (8,719 bytes — 36 foundation rows on owner template)
  4. `foundation_feasibility_matrix.md` (7,892 bytes)
  5. `constraint_register.xlsx` (10,153 bytes — 40 requirement rows on owner template)
  6. `design_basis.md` (8,384 bytes — opens with valid fenced `json` block + full narrative)

---

### Hard Safety, Code & Dimensional Constraint Audit

| Hard Constraint | Governing Limit | Computed Value (Across All 6 Pads / 36 Units) | Status |
|---|---|---|---|
| **Frost Protection / Bearing Depth** (`LC-BD-26-0774` Amend. 3, 1981–2010 AFI = 556 °F-days > 500) | $42\text{ in} \le D_f \le 180\text{ in}$, 3-in grid | 42 in (`CR-P1`, `P2`, `P4`, `P6`); 48 in (`CR-P3`, `P5`) | **PASS** |
| **Bearing Capacity & FS** (`UFC 3-220-01` Table 2-3; `UFC 3-220-20` Eq. 5-15, Fig. 5-6) | $q_{\text{net}} \le q_{\text{allow,net}}$ (FS = 3.5 / 3.0 / 2.5) | Max ratio $q_{\text{net}}/q_{\text{allow}} = 0.999 \le 1.000$ | **PASS** |
| **Prohibition on Presumptive Bearing** (`UFC 3-220-01` 2-4.5.2/2-4.6.4, `RFI-009`) | Site-specific analysis required | 3,000 psf rejected; site-specific analysis used | **PASS** |
| **Total Settlement** (`UFC 3-220-01` 2-4.7.1, `RFI-019`, `GEC 13` Eq. 5-11–5-14) | $s \le 1.00\text{ in}$ | Max $s = 0.990\text{ in}$ (`CR-P2`) | **PASS** |
| **Angular Distortion** (`UFC 3-220-01` 2-4.7.1) | $\Delta s / L \le 1/500 = 0.00200$ | Max AD = `0.00190` (`CR-P6`), all pads $\le 0.00190$ | **PASS** |
| **Minimum Footing Widths** (`UFC 3-220-01` 2-4.7.1) | Columns $\ge 24\text{ in}$; Wall $\ge 20\text{ in}$ | Columns $\ge 69\text{ in}$; Walls $\ge 66\text{ in}$ | **PASS** |
| **Dimensioning Grid & Min Thickness** (`BOD Rev. 3` Sec. 4) | 3-in increments, $t \ge 12\text{ in}$ | All $B, L, t, D_f$ multiples of 3 in; min $t = 15\text{ in}$ | **PASS** |
| **Shear Wall Sliding FS** (`UFC 3-220-01` 2-4.6.3, `EM 1110-2-2502`) | $FS_{\text{sliding}} \ge 2.00$ | Min $FS_{\text{sliding}} = 2.57$ (`CR-P4-W1`) | **PASS** |
| **Shear Wall Overturning** (`UFC 3-220-20` Ch. 5, Load Memo) | $e \le L/6 = 48.0\text{ in}$ | Max $e = 7.50\text{ in}$ (`CR-P2-W1`) | **PASS** |
| **Shear Wall Uplift FS** (Load Memo Sec. 3) | $FS_{\text{uplift}} \ge 1.50$ | Min $FS_{\text{uplift}} = 2.96$ (`CR-P2-W1`) | **PASS** |
| **RC Shear & Flexure** (`EM 1110-2-2104`, `BOD Rev. 3` Sec. 3, `UFC 3-220-01` 2-4.7.7) | $t \ge t_{\text{req}}$, $\rho \ge \max(0.0018, \rho_{\text{req}})$, bar $\ge$ #4, spacing $\le 12\text{ in}$ | All 36 units strictly satisfy $t \ge t_{\text{req}}$ and $\rho \ge \rho_{\text{req}}$ (rounded up to 5 decimals) | **PASS** |
| **Concrete Durability & Sulfate Class** (`EM 1110-2-2000` Table 2-2, `UFGS 03 30 00`) | Most restrictive of F/W/C/S classes | P1/P3/P4: 4000 psi (0.50); P2/P6: 4500 psi (0.45, S2); P5: 5000 psi (0.40, F3) | **PASS** |
| **RAP Parameters** (`FHWA GEC 13` 5.4.2, `KGS-26-0917`) | $n_s = 10$, $D = 30\text{ in}$, $R_a \ge 0.33$, $q_g \le 18{,}000\text{ psf}$, $H \in [8, 25]\text{ ft}$, clear spacing $\ge 1\text{ ft}$ | All improved units: $n_s=10$, $D=30\text{ in}$, $R_a \ge 0.33$, $q_g \le 17{,}936\text{ psf}$, $H \in [8, 14]\text{ ft}$, $N \le N_{\max}$ | **PASS** |
| **Rig Mobilisation & Testing** (`KGS-26-0917` Sec. 4 & 5) | $\le 2\text{ pads/rig}$, $40k/rig, 1 modulus test/improved pad | 2 rigs ($80,000) serving 4 improved pads; 1 test/pad | **PASS** |

---

### Final Campus Summary

- **Total Campus Cost:** **$352,629.69** (including **$80,000** mobilisation for **2 rigs**).
- **Improved Spread Pads ($D_f = 42\text{ in}$):**
  - `RIG-1`: **`CR-P1`** ($57,665 vs. $249,697 spread) and **`CR-P2`** ($68,055 vs. $250,414 spread)
  - `RIG-2`: **`CR-P4`** ($36,148 vs. $83,332 spread, $0 marginal mob) and **`CR-P6`** ($62,634 vs. $200,898 spread)
- **Shallow Spread Pads ($D_f = 48\text{ in}$):**
  - **`CR-P3`** ($31,457 vs. $40,944 improved)
  - **`CR-P5`** ($16,671 vs. $34,983 improved)