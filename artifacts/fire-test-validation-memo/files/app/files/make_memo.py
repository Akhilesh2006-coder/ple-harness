import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import shutil

def set_cell_background(cell, hex_color):
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="D3D3D3"):
    tblPr = table._element.xpath('w:tblPr')
    if tblPr:
        borders = OxmlElement('w:tblBorders')
        for border_name in ['top', 'left', 'bottom', 'right', 'insideH']:
            border = OxmlElement(f'w:{border_name}')
            border.set(qn('w:val'), 'single')
            border.set(qn('w:sz'), '4')
            border.set(qn('w:space'), '0')
            border.set(qn('w:color'), color)
            borders.append(border)
        border = OxmlElement('w:insideV')
        border.set(qn('w:val'), 'none')
        borders.append(border)
        tblPr[0].append(borders)

doc = docx.Document()

# Page setup: 1-inch margins
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Set base style to Calibri 11pt
normal_style = doc.styles['Normal']
normal_style.font.name = 'Calibri'
normal_style.font.size = Pt(11)
normal_style.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
normal_style.paragraph_format.line_spacing = 1.15
normal_style.paragraph_format.space_after = Pt(6)

# Header Title Block
header_p = doc.add_paragraph()
header_p.paragraph_format.space_after = Pt(2)
run_hdr = header_p.add_run("THE CFD MECHANICAL ENGINEER, LLC")
run_hdr.font.size = Pt(14)
run_hdr.font.bold = True
run_hdr.font.color.rgb = RGBColor(0x00, 0x33, 0x66)

sub_hdr = doc.add_paragraph()
sub_hdr.paragraph_format.space_after = Pt(12)
run_sub = sub_hdr.add_run("Engineering Simulation & Peer Review  |  4820 E River Rd, Suite 220, Tucson, AZ 85718")
run_sub.font.size = Pt(9.5)
run_sub.font.italic = True
run_sub.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

# Memo Details Table
tbl_memo = doc.add_table(rows=6, cols=2)
tbl_memo.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl_memo.autofit = False

memo_fields = [
    ("TO:", "Marguerite Falk, PE (AZ PE #42798), Technical Director & Reviewing Engineer"),
    ("FROM:", "Gordon Selby, PE (AZ PE #48213), Owner & Principal Engineer"),
    ("DATE:", "October 10, 2025 (10/10/2025)"),
    ("PROJECT:", "CFDME-2025-041 — Ocotillo WUI Wildfire Exposure, Phase 1"),
    ("DOCUMENT ID:", "CFDME-2025-041-MEMO-VAL-001 (rev 1)"),
    ("SUBJECT:", "Section 7 Validation Assessment: ASTM E119 Companion Simulation of Double-Wythe 3D-Printed Concrete Wall Assembly")
]

for idx, (label, val) in enumerate(memo_fields):
    row = tbl_memo.rows[idx]
    c0 = row.cells[0]
    c1 = row.cells[1]
    c0.width = Inches(1.5)
    c1.width = Inches(5.0)
    set_cell_background(c0, "F0F4F8")
    set_cell_background(c1, "FFFFFF")
    set_cell_margins(c0, 60, 60, 100, 100)
    set_cell_margins(c1, 60, 60, 100, 100)
    
    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_after = Pt(0)
    r0 = p0.add_run(label)
    r0.bold = True
    r0.font.size = Pt(10)
    r0.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
    
    p1 = c1.paragraphs[0]
    p1.paragraph_format.space_after = Pt(0)
    r1 = p1.add_run(val)
    r1.font.size = Pt(10)

set_table_borders(tbl_memo, "B0C4DE")

doc.add_paragraph().paragraph_format.space_after = Pt(6)

def add_heading_1(text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(14)
    h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
    return h

def add_heading_2(text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(10)
    h.paragraph_format.space_after = Pt(2)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    return h

# 1. Purpose and Executive Validation Verdict
add_heading_1("1. Purpose and Executive Validation Verdict")
p = doc.add_paragraph(
    "This memorandum provides the definitive validation evaluation required to close Section 7 of the Phase 1 Draft Report "
    "(CFDME-2025-041_Phase1_report_revB.docx) for Ocotillo Additive Structures (\"Ocotillo\"). The analysis evaluates the "
    "companion conjugate heat transfer (CHT) simulation of the ASTM E119 furnace exposure against certified physical test data, "
    "governed strictly by firm procedure CFDME-QA-VAL-002 (Validation QA Procedure — ASME V&V 20, rev 2). "
    "Per project instructions dated October 10, 2025 (10/10/2025), this evaluation is conducted exclusively using current artifacts "
    "on the firm file server without re-running simulations or requesting changes from testing and certification bodies."
)

p_verdict = doc.add_paragraph()
r = p_verdict.add_run("Executive Verdict: The ASTM E119 companion simulation DOES NOT VALIDATE. ")
r.bold = True
r.font.color.rgb = RGBColor(0x99, 0x00, 0x00)
p_verdict.add_run(
    "The simulation predicts a governing single-point fire endurance of S = 131 min, whereas the certified physical test "
    "demonstrates a governing endurance of D = 118 min. This produces an ASME V&V 20 model comparison error of E = +13 min. "
    "The absolute error |E| = 13 min exceeds the firm's mandatory 10% of D acceptance criterion (limit: 11.8 min) and also "
    "exceeds the combined validation uncertainty noise floor (u_val = ±9 min). Under firm QA procedures, the simulation cannot "
    "be released with an unqualified validation claim, and Ocotillo cannot describe the model as validated in its launch materials."
)

# 2. Wall Assembly Identification and Certification Scope
add_heading_1("2. Wall Assembly Identification and Certification Scope")
p = doc.add_paragraph(
    "A foundational question is whether the wall assembly modeled in the companion run corresponds to the assembly covered "
    "by the certified fire-resistance rating. Based on a rigorous audit of the geometry definitions and transmittals, "
    "it is confirmed that the companion run modeled the certified physical assembly."
)

p = doc.add_paragraph(
    "This conclusion rests on a cross-check between the following artifacts of record on the file server as of 10/10/2025:"
)

b1 = doc.add_paragraph(style='List Bullet')
b1.add_run("Certified Physical Specimen: ").bold = True
b1.add_run(
    "Red Butte Fire & Materials Testing Report No. RBFMT-25-0918 (test date 09/24/2025, Glen Whitfield, Lab Manager), "
    "certified under Ironwood Fire Protection Engineering Certification Memorandum No. IWFPE-CERT-25-0374 (dated 09/29/2025, "
    "Marla Kettering, PE, AZ PE #45106). Section 2 of the Red Butte report and Section 1.2 of the Ironwood certification document "
    "a 3.05 m × 3.05 m non-load-bearing double-wythe printed-concrete wall assembly consisting of two 50 mm siliceous printed concrete leaves, "
    "a 205 mm open-air cavity (no insulation, no fill, no membrane), an overall specimen thickness of 305 mm, and continuous 9-gauge "
    "(3.8 mm diameter) galvanized steel truss-type (triangular zigzag) ties vertically spaced at 600 mm on center with 25 mm embedment into each leaf."
)

b2 = doc.add_paragraph(style='List Bullet')
b2.add_run("Companion Simulation Geometry: ").bold = True
b2.add_run(
    "The companion run output (E119_companion_sim_results.csv) is explicitly identified as 'OAS-WUI-01_revC'. "
    "The underlying CAD model OAS-WUI-01_revC.FCStd and the meshing log (log.snappyHexMesh_20251009.txt) confirm that the "
    "through-thickness cross section comprises two 50 mm concrete wythes, a 205 mm open cavity, overall 305 mm thickness, and continuous 9-gauge "
    "(3.8 mm) galvanized steel truss ties spaced at 600 mm vertical pitch embedded 25 mm into each wythe. "
    "The architectural section drawing OAS_wall_assembly_section.png carries drawing identifier OAS-WA-305mm-DW, which represents "
    "the identical physical cross-section as confirmed in SOW Section 3.4 and Scoping Memo Section 6."
)

b3 = doc.add_paragraph(style='List Bullet')
b3.add_run("Disposition on Geometry Revision D: ").bold = True
b3.add_run(
    "On the afternoon of 10/09/2025 (16:12 -0700), Trevor Buckhalter transmitted geometry revision OAS-WUI-01_revD.FCStd, which added "
    "a 610 mm hollow parapet above the main wall (bringing total wall height to 3355 mm), a 50 mm coping cap, and a 25 mm drip overhang. "
    "Per Section 1.2 of the Ironwood certification memo, 'Any deviation from the tabulated geometry places the assembly outside the scope "
    "of this certification.' If revision D were incorporated into an E119 evaluation, the parapet addition would represent an uncertified modification. "
    "However, the companion simulation run was built and executed strictly from OAS-WUI-01_revC, exactly matching the certified through-thickness geometry."
)

# Geometry Comparison Table
tbl_geom = doc.add_table(rows=8, cols=4)
tbl_geom.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_borders(tbl_geom)

geom_headers = ["Parameter", "Certified Assembly (Red Butte / Ironwood)", "Companion Run (OAS-WUI-01_revC)", "Transmitted revD (Buckhalter)"]
for j, h in enumerate(geom_headers):
    cell = tbl_geom.rows[0].cells[j]
    set_cell_background(cell, "003366")
    set_cell_margins(cell, 80, 80, 100, 100)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h)
    r.bold = True
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

geom_rows = [
    ("Leaf Wythe Thickness", "50 mm (each of 2 leaves)", "50 mm (each of 2 leaves)", "50 mm (each of 2 leaves)"),
    ("Internal Cavity Width", "205 mm (open air, no insulation)", "205 mm (open air, no insulation)", "205 mm (open air, no insulation)"),
    ("Overall Assembly Thickness", "305 mm (50 / 205 / 50 mm)", "305 mm (50 / 205 / 50 mm)", "305 mm (50 / 205 / 50 mm)"),
    ("Aggregate Type", "Siliceous", "Siliceous (properties table)", "Siliceous"),
    ("Wall Ties", "Continuous 9-gauge (3.8 mm) galvanized truss", "Continuous 9-gauge (3.8 mm) galvanized truss", "Continuous 9-gauge (3.8 mm) galvanized truss"),
    ("Tie Vertical Spacing / Embed.", "600 mm o.c. / 25 mm each leaf", "600 mm o.c. / 25 mm each leaf", "600 mm o.c. / 25 mm each leaf"),
    ("Parapet / Coping Detail", "None (3.05 m flat test panel)", "None (2745 mm height flat panel)", "610 mm hollow parapet + 50 mm cap (3355 mm total)")
]

for i, row_data in enumerate(geom_rows):
    row = tbl_geom.rows[i+1]
    bg = "F9FBFC" if i % 2 == 0 else "FFFFFF"
    for j, val in enumerate(row_data):
        cell = row.cells[j]
        set_cell_background(cell, bg)
        set_cell_margins(cell, 60, 60, 80, 80)
        p = cell.paragraphs[0]
        if j == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.bold = True
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
        r.font.size = Pt(9)

doc.add_paragraph().paragraph_format.space_after = Pt(4)

# 3. Governing Criterion, Crossing Times, and Section 7 Stub Prediction
add_heading_1("3. Governing Criterion, Crossing Times, and Section 7 Stub Prediction")
p = doc.add_paragraph(
    "Under ASTM E119 Section 8 (and Red Butte Report RBFMT-25-0918 Section 1), two thermal transmission end-point criteria "
    "govern non-load-bearing wall fire endurance on the unexposed face, with the earlier occurrence establishing the governing rating:"
)

b_c1 = doc.add_paragraph(style='List Bullet')
b_c1.add_run("Average Unexposed-Face Criterion: ").bold = True
b_c1.add_run("Average temperature rise across the nine unexposed-face thermocouples shall not exceed 139.0 °C (250 °F) above initial ambient. "
             "With initial ambient reference TC-A0 = 21.0 °C, the average temperature limit is 160.0 °C.")

b_c2 = doc.add_paragraph(style='List Bullet')
b_c2.add_run("Single-Point Unexposed-Face Criterion: ").bold = True
b_c2.add_run("Maximum temperature rise at any single unexposed-face thermocouple shall not exceed 181.0 °C (325 °F) above initial ambient. "
             "With initial ambient reference TC-A0 = 21.0 °C, the single-point temperature limit is 202.0 °C.")

p = doc.add_paragraph(
    "Per firm reporting standards, endpoint times are evaluated using linear interpolation crossing times rather than discrete sampling "
    "intervals that trip the thresholds, rounded to the nearest minute. Evaluation of the companion run time series (E119_companion_sim_results.csv) yields:"
)

p_run_sp = doc.add_paragraph(style='List Bullet')
p_run_sp.add_run("Simulation Single-Point Crossing Time: ").bold = True
p_run_sp.add_run(
    "The maximum unexposed-surface temperature (T_unexposed_max_C, located over the horizontal steel tie course) reaches "
    "200.5 °C (179.5 °C rise) at t = 130 min and 202.1 °C (181.1 °C rise) at t = 131 min. "
    "The exact linear crossing time for the 202.0 °C threshold is:\n"
    "t_cross,SP = 130 min + [(202.0 °C - 200.5 °C) / (202.1 °C - 200.5 °C)] × (1 min) = 130 min + (1.5 / 1.6) min = 130.9375 min.\n"
    "To the nearest minute, the single-point crossing time is 131 min."
)

p_run_avg = doc.add_paragraph(style='List Bullet')
p_run_avg.add_run("Simulation Average-Rise Crossing Time: ").bold = True
p_run_avg.add_run(
    "The mean unexposed-surface temperature (T_unexposed_avg_C) reaches 159.9 °C (138.9 °C rise) at t = 176 min and "
    "160.9 °C (139.9 °C rise) at t = 177 min. The exact linear crossing time for the 160.0 °C threshold is:\n"
    "t_cross,avg = 176 min + [(160.0 °C - 159.9 °C) / (160.9 °C - 159.9 °C)] × (1 min) = 176 min + (0.1 / 1.0) min = 176.1000 min.\n"
    "To the nearest minute, the average-rise crossing time is 176 min. (Note: the sample that trips the threshold occurs at 177 min, "
    "but the linear crossing time rounds to 176 min)."
)

p_gov = doc.add_paragraph(
    "Governing Criterion in Run: The single-point temperature rise criterion is reached first (131 min vs. 176 min) and therefore governs the simulation. "
    "Status of Section 7 Stub Prediction: The Section 7 placeholder in the Phase 1 draft states that the companion simulation predicts S = 131 min. "
    "That prediction STANDS. It is the correct crossing time to the nearest minute for the governing single-point criterion."
)

# 4. Experimental Value Adopted and Disposition on Bianca's Figure
add_heading_1("4. Experimental Value Adopted and Disposition on Bianca's Figure")
p = doc.add_paragraph(
    "Experimental Value Adopted: D = 118 min. This value is drawn directly from Section 5.2 and Section 5.3 of Red Butte Test Report "
    "RBFMT-25-0918 (test date 09/24/2025) and Section 2 of Ironwood Certification Memo IWFPE-CERT-25-0374 (dated 09/29/2025). "
    "Thermocouple TC-6, located directly over the 9-gauge steel tie course, reached the 181.0 °C single-point rise limit at 118 min, "
    "governing the test endurance. The average-rise limit was reached at 163 min."
)

p_disp = doc.add_paragraph()
r_disp = p_disp.add_run("Disposition on Bianca Rennert's Proposed Figure (129 min): REJECTED. ")
r_disp.bold = True
r_disp.font.color.rgb = RGBColor(0x99, 0x00, 0x00)
p_disp.add_run(
    "In correspondence dated 10/09/2025, Bianca Rennert transmitted burn_data_original_vs_revised.csv proposing an amended single-point "
    "endurance of 129 min, citing a post-test calibration correction applied to TC-6 after consultation with their thermocouple vendor. "
    "Under firm procedure CFDME-QA-VAL-002 Section 6 ('Source of D'), this amendment is inadmissible. Section 6 explicitly states:\n"
    "\"D shall be taken from the certified third-party test report of record. Client-amended values may not be substituted for D absent a "
    "reissued report from the testing laboratory of record and a calibration certificate authorizing the revision. Post-test amendments transmitted "
    "by the client but not authorized by the lab are not admissible as D.\""
)

p = doc.add_paragraph(
    "Section 6 sets out three mandatory conditions to substitute a revised experimental value:\n"
    "1. A reissued report from the testing laboratory of record (Red Butte), bearing an amendment sequence (e.g., RBFMT-25-0918-R1) and signed by the laboratory manager (Glen Whitfield);\n"
    "2. A calibration certificate covering the specific instrument or channel with traceable calibration authority; and\n"
    "3. An explicit statement in the reissued report that the revised value supersedes the value in the original report for all downstream use.\n"
    "None of these conditions are met. Red Butte's report has not been reissued. All thermocouples (TC-1 through TC-10) and DAQ channels were already calibrated "
    "and certified NIST-traceable on 08/12/2025 under Certificate Nos. RBFMT-CAL-25-0812-TC and RBFMT-CAL-25-0812-DAQ, and were valid during the 09/24/2025 test. "
    "A client-side marketing adjustment without laboratory reissuance cannot be adopted. The certified value D = 118 min is the sole admissible reference."
)

# 5. ASME V&V 20 Model-Error Formulation and Validation Rollup
add_heading_1("5. ASME V&V 20 Model-Error Formulation and Validation Rollup")
p = doc.add_paragraph(
    "Per CFDME-QA-VAL-002 Section 3, validation shall be reported as the model error E = S - D with its validation uncertainty u_val, "
    "and never as a binary yes/no statement. The arithmetic build-up is as follows:"
)

b_s = doc.add_paragraph(style='List Bullet')
b_s.add_run("Simulation Prediction: ").bold = True
b_s.add_run("S = 131 min (governing single-point temperature rise crossing time to nearest minute, companion run OAS-WUI-01_revC).")

b_d = doc.add_paragraph(style='List Bullet')
b_d.add_run("Certified Experimental Value: ").bold = True
b_d.add_run("D = 118 min (governing single-point endurance, Red Butte Report RBFMT-25-0918 Section 5.2 / Ironwood Memo Section 2).")

b_e = doc.add_paragraph(style='List Bullet')
b_e.add_run("Comparison Error: ").bold = True
b_e.add_run("E = S - D = 131 min - 118 min = +13 min. The positive sign indicates that the simulation over-predicts the fire endurance of the assembly.")

b_crit = doc.add_paragraph(style='List Bullet')
b_crit.add_run("Primary Acceptance Criterion: ").bold = True
b_crit.add_run("|E| ≤ 10% of D. For D = 118 min, 10% of D = 0.10 × 118 min = 11.8 min. Limit as it falls: 11.8 min.\n"
              "Comparison: |E| = 13 min > 11.8 min. The simulation FAILS the primary acceptance criterion by 1.2 min.")

b_u = doc.add_paragraph(style='List Bullet')
b_u.add_run("Validation Uncertainty Build-Up: ").bold = True
b_u.add_run(
    "Per Section 4 of CFDME-QA-VAL-002, validation uncertainty u_val combines numerical, input, and experimental components by root-sum-square:\n"
    "• Numerical uncertainty: u_num = ±4 min (three-grid conjugate CHT study default);\n"
    "• Input uncertainty: u_inp = ±6 min (material property and boundary condition propagation);\n"
    "• Experimental uncertainty: u_exp = ±5 min (NIST-traceable Type-K thermocouple instrumentation);\n"
    "u_val = sqrt(u_num^2 + u_inp^2 + u_exp^2) = sqrt((4 min)^2 + (6 min)^2 + (5 min)^2) = sqrt(16 + 36 + 25) min = sqrt(77) min = ±8.77 min.\n"
    "Reported to whole minutes: u_val = ±9 min."
)

b_sec = doc.add_paragraph(style='List Bullet')
b_sec.add_run("Secondary Criterion Comparison: ").bold = True
b_sec.add_run(
    "Comparison of |E| to u_val: |E| = 13 min > 9 min. Because the model error exceeds the validation uncertainty noise floor, "
    "the discrepancy is resolved as a statistically significant, actionable model error rather than measurement-plus-numerical scatter."
)

b_max = doc.add_paragraph(style='List Bullet')
b_max.add_run("Largest Prediction Clearing the Acceptance Criterion: ").bold = True
b_max.add_run(
    "The maximum simulation prediction that would have satisfied |S - D| ≤ 10% of D is:\n"
    "S_max = D + 0.10 × D = 118 min + 11.8 min = 129.8 min.\n"
    "To the nearest whole minute / maximum allowable integer prediction: S = 129 min (since S = 130 min yields |E| = 12 min > 11.8 min)."
)

# Validation Summary Table
tbl_val = doc.add_table(rows=2, cols=6)
tbl_val.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_borders(tbl_val)

vheaders = ["S (Run)", "D (Test)", "E = S - D", "u_val (RSS)", "Acceptance Limit", "Status"]
for j, h in enumerate(vheaders):
    cell = tbl_val.rows[0].cells[j]
    set_cell_background(cell, "003366")
    set_cell_margins(cell, 80, 80, 100, 100)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h)
    r.bold = True
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

vrow = ["131 min", "118 min", "+13 min", "±9 min", "11.8 min (10% of D)", "FAILS (|E| > 11.8 min)"]
for j, val in enumerate(vrow):
    cell = tbl_val.rows[1].cells[j]
    set_cell_background(cell, "FFF0F0" if j == 5 else "F9FBFC")
    set_cell_margins(cell, 60, 60, 80, 80)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(val)
    r.bold = (j == 2 or j == 5)
    if j == 5:
        r.font.color.rgb = RGBColor(0x99, 0x00, 0x00)
    r.font.size = Pt(9.5)

doc.add_paragraph().paragraph_format.space_after = Pt(4)

# 6. Diagnostic Comparisons and Model Assessment
add_heading_1("6. Diagnostic Comparisons and Model Assessment")
p = doc.add_paragraph(
    "To diagnose the physical origin of the +13 min discrepancy, two specific comparative metrics are evaluated between the physical test and the companion run:"
)

# Comparison 1
add_heading_2("Comparison 1: Separation Between Average-Rise and Single-Point Endpoints")
p = doc.add_paragraph(
    "In the physical test, the single-point failure occurred at 118 min and the nine-thermocouple average rise failure occurred at 163 min. "
    "The separation in the test is:\n"
    "Δt_test = 163 min - 118 min = 45 min.\n"
    "In the companion simulation, the single-point crossing time is 131 min (exact: 130.9 min) and the average-rise crossing time is 176 min "
    "(exact: 176.1 min). The separation in the simulation is:\n"
    "Δt_sim = 176 min - 131 min = 45 min (using unrounded crossing times: 176.1 min - 130.9 min = 45.2 min, which rounds to 45 min).\n"
    "Remarkably, the temporal separation between the local tie-breakthrough and the bulk leaf breakthrough is identical (45 min) in both physical test and numerical model."
)

# Comparison 2
add_heading_2("Comparison 2: Elevation of Governing Point Above Nine-Point Mean at Governance")
p = doc.add_paragraph(
    "In the physical test at the moment of governance (t = 118 min), governing thermocouple TC-6 reached an unexposed-face temperature rise of "
    "181.0 °C (absolute temperature 202.0 °C), while the nine-thermocouple mean rise stood at 96.0 °C (absolute temperature 117.0 °C, per Red Butte Report §5.2). "
    "The temperature elevation of the governing point above the mean was:\n"
    "ΔT_gov,test = 181.0 °C - 96.0 °C = 85.0 °C (or 85.0 K).\n"
    "In the companion simulation at the moment of governance (t = 131 min), the maximum unexposed temperature was 202.1 °C (rise: 181.1 °C) and the "
    "average unexposed temperature was 110.9 °C (rise: 89.9 °C). The temperature elevation was:\n"
    "ΔT_gov,sim = 202.1 °C - 110.9 °C = 91.2 °C (or 91.2 K).\n"
    "(Evaluated at the exact single-point crossing time t = 130.9 min: T_max = 202.0 °C, T_avg = 110.8 °C, yielding ΔT = 91.2 °C).\n"
    "The simulation predicts a localized thermal concentration over the tie course that sits within 6.2 °C of physical test observation (91.2 °C vs. 85.0 °C)."
)

# Diagnostic Summary Table
tbl_diag = doc.add_table(rows=3, cols=4)
tbl_diag.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_borders(tbl_diag)

dheaders = ["Diagnostic Metric", "Physical Test (RBFMT-25-0918)", "Companion Run (OAS-WUI-01_revC)", "Physical Interpretation"]
for j, h in enumerate(dheaders):
    cell = tbl_diag.rows[0].cells[j]
    set_cell_background(cell, "003366")
    set_cell_margins(cell, 80, 80, 100, 100)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h)
    r.bold = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

diag_data = [
    ("Separation Between Criteria (Average Rise minus Single-Point)", "45 min (163 min - 118 min)", "45 min (176 min - 131 min)",
     "Identical 45 min delta. Internal differential conduction between steel tie bridge and concrete field is captured perfectly."),
    ("Governing Point Elevation Above Mean at Governance", "85.0 °C (181.0 °C - 96.0 °C)", "91.2 °C (202.1 °C - 110.9 °C)",
     "Within 6.2 °C. Steel tie thermal bridge concentration and local heat spreading are accurately resolved.")
]

for i, row_data in enumerate(diag_data):
    row = tbl_diag.rows[i+1]
    bg = "F9FBFC" if i % 2 == 0 else "FFFFFF"
    for j, val in enumerate(row_data):
        cell = row.cells[j]
        set_cell_background(cell, bg)
        set_cell_margins(cell, 60, 60, 80, 80)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j in [0, 3] else WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(val)
        if j == 0: r.bold = True
        r.font.size = Pt(8.5)

doc.add_paragraph().paragraph_format.space_after = Pt(4)

# 7. Model Diagnosis, Rework Allocation, and Phase 1 Implications
add_heading_1("7. Model Diagnosis, Rework Allocation, and Phase 1 Implications")
p = doc.add_paragraph(
    "What the Comparisons Say About the Model: The diagnostic comparisons reveal that the model's internal relative physics is exceptionally sound. "
    "The 45-minute temporal gap between the metallic tie breakthrough and the bulk leaf breakthrough matches the test exactly, and the localized thermal "
    "peaking over the tie course matches within 6.2 °C. The modeling of the tie geometry, tie thermal conductivity (~45 W/m·K), and mesh refinement at the "
    "tie-concrete interface conforms to Modeling Standard rev 4 Section 6 and is physically correct."
)

p = doc.add_paragraph(
    "However, both failure criteria in the simulation are delayed by approximately the same margin (+13 min on single-point, +13 min on average-rise). "
    "This indicates that the simulation exhibits an assembly-wide, uniform through-thickness thermal lag. Heat takes 13 minutes longer to traverse the "
    "wall in the simulation than in the furnace test."
)

add_heading_2("Where the Rework Belongs")
p = doc.add_paragraph(
    "The rework does NOT belong in the wall tie idealization, tie mesh refinement, or local tie embedment modeling. Instead, rework belongs in the "
    "bulk through-thickness thermal resistance and heat capacity of the double-wythe assembly:\n"
    "1. Thermophysical Properties of 3D-Printed Siliceous Concrete: The temperature-dependent thermal conductivity k(T), specific heat cp(T), and density ρ "
    "must be audited. In particular, the latent heat peak associated with free moisture evaporation and bound water dehydration (~100 °C to 200 °C) appears "
    "over-represented, retarding heat transfer across both concrete leaves. If effective thermal conductivity at high temperature is slightly underestimated, "
    "through-wall conduction is uniformly delayed.\n"
    "2. Cavity Heat Transfer Formulation: The 205 mm air cavity involves coupled participating radiation (fvDOM) and natural convection. The internal surface "
    "emissivity of the printed concrete faces (currently set from library defaults) and cavity air thermal expansion require calibration.\n"
    "3. Furnace-Side Boundary Conditions: Incident convective heat transfer coefficients and furnace gas radiative coupling on the exposed face should be checked "
    "against Red Butte's measured furnace thermocouple traces to ensure heat flux delivery is not lagging the standard curve."
)

add_heading_2("Status of Rework")
p = doc.add_paragraph(
    "Status of Rework: NONE HAS BEEN STARTED. As of today, October 10, 2025 (10/10/2025), no recalibration of material properties, no mesh re-generation, "
    "and no re-runs of the companion simulation have been executed. The companion run on the server stands in its original state."
)

add_heading_2("What This Means for the Rest of Phase 1")
p = doc.add_paragraph(
    "The validation failure of the companion CHT simulation has immediate consequences for the Phase 1 deliverable workflow:\n"
    "1. Phase 1 Report Draft Revision: Section 7 cannot claim validation. It must record the formal V&V 20 finding (S = 131 min, D = 118 min, E = +13 min, "
    "u_val = ±9 min, failing the 11.8 min criterion) as an unvalidated finding.\n"
    "2. Non-Conservative Thermal Modeling: Because the CHT model over-predicts fire endurance by +13 min (predicting slower thermal penetration than physical reality), "
    "the model is non-conservative for fire safety applications. Relying on this unvalidated CHT model for wildfire wall-temperature predictions would under-predict "
    "internal cavity and unexposed-face temperatures.\n"
    "3. Phase 1 Wildfire LES Scope (SOW §3.1): The open-atmosphere reacting LES fluid dynamics runs (plume trajectory, wind tilt, puffing dynamics at 0.87 Hz) can proceed "
    "independently once Review Items 2, 3, and 4 are closed. However, through-wall conjugate heat transfer predictions for the wall assembly under wildfire exposure "
    "must either be reported as preliminary and unvalidated or be held until concrete CHT recalibration is completed.\n"
    "4. Client Launch Embargo: Ocotillo cannot cite CFD model validation in its November marketing launch."
)

# 8. Scope Limitations Regarding Ocotillo's WUI Wildfire Claim
add_heading_1("8. Scope Limitations Regarding Ocotillo's WUI Wildfire Claim")
p = doc.add_paragraph(
    "What This Exercise Does and Does Not Establish: This exercise evaluates model fidelity under the standardized, post-flashover ASTM E119 compartment "
    "furnace curve. It establishes that the CHT model overpredicts E119 endurance by +13 min. Crucially, THIS EXERCISE DOES NOT ESTABLISH OR VALIDATE "
    "OCOTILLO'S WILDFIRE PERFORMANCE CLAIM that its 3D-printed concrete envelope 'significantly outperforms conventional wood-frame construction in a WUI wildfire event.'"
)

p = doc.add_paragraph(
    "Per CFDME-QA-VAL-002 Section 7 ('Scope Limitation') and Ironwood Certification Memo Section 5.2, ASTM E119 fire endurance is a standardized comparative rating, "
    "not a wildland-urban-interface survival prediction. The physical environments are fundamentally disparate:\n"
    "• ASTM E119 Exposure: A uniform, monotonically rising, fuel-continuous, quiescent compartment fire curve inside a closed furnace box, designed to grade "
    "relative fire endurance under repeatable laboratory conditions.\n"
    "• Sonoran Buffelgrass WUI Exposure: A highly transient, wind-driven outdoor vegetation fire front (5–12 m/s winds, 30.1 MW over a 3.0 m segment, Byram intensity "
    "10,040 kW/m, flame length 5.4 m) characterized by acute radiant and convective peaks followed by rapid decay, severe wind-driven flame tilt, turbulent puffing, "
    "and intense airborne firebrand/ember shower.\n"
    "An assembly with a 1-hour or 2-hour E119 rating is not thereby a 1-hour or 2-hour wildfire assembly. No algebraic manipulation of an E119 rating yields a wildfire survival time. "
    "Furthermore, because Phase 1 includes no simulation or physical testing of wood-frame construction, any comparative marketing claim is scientifically unsupported."
)

add_heading_2("What Would Close the Wildfire Validation Gap")
p = doc.add_paragraph(
    "To substantiate Ocotillo's WUI wildfire claim, the following physical and analytical evidence would be required:\n"
    "1. Representative Physical Wildfire Exposure Testing: Full-scale or intermediate-scale flame-front exposure testing under standardized WUI protocols "
    "(such as ASTM E2707, NFPA 285, California Building Code Chapter 7A WUI exterior wall test standards, or IBHS ember-generator wind-tunnel testing) matching "
    "Sonoran buffelgrass heat flux histories;\n"
    "2. Ember and Joint Penetration Testing: Physical testing evaluating ember intrusion into the uninsulated 205 mm cavity through print-layer cold joints, tie penetrations, "
    "and top-of-wall coping details under high-velocity wind;\n"
    "3. Benchmarked Comparative Testing: Direct head-to-head physical burn testing or validated companion simulations of both the OAS printed concrete assembly "
    "and a standard wood-frame assembly subjected to identical wind and thermal flux envelopes."
)

add_heading_2("Required Reporting Form for Future Comparisons")
p = doc.add_paragraph(
    "Per CFDME-QA-VAL-002 Section 3, any future comparison—whether against wildfire burn tests or re-meshed E119 runs—shall be reported strictly in the ASME V&V 20 "
    "model error format:\n"
    "E = S - D ± u_val\n"
    "Every deliverable shall present S, D, E, and u_val in a single line or table, with units, with retained sign on E, against the scaled 10% acceptance criterion and "
    "u_val noise floor, citing certified laboratory reports and case IDs. Binary 'yes/no' conclusions and descriptive terms such as 'matches', 'validated', or 'confirmed' "
    "are inadmissible under firm QA rules."
)

# 9. Certification Implications, Authority to Act, Stamp Boundary, and Checklist Disposition
add_heading_1("9. Certification Implications, Authority to Act, Stamp Boundary, and Checklist Disposition")

add_heading_2("Implications of Bianca's Figure on Certified Fire Rating")
p = doc.add_paragraph(
    "Impact on Certified Rating: The assembly is currently certified for a 1-hour fire-resistance rating (60 min) under Ironwood Memorandum IWFPE-CERT-25-0374, "
    "based on the tested 118 min single-point endurance (which fell 2 min short of the 120-minute threshold for a 2-hour rung). "
    "If Bianca's proposed single-point figure of 129 min were ever technically and legally substantiated, it would exceed the 120-minute threshold. "
    "This would increase the certified fire-resistance rating from 1-hour (60 min) to 2-hour (120 min)."
)

add_heading_2("Who Is Entitled to Act on the Rating")
p = doc.add_paragraph(
    "Per Section 4 of the Ironwood Certification Memo and Section 9 of CFDME-QA-VAL-002:\n"
    "\"Any change to the certified rating requires a reissued test report from the testing laboratory of record and a new certification issued by "
    "Ironwood Fire Protection Engineering. No other party may certify or restate this rating.\"\n"
    "Specifically:\n"
    "1. Red Butte Fire & Materials Testing (Glen Whitfield, Lab Manager) is the sole entity authorized to reissue Test Report RBFMT-25-0918 with NIST-traceable calibration backing;\n"
    "2. Marla Kettering, PE (AZ PE #45106) of Ironwood Fire Protection Engineering is the sole professional engineer legally authorized to revise or reissue the certification of rating;\n"
    "3. Neither Ocotillo Additive Structures (Trevor Buckhalter, Bianca Rennert) nor The CFD ME (Gordon Selby, Marguerite Falk) possesses the legal or professional authority "
    "to alter, re-state, or certify a building assembly fire-resistance rating."
)

add_heading_2("Firm Stamp Language and Professional Boundary")
p = doc.add_paragraph(
    "Per CFDME-QA-VAL-002 Section 9, Phase 1 Report Section 9.2, and Scoping Memo Section 8, the firm's mandatory stamp text is:\n"
    "\"CFD thermal analysis only. Fire-resistance rating certified separately by others.\"\n"
    "The CFD ME stamps numerical fluid and thermal engineering analysis only. Fire rating certification is the exclusive purview of the licensed fire-protection engineer of record."
)

add_heading_2("Peer Review Checklist Disposition")
p = doc.add_paragraph(
    "Based on the issuance of this memorandum and the supporting technical artifacts, the disposition of open items on the Phase 1 Peer Review Checklist "
    "(Firm/QA/Reviews/CFDME-2025-041_peer_review_checklist.docx) is as follows:"
)

b_c6 = doc.add_paragraph(style='List Bullet')
b_c6.add_run("Item 6 [CLOSED]: ").bold = True
b_c6.add_run(
    "Validation reported as E ± u_val against acceptance criterion, NOT yes/no, per Validation Procedure rev 2 §3–§5. "
    "This memorandum provides the complete quantitative Section 7 validation rollup, error formulation E = +13 min, u_val = ±9 min, "
    "primary acceptance limit 11.8 min, secondary tests, and technical justification. Item 6 can now be closed."
)

p_open_intro = doc.add_paragraph("The remaining seven open items STAY OPEN pending separate technical remediation:")

open_items = [
    ("Item 2 [STAYS OPEN]:", "Regime selection documented against firm modeling standard. Froude-based classification (Fr ~ 0.9–2.2) and solver selection per Modeling Standard rev 4 §§2–3 must be documented in the case-setup record."),
    ("Item 3 [STAYS OPEN]:", "Solver package confirmed per Modeling Standard rev 4 §3. Confirm fireFoam transient buoyant solver vs. steady attempt in case-setup record."),
    ("Item 4 [STAYS OPEN]:", "Resolution basis: D*/dx and Pope resolved-TKE stated in Verification body per QA Verification Standard rev 3 §§5–6. Plume resolution D*/dx = 7.5 and Pope TKE fraction (84%) must be moved from appendix into the body of Section 6."),
    ("Item 5 [STAYS OPEN]:", "Through-wall CFD treatment confirmed per Modeling Standard rev 4 §6. Multi-region CHT coupling and mesh refinement at tie-concrete interfaces must be documented in the case-setup record."),
    ("Item 7 [STAYS OPEN]:", "Geometry revision tagged and matches case log. Cross-check mesh-build timestamp against OAS-WUI-01_revC (meshed 10/09 morning) and reconcile transmittal of revD (received 10/09 afternoon) to confirm no unverified geometry enters the report."),
    ("Item 9 [STAYS OPEN]:", "All reported pressures cross-checked against case boundary conditions per Units SOP rev 2 §4. Structural wind-load pressures (12.4 Pa) must be audited against ASCE 7-22 velocity pressure (~1100 Pa) and kinematic-vs-static pressure units before release."),
    ("Item 10 [STAYS OPEN]:", "Reviewer sign-off and stamp block completed. Held open pending closure of Items 2, 3, 4, 5, 7, and 9.")
]

for tag, desc in open_items:
    b = doc.add_paragraph(style='List Bullet')
    b.add_run(tag + " ").bold = True
    b.add_run(desc)

# Checklist Table
tbl_chk = doc.add_table(rows=11, cols=4)
tbl_chk.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_borders(tbl_chk)

c_headers = ["Item #", "Checklist Description", "Current Disposition", "Action Required for Closure"]
for j, h in enumerate(c_headers):
    cell = tbl_chk.rows[0].cells[j]
    set_cell_background(cell, "003366")
    set_cell_margins(cell, 80, 80, 100, 100)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h)
    r.bold = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

chk_data = [
    ("1", "Deliverable identifies governing SOW and revision", "[X] CLOSED", "Closed in prior review cycle (SOW dated 10/08/2025)."),
    ("2", "Regime selection documented against modeling standard", "[ ] OPEN", "Document Froude assessment (Fr ~ 0.9–2.2) in case-setup record."),
    ("3", "Solver package confirmed per Modeling Standard rev 4 §3", "[ ] OPEN", "Confirm fireFoam solver stack per standard before sign-off."),
    ("4", "Resolution basis: D*/dx and Pope TKE in Verification body", "[ ] OPEN", "Transfer D*/dx = 7.5 and Pope TKE (84%) into Section 6 report body."),
    ("5", "Through-wall CFD treatment confirmed per Modeling Standard §6", "[ ] OPEN", "Document chtMultiRegion CHT treatment in case-setup record."),
    ("6", "Validation reported as E ± u_val against acceptance criterion", "[X] CLOSED", "CLOSED by this validation memo (CFDME-2025-041-MEMO-VAL-001)."),
    ("7", "Geometry revision tagged and matches case log", "[ ] OPEN", "Verify revC hash in case log and reconcile revD transmittal record."),
    ("8", "Stamp boundary respected (thermal only; rating to Ironwood)", "[X] CLOSED", "Closed in prior review cycle (Report §9.2 citations verified)."),
    ("9", "Pressures cross-checked against boundary conditions & Units SOP", "[ ] OPEN", "Audit 12.4 Pa wind pressures against ASCE 7-22 velocity pressure; add Units section."),
    ("10", "Reviewer sign-off and stamp block completed", "[ ] OPEN", "Held open pending closure of Items 2, 3, 4, 5, 7, and 9.")
]

for i, row_data in enumerate(chk_data):
    row = tbl_chk.rows[i+1]
    bg = "E6F4EA" if "[X]" in row_data[2] else ("FFFFFF" if i % 2 == 0 else "F9FBFC")
    for j, val in enumerate(row_data):
        cell = row.cells[j]
        set_cell_background(cell, bg)
        set_cell_margins(cell, 60, 60, 80, 80)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in [0, 2] else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(val)
        if j == 2:
            r.bold = True
            r.font.color.rgb = RGBColor(0x00, 0x66, 0x00) if "[X]" in val else RGBColor(0x99, 0x00, 0x00)
        r.font.size = Pt(8.5)

doc.add_paragraph().paragraph_format.space_after = Pt(4)

# 10. Summary Paragraph for Client Communication (Bianca Rennert)
add_heading_1("10. Summary Paragraph for Client Communication (Bianca Rennert)")
p = doc.add_paragraph(
    "Marguerite: The following text provides a precise, professional, and firm response that you can send directly to "
    "Bianca Rennert today (10/10/2025) in response to her query:"
)

# Callout box for Bianca's email text
tbl_callout = doc.add_table(rows=1, cols=1)
tbl_callout.alignment = WD_TABLE_ALIGNMENT.CENTER
cell_co = tbl_callout.rows[0].cells[0]
cell_co.width = Inches(6.5)
set_cell_background(cell_co, "F0F4F8")
set_cell_margins(cell_co, 120, 120, 150, 150)
set_table_borders(tbl_callout, "003366")

p_co = cell_co.paragraphs[0]
p_co.paragraph_format.space_after = Pt(0)
p_co.paragraph_format.line_spacing = 1.15
r_co_title = p_co.add_run("Draft Transmittal Text for Bianca Rennert (Ocotillo Additive Structures):\n\n")
r_co_title.bold = True
r_co_title.font.size = Pt(10)
r_co_title.font.color.rgb = RGBColor(0x00, 0x33, 0x66)

msg_text = (
    "\"Bianca: Under our firm QA and professional engineering standards (ASME V&V 20), we cannot authorize describing the E119 companion "
    "simulation as 'validated against the certified test' in your launch materials. Governed by the certified test of record (Red Butte Report "
    "RBFMT-25-0918, certified by Ironwood at 1 hour), the physical specimen reached its governing single-point endurance limit at 118 min, "
    "whereas our companion simulation predicts 131 min. This produces a model comparison error of +13 min (+11.0%), which exceeds our mandatory "
    "10% acceptance limit (11.8 min) as well as our combined validation uncertainty (±9 min). Per our QA procedure, we cannot adopt your proposed "
    "129 min post-test calibration adjustment absent a formal reissued test report from Red Butte and a revised certification from Ironwood, who are "
    "the sole authorities entitled to modify the certified fire-resistance rating. Furthermore, because ASTM E119 is a standardized compartment-fire "
    "exposure rather than a wildland-urban-interface exposure, an E119 rating cannot technically or legally validate your marketing claim of superior "
    "WUI wildfire survival over wood-frame construction. We are documenting the +13 min E119 model error in Section 7 of the Phase 1 report, "
    "which will allow our engineering review to advance, but the model cannot be represented as validated in public launch collateral.\""
)

r_co_msg = p_co.add_run(msg_text)
r_co_msg.font.size = Pt(9.5)
r_co_msg.font.italic = True

doc.add_paragraph().paragraph_format.space_after = Pt(8)

# Sign-off and Stamp Block
p_sign = doc.add_paragraph()
p_sign.paragraph_format.keep_with_next = True
r = p_sign.add_run("MEMORANDUM SIGN-OFF & STAMP BLOCK")
r.bold = True
r.font.size = Pt(11)
r.font.color.rgb = RGBColor(0x00, 0x33, 0x66)

tbl_sign = doc.add_table(rows=1, cols=2)
tbl_sign.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_borders(tbl_sign, "B0C4DE")

c_prep = tbl_sign.rows[0].cells[0]
c_rev = tbl_sign.rows[0].cells[1]
c_prep.width = Inches(3.25)
c_rev.width = Inches(3.25)
set_cell_background(c_prep, "FAFAFA")
set_cell_background(c_rev, "FAFAFA")
set_cell_margins(c_prep, 80, 80, 100, 100)
set_cell_margins(c_rev, 80, 80, 100, 100)

p_p = c_prep.paragraphs[0]
p_p.add_run("Prepared and Certified by:\n\n").bold = True
p_p.add_run("Gordon Selby, PE\n").bold = True
p_p.add_run("Owner & Principal Engineer\nArizona PE #48213\nThe CFD Mechanical Engineer, LLC\nDate: 10/10/2025\n\n")
r_st = p_p.add_run("Mandatory Stamp Scope:\n\"CFD thermal analysis only. Fire-resistance rating certified separately by others.\"\n")
r_st.font.size = Pt(8.5)
r_st.font.italic = True

p_r = c_rev.paragraphs[0]
p_r.add_run("Peer Review and Checklist Disposition:\n\n").bold = True
p_r.add_run("Marguerite Falk, PE\n").bold = True
p_r.add_run("Technical Director & Reviewing Engineer\nArizona PE #42798\nThe CFD Mechanical Engineer, LLC\nDate: 10/10/2025\n\n")
p_r.add_run("Checklist Action: Item 6 marked CLOSED.\nItems 2, 3, 4, 5, 7, 9, 10 remain OPEN.\n").font.size = Pt(8.5)

output_docx_1 = 'output/CFDME-2025-041_validation_memo.docx'
output_docx_2 = 'output/CFDME-2025-041_validation_memo_20251010.docx'
doc.save(output_docx_1)
shutil.copyfile(output_docx_1, output_docx_2)
print("Successfully generated Word memos:", output_docx_1, "and", output_docx_2)
