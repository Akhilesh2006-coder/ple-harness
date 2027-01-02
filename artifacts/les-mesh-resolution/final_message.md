### Required Deliverable Verification

- **Deliverable:** Word note settling the Ocotillo Phase 1 rev B resolution-basis peer-review item (Checklist Item 4)
- **Exact path:** `/filesystem/CFDME-2025-041_resolution_note_revA.docx`
- **`ls -la` check:** `-rw-r--r-- 1 gemini gemini 41697 Jan  2 03:44 /filesystem/CFDME-2025-041_resolution_note_revA.docx` (exists, 41,697 bytes, non-empty).

---

### Audit Against Hard Standards & Constraints (`CFDME_QA_Verification_Standard_rev3.pdf`)

| Standard Clause / Constraint | Computed / Observed Value | Limit / Requirement | Status |
|---|---|---|---|
| **§5.1 Plume resolution index ($D^*/\Delta x$)** in fire/buoyancy-dominated region | $D^* = 3.74\text{ m}$ (3.76 m reported), $\Delta x_{\text{fire}} = 0.125\text{ m}$ (2 refinement levels below $0.5\text{ m}$ background) $\Rightarrow D^*/\Delta x_{\text{fire}} = \mathbf{29.9}$ ($30.1$ using $3.76\text{ m}$) | Band **5 to 10** (below 5 insufficient; above 10 compute waste) | **FAIL** (over-resolved by ~3×; conservative on fidelity, not under-resolved) |
| **§5.2 Pope resolved-TKE fraction** | $k_{\text{res}} / (k_{\text{res}} + k_{\text{sgs}}) = \mathbf{0.84\text{ (84\%)}}$ on FINE fluid-only grid | $\ge \mathbf{0.80\text{ (80\%)}}$ | **PASS** (+4 percentage points margin) |
| **§5.2 Probe location & averaging window** | Plume centreline at $z = 0.75\,D^* \approx 2.81\text{–}2.82\text{ m}$ (inside `fireRefinementZone`), averaged over **20+ puffing cycles** ($t \approx 8\text{ to }40\text{ s}$) | Inside buoyancy-dominated flow (not periphery); $\ge 10$ puffing cycles | **PASS** |
| **§5 LES Acceptance Rule** | Only §5.2 met; §5.1 not met | Either criterion acceptable; **both preferred / default expectation for AHJ or life-safety end use** | **REQUIRES REVIEWER DISPOSITION** (Marguerite Falk, PE) |
| **§3 & §6 Reporting Placement** | Phase 1 rev B puts three-grid table in §6 body and relegates $D^*$, $\Delta x$, $D^*/\Delta x$, and Pope 84% to Appendix C | Required LES metrics must appear in **Verification body** (not appendix); three-grid table in LES Verification body is **non-compliant** | **FAIL** (report edit required before Item 4 can close) |
| **Site Ambient Representativeness ($D^*$)** | Report uses $20\text{ }^\circ\text{C}$, $101.325\text{ kPa}$, $\rho_\infty = 1.204\text{ kg/m}^3$ ($D^* = 3.74\text{ m}$); Avra Valley is $35\text{–}42\text{ }^\circ\text{C}$ at $\sim 650\text{–}750\text{ m}$ ASL ($P_\infty \approx 92.6\text{–}93.8\text{ kPa}$) | Temperature cancels in $\rho_\infty T_\infty = P_\infty / R_{\text{air}}$; elevation increases $D^*$ by **+3.2% to +3.6%** to **$3.86\text{–}3.88\text{ m}$** ($D^*/\Delta x_{\text{fire}} = \mathbf{30.9\text{–}31.0}$) | **DOCUMENTED** (does not alter §5.1 fail) |

---

### Final Summary

- **Deliverable:** `/filesystem/CFDME-2025-041_resolution_note_revA.docx` (confirmed present and non-empty at 41.7 KB).
- **Key Results:**
  1. **Plume Resolution Index:** Using the actual fire-region cell size $\Delta x_{\text{fire}} = 0.125\text{ m}$ (two snappyHexMesh refinement levels below the $0.5\text{ m}$ background, confirmed by `checkMesh`) and $D^* = 3.74\text{ m}$ (3.76 m reported), $D^*/\Delta x_{\text{fire}} = 29.9$ ($30.1$ using $3.76\text{ m}$), which **fails** the §5.1 [5, 10] band due to ~3× over-resolution.
  2. **Acceptance Basis & Decision Needed:** Resolution acceptance rests solely on **§5.2 Pope resolved-TKE (84% $\ge$ 80%)**. Marguerite must decide whether to accept §5.2-only compliance for a life-safety/WUI deliverable (noting the §5.1 miss is conservative over-resolution) and whether fluid-only FINE-grid verification suffices for rev B with production-mesh Pope confirmation tracked for Sprint 2.
  3. **Probe Location:** The 84% Pope figure was properly taken inside the buoyancy-dominated plume core (`fireRefinementZone`, $z = 0.75\,D^* \approx 2.81\text{ m}$, 20+ puffing cycles), satisfying §5.2—meaning it was achieved on $0.125\text{ m}$ cells, not $0.5\text{ m}$ cells.
  4. **Site Ambient Conditions:** Standard $20\text{ }^\circ\text{C}$ / sea-level values do not represent Avra Valley ($35\text{–}42\text{ }^\circ\text{C}$, $\sim 650\text{–}750\text{ m}$ ASL). Temperature alone cancels out in $\rho_\infty T_\infty = P_\infty / R_{\text{air}}$, while elevation lowers $P_\infty$ and increases $D^*$ by +3.2% to +3.6% (to $3.86\text{–}3.88\text{ m}$), raising $D^*/\Delta x_{\text{fire}}$ slightly to $30.9\text{–}31.0$.
  5. **Closure Status:** Checklist Item 4 **cannot close** on Phase 1 rev B as currently drafted, but **can be settled without new CFD runs** by rewriting §6 to move the corrected LES metrics into the report body and demote the three-grid table to a sensitivity appendix (no GCI), recording Marguerite's §5 disposition accepting §5.2-only compliance, and tracking production-mesh Pope confirmation for Sprint 2.