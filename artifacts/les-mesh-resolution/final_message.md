### Deliverable Verification

The task requires one deliverable:
- **`/filesystem/CFDME-2025-041_resolution_note_revA.docx`** — confirmed present and non-empty via `ls -la` (`41,951` bytes, `-rw-r--r--`).

---

### Audit Against Governing Code, QA, and Dimensional Constraints

| Constraint / Requirement | Governing Clause | Computed / Actual Value | Limit / Criterion | Status |
|---|---|---|---|---|
| Plume resolution index $D^*/\Delta x$ in fire region | QA Verification Standard rev 3 §2, §5.1 | $29.9$ (exact $D^* = 3.74\text{ m}$) / $30.1$ (reported $D^* = 3.76\text{ m}$) at $\Delta x_{\text{fire}} = 0.125\text{ m}$ | $5 \le D^*/\Delta x \le 10$ | **FAIL** (above upper bound; over-resolved, not under-resolved) |
| Pope resolved-TKE fraction $k_{\text{res}}/(k_{\text{res}} + k_{\text{sgs}})$ | QA Verification Standard rev 3 §5.2 | $0.84$ ($84\%$) on fine grid | $\ge 0.80$ ($80\%$) | **PASS** (+4 percentage points) |
| Pope averaging window | QA Verification Standard rev 3 §5.2 | $\ge 20$ puffing cycles ($t \ge 8\text{ s}$ to $40.0\text{ s}$) | $\ge 10$ integral time scales / puffing cycles | **PASS** |
| Pope probe location | QA Verification Standard rev 3 §5.2 | Plume centreline, $z = 0.75 D^* = 2.81\text{–}2.82\text{ m}$ above source (inside `fireRefinementZone` and below $5.4\text{ m}$ flame length) | Within buoyancy-dominated flow, not on domain periphery | **PASS** |
| LES acceptance basis (either criterion sufficient; both preferred for AHJ/life-safety) | QA Verification Standard rev 3 §5 | Pope criterion met ($84\% \ge 80\%$); $D^*/\Delta x \approx 30$ exceeds upper bound of $10$ | Either §5.1 or §5.2 met; escalation / reviewer decision if single-criterion in AHJ/life-safety context | **NEEDS REVIEWER DECISION** (Marguerite Falk, PE) |
| Verification reporting in report body (not appendix) & no GCI in LES | QA Verification Standard rev 3 §3, §4, §6; Checklist Item 4 | Phase 1 rev B places LES metrics in Appendix C, uses $\Delta x_{\text{bg}} = 0.5\text{ m}$, and omits §3(a)–(d) body statements | $\dot{Q}$, $D^*$, $\Delta x$, $D^*/\Delta x$, Pope TKE (with probe & window) in Verification body; no GCI | **FAIL ON REV B AS WRITTEN** (remediation specified in note; no new runs needed) |
| Ambient properties behind $D^*$ vs. site conditions | Site met (`site_met_avra_valley_2015-2024.csv`), Scoping Memo §2 | Sea-level $20^\circ\text{C}$, $101.325\text{ kPa}$ ($D^* = 3.74\text{ m}$) vs. Avra Valley $35\text{–}42^\circ\text{C}$, ~650–750 m ASL ($P_\infty \approx 92.6\text{–}93.8\text{ kPa}$, $D^* \approx 3.86\text{–}3.88\text{ m}$) | Site-representative ambient conditions | **DISCREPANCY NOTED** (+3.4% in $D^*$, shifting $D^*/\Delta x$ from $29.9$ to $\sim 31.0$) |
| Deliverable format and exact path | Task statement | Word document at `/filesystem/CFDME-2025-041_resolution_note_revA.docx` (`41,951` bytes) | `.docx` at exact path | **PASS** |

---

### Final Summary

- **Deliverable:** `/filesystem/CFDME-2025-041_resolution_note_revA.docx` (confirmed present, `41,951` bytes).
- **Key Results:**
  - **Plume resolution index:** Using the actual fire-region cell size $\Delta x_{\text{fire}} = 0.125\text{ m}$ (two `snappyHexMesh` levels below $\Delta x_{\text{bg}} = 0.5\text{ m}$ in `fireRefinementZone`) and $D^* = 3.74\text{ m}$ exact ($3.76\text{ m}$ reported) for $\dot{Q} = 30.1\text{ MW}$, **$D^*/\Delta x = 29.9$** ($30.1$ using $3.76\text{ m}$), which **does not meet** the QA Verification Standard rev 3 §5.1 band of $5\text{–}10$ (it is ~3× finer than the upper bound).
  - **Acceptance basis & decisions for Marguerite:** Acceptance rests solely on **Pope's resolved-TKE criterion** ($84\% \ge 80\%$, averaged over $\ge 20$ puffing cycles). Marguerite must decide whether to (1) accept Pope's criterion alone under §5 despite $D^*/\Delta x > 10$ (conservative over-resolution) and (2) accept the fluid-only fine-grid Pope verification for Phase 1 rev B pending confirmation on the Sprint 2 conjugate production LES runs.
  - **Probe location & site ambient conditions:** The $84\%$ Pope figure was taken inside the buoyancy-dominated plume core ($z = 0.75 D^* = 2.81\text{–}2.82\text{ m}$ on the plume axis, inside `fireRefinementZone`). The standard-atmosphere ambient values behind $D^*$ do not represent the Avra Valley site ($35\text{–}42^\circ\text{C}$, ~650–750 m ASL); while higher temperature cancels out in $\rho_\infty T_\infty = P_\infty / R_{\text{air}}$, lower site pressure (~93.2 kPa at ~700 m ASL) increases $D^*$ by ~3.4% (to $\sim 3.87\text{ m}$) and shifts $D^*/\Delta x$ slightly higher (to $\sim 31.0$).
  - **Closure path:** Peer-Review Checklist Item 4 **cannot close on Phase 1 rev B as written**, but **can close without new runs** by revising Section 6 of Phase 1 rev B to state the corrected LES metrics in the Verification body (moving the three-grid table to an appendix labelled as a sensitivity study) and recording Marguerite's written concurrence on the two decisions above.