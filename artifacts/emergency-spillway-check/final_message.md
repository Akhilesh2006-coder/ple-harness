### 1. Required Deliverable and File Verification

The task statement requires exactly one primary deliverable:
* **Deliverable Path:** `/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx`
* **File Confirmation (`ls -la`):**
  ```bash
  -rw-r--r-- 1 gemini gemini 55466 Dec 22 16:17 /filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx
  ```
  The file exists, is non-empty (55,466 bytes, 5,538 words), and is completely accessible at the exact requested path.

---

### 2. Engineering Audit Against Hard Safety, Code, and Dimensional Constraints

Every numerical limit, allowable, minimum, and maximum imposed by the cited codes, master drainage study, and improvement plan sheets was audited against the calculated design values:

| # | Hard Safety / Code / Dimensional Constraint | Governing Source Record & Clause | Mandated Limit / Allowable | Computed / Design Value | Compliance Status & Margin |
| :-: | :--- | :--- | :---: | :---: | :---: |
| **1** | **Basin Embankment Freeboard**<br>(100-yr design WSEL to settled top of berm) | CCRFCD Drainage Manual §1200;<br>Sheet C-9 Basin Note 4;<br>Phase 2 Review Comment G-3 | $\ge 1.00\text{ ft}$ minimum | $2,859.20\text{ ft} - 2,857.91\text{ ft} = \mathbf{1.29\text{ ft}}$ | **PASS**<br>($+0.29\text{ ft}$ / $+29.0\%$ margin) |
| **2** | **Phase 3 Detention Volume Allocation**<br>(100-yr 24-hr design storm event) | Master Drainage Study (MDS) Table 4-1;<br>CCRFCD Acceptance Letter (02/28/2022) p. 1 | $6.40\text{ ac-ft}$ exact allocation | $\mathbf{6.40\text{ ac-ft}}$ provided at elev. $2,857.91\text{ ft}$ | **PASS**<br>(Exact match; $0.72\text{ ac-ft}$ freeboard reserve) |
| **3** | **Shared Outfall Peak Release Cap**<br>(Cumulative 100-yr release for 140 acres) | MDS §5.2, Table 4-1, App. D-1;<br>CCRFCD Acceptance Letter p. 2 | $Q_{100} \le 78.0\text{ cfs}$ cap | $\mathbf{78.0\text{ cfs}}$ total site release<br>(Phase 3 contributes $27.9\text{ cfs}$) | **PASS**<br>(Meets $78.0\text{ cfs}$ regional cap) |
| **4** | **Phase 3 Gross Tributary Area**<br>(Subdivision parcel boundary) | MDS Table 3-1, App. B-3;<br>Final Map FM-26-100290 | $40.0\text{ acres}$ exact | $\mathbf{40.0\text{ acres}}$ (60 lots + R/W + park) | **PASS**<br>($0.0\text{ acre}$ deviation) |
| **5** | **Phase 3 Impervious Cover Assumption**<br>(Weighted across Sub-basins 3A–3D) | MDS Table 3-1, App. B-3;<br>Phase 3 Hydrology Worksheet Inputs | $\approx 42\%$ weighted | $\mathbf{42.0\%}$ weighted build-out cover | **PASS**<br>(Preserves accepted model) |
| **6** | **Storm Drain Junction Freeboard**<br>(Hydraulic Grade Line clearance to rim) | CCRFCD Drainage Manual §900;<br>`DSR_Ph3_StormDrain_HGL.xlsx` Inputs | $\ge 0.50\text{ ft}$ min<br>($1.00\text{ ft}$ desired) | $\mathbf{1.29\text{ ft}}$ minimum at S-15 outfall<br>($\ge 6.43\text{ ft}$ on Line A trunk) | **PASS**<br>($+0.79\text{ ft}$ margin above $0.50\text{ ft}$) |
| **7** | **Maximum Storm Drain Flow Velocity**<br>(Reinforced concrete pipe durability) | CCRFCD Drainage Manual §800;<br>`DSR_Ph3_StormDrain_HGL.xlsx` Inputs | $\le 15.0\text{ fps}$ maximum | $\mathbf{14.25\text{ fps}}$ (Reach R14 Line B) | **PASS**<br>($+0.75\text{ fps}$ margin below limit) |
| **8** | **Minimum Storm Drain Pipe Cover**<br>(Pipe crown depth below finish ground) | CC-PW Development Standard;<br>Plan Check Comment G-5 | $\ge 3.0\text{ ft}$ minimum | $\mathbf{\ge 4.0\text{ ft}}$ along Line A trunk<br>(Sta. 0+00 to Sta. 26+50) | **PASS**<br>($+1.0\text{ ft}$ cover margin) |
| **9** | **Detention Basin Evacuation Time**<br>(Standing water drawdown standard) | Clark County Code Title 30;<br>Southern Nevada Health District;<br>Sheet C-9 Basin Note 6 | $\le 72\text{ hours}$ maximum | Complete drain in $\mathbf{48\text{ to }72\text{ hours}}$<br>(via $12″ \times 18″$ low-flow orifice) | **PASS**<br>(Vector control compliant) |
| **10** | **Spillway Crest Height Above WSEL**<br>(Dry operational buffer above design pool) | CCRFCD Drainage Manual §1200;<br>Sheet C-9 Storage Summary Table | $\Delta h > 0.00\text{ ft}$ (dry pool) | $2,858.50\text{ ft} - 2,857.91\text{ ft} = \mathbf{0.59\text{ ft}}$ | **PASS**<br>($+0.59\text{ ft}$ vertical dry buffer) |
| **11** | **Spillway Available Head to Berm Crest**<br>(Head before embankment overtopping) | CCRFCD Drainage Manual §1200;<br>Sheet C-9 Detail 4/C-9 | $H \le 0.70\text{ ft}$ | $2,859.20\text{ ft} - 2,858.50\text{ ft} = \mathbf{0.70\text{ ft}}$<br>($Q_{weir} = 30.81\text{ to }35.14\text{ cfs}$) | **PASS**<br>(Compound outfall passes $80.94\text{ cfs}$) |
| **12** | **Downstream Rip-Rap Apron Armoring**<br>(Stone size, thickness, and cutoff depth) | Clark County Standard Drawing SD-402;<br>CCRFCD Drainage Manual §1200 | $D_{50} \ge 12.0\text{ in.}$<br>$T \ge 1.5 D_{50} = 18\text{ in.}$<br>Cutoff $\ge 3.0\text{ ft}$ deep | $D_{50} = \mathbf{12.0\text{ in.}}$ grouted rip-rap<br>$T = \mathbf{18.0\text{ in.}}$ over $6\text{ in.}$ gravel<br>Cutoff wall = $\mathbf{2.0\text{ ft W} \times 3.0\text{ ft D}}$ | **PASS**<br>(Full concrete cutoff trench) |

*All 12 hard constraints pass without exception.*

---

### 3. Summary of Deliverable, File Location, and Key Technical Results

* **Document File:** `/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx`
* **Author / Signatory:** Max Braddock, PE, Project Manager, Sundial Engineering & Survey (Nevada PE No. 19482, NV COA #C-3874).
* **Recipient:** Garrett Nokes, Vice President of Land Development, Callaway Land Partners (with copies to Lee Chastain, Jonathan R. Kessler, PE, and Priya Sarwal, PE).
* **Date:** October 31, 2026.

#### Key Results by Task Question:

1. **Does the Spillway as Drawn Hold Up?**
   * **Disposition: DOES NOT HOLD UP.**
   * *Key Reasons:* Although bulk storage ($6.40\text{ ac-ft}$) and embankment freeboard ($1.29\text{ ft}$) comply with CCRFCD minimums, Sheet C-9 contains fatal drafting errors: Detail 4 calls the crest *“0.71 ft above WSEL”* and Note 5 calls it *“0.60 ft above”*, whereas the true mathematical height is exactly $0.59\text{ ft}$ ($2,858.50\text{ ft} - 2,857.91\text{ ft} = 0.59\text{ ft}$). Furthermore, the sheet completely lacks graphic vertical dimension strings, contains no weir hydraulic sizing calculations, and omits standard rip-rap apron details (thickness, gravel bedding, and a terminal concrete cutoff wall).

2. **Can We Answer Comment G-4 with What is on Sheet C-9 Today?**
   * **Disposition: NO.**
   * *Key Reasons:* Answering Dale Yeoman with a narrative defense of the current sheet will trigger an immediate second-round rejection. CC-PW precedent from Phase 2 (Comments G-2 and G-3) proves that CC-PW mandates redlined plan sheets with explicit dimension strings and a standalone hydraulic calculation package.

3. **Do the Revisions Trigger an Amendment to the Accepted Master Drainage Study?**
   * **Disposition: NO AMENDMENT TRIGGERED (SUBJECT TO CALCULATION QUARANTINE).**
   * *Key Reasons:* Answering G-4 is strictly a phase-level structural and detailing refinement. Because the design maintains the accepted 40.0-acre area, 42% imperviousness, 6.40-acre-foot volume, 2,857.91-foot WSEL, and 78.0-cfs shared outfall cap, no criteria under the February 28, 2022 CCRFCD Acceptance Letter are tripped.
   * *Critical Action:* Internal draft file `DSR_Ph3_Detention_Calc_prelim.xlsx` (which tested 65% imperviousness and an 8.10-acre-foot volume) has been **quarantined and locked**. Submitting that preliminary sheet would legally trigger a mandatory study amendment, requiring TAB hearings and forfeiting the December 18, 2026 final map recordation deadline.

4. **What Must the Spillway Detail and Basin Notes Say on Revised Sheet C-9?**
   * **Spillway Detail 4/C-9:** Must be titled *“Detail 4/C-9 — Emergency Spillway Section & Downstream Erosion Control Apron”*. Must include graphic dimension strings showing $0.59\text{ ft}$ from 100-year WSEL ($2,857.91\text{ ft}$) to weir crest ($2,858.50\text{ ft}$), $0.70\text{ ft}$ of available spillway head to top of berm ($2,859.20\text{ ft}$), and $1.29\text{ ft}$ total embankment freeboard. Must specify articulated concrete block crest lining, an 18-inch thick grouted rip-rap apron ($D_{50} = 12.0\text{ in.}$) over 6 inches of aggregate bedding filter per Clark County Standard Drawing SD-402, and a 2.0-foot wide by 3.0-foot deep reinforced concrete toe cutoff wall at grade ($2,853.00\text{ ft}$).
   * **Basin Notes 1–7:** Fully drafted in the memo, replacing the existing text to explicitly reference the CCRFCD-accepted Master Drainage Study (Revision 1, dated February 2022), the $Q_{100} \le 78.0\text{ cfs}$ shared outfall cap, dimensioned freeboard, broad-crested weir capacity ($Q_{weir} = 35.14\text{ cfs}$; combined outfall $80.94\text{ cfs}$), the 72-hour vector control drawdown requirement, and HOA perpetual maintenance of Common-Area Parcel "E".

5. **Where Does the Overflow End Up Once It Leaves the Berm?**
   * **Disposition: CONVEYED ACROSS PARCEL "E" OPEN SWALE AND WINDMILL LANE GUTTER TO REGIONAL FACILITY.**
   * *Flow Route:* Over the east embankment crest ($2,858.50\text{ ft}$) $\rightarrow$ Down the 18-inch grouted rip-rap apron to toe ($2,853.00\text{ ft}$) $\rightarrow$ South along an engineered open drainage swale within Common-Area Parcel "E" $\rightarrow$ Through boundary wall scupper to the Windmill Lane right-of-way ($2,851.50\text{ ft}$) $\rightarrow$ West within the northern paved curb and gutter of Windmill Lane $\rightarrow$ Surface catch basins at Rainbow Boulevard ($2,850.00\text{ ft}$) $\rightarrow$ Discharges directly into the CCRFCD master regional flood control channel facility. Private residential building pads (Lots 1–60, finish floor pad elevations $\ge 2,862.0\text{ ft}$) have $>9.0\text{ ft}$ of vertical clearance and face zero flood inundation risk.