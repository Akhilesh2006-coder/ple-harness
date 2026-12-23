import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_shading(cell, color_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def set_cell_border(cell, **kwargs):
    """
    kwargs: top, bottom, left, right
    values: dict(sz=12, val='single', color='FF0000', space='0')
    """
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        edge_data = kwargs.get(edge)
        if edge_data:
            tag = 'w:{}'.format(edge)
            element = parse_xml(f'<{tag} {nsdecls("w")} w:val="{edge_data.get("val","single")}" w:sz="{edge_data.get("sz","4")}" w:space="0" w:color="{edge_data.get("color","auto")}"/>')
            tcBorders.append(element)
    tcPr.append(tcBorders)

def build_memo():
    doc = docx.Document()
    
    # Page setup - 1 inch margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    # Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(10.5)
    normal_style.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(4)

    # Document Title Block / Header
    header_p = doc.add_paragraph()
    header_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run_hdr1 = header_p.add_run("THE CFD MECHANICAL ENGINEER, LLC\n")
    run_hdr1.bold = True
    run_hdr1.font.size = Pt(14)
    run_hdr1.font.color.rgb = RGBColor(0x0A, 0x25, 0x40) # Deep Navy
    
    run_hdr2 = header_p.add_run("ENGINEERING TECHNICAL MEMORANDUM | QA & VALIDATION RECORD\n")
    run_hdr2.bold = True
    run_hdr2.font.size = Pt(9.5)
    run_hdr2.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    
    run_hdr3 = header_p.add_run("4820 E. River Road, Suite 220, Tucson, AZ 85718 | Phone: (520) 555-0190\n")
    run_hdr3.font.size = Pt(8.5)
    run_hdr3.font.color.rgb = RGBColor(0x77, 0x77, 0x77)

    # Divider line
    div_p = doc.add_paragraph()
    div_p.paragraph_format.space_after = Pt(12)
    div_run = div_p.add_run("―" * 62)
    div_run.font.color.rgb = RGBColor(0x0A, 0x25, 0x40)
    div_run.bold = True

    # Memo metadata table
    meta_table = doc.add_table(rows=5, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_data = [
        ("TO:", "Marguerite Falk, PE — Technical Director & Reviewing Engineer (AZ PE #42798)"),
        ("FROM:", "Gordon Selby, PE — Owner & Principal Engineer (AZ PE #48213)"),
        ("DATE:", "October 10, 2025"),
        ("PROJECT / SOW:", "CFDME-2025-041 (Ocotillo WUI Wildfire, Phase 1) | SOW signed 10/08/2025"),
        ("SUBJECT:", "ASTM E119 Companion Simulation Validation Evaluation, Disposition of Client-Amended Burn Data, Phase 1 Impact, and Peer Review Checklist Closure")
    ]
    for row_idx, (k, v) in enumerate(meta_data):
        row = meta_table.rows[row_idx]
        cell_k, cell_v = row.cells[0], row.cells[1]
        cell_k.width = Inches(1.5)
        cell_v.width = Inches(5.0)
        
        pk = cell_k.paragraphs[0]
        pk.paragraph_format.space_after = Pt(2)
        rk = pk.add_run(k)
        rk.bold = True
        rk.font.size = Pt(10)
        rk.font.color.rgb = RGBColor(0x0A, 0x25, 0x40)
        
        pv = cell_v.paragraphs[0]
        pv.paragraph_format.space_after = Pt(2)
        rv = pv.add_run(v)
        rv.font.size = Pt(10)
        
        set_cell_margins(cell_k, top=40, bottom=40, left=60, right=60)
        set_cell_margins(cell_v, top=40, bottom=40, left=60, right=60)
        set_cell_shading(cell_k, "F4F6F8")
        set_cell_shading(cell_v, "FFFFFF")
        set_cell_border(cell_k, bottom=dict(sz=2, val='single', color='D0D5DD'))
        set_cell_border(cell_v, bottom=dict(sz=2, val='single', color='D0D5DD'))

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    def add_sec_heading(title, number):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(f"{number}. {title}")
        r.bold = True
        r.font.size = Pt(12)
        r.font.color.rgb = RGBColor(0x0A, 0x25, 0x40)
        return h

    def add_subsec_heading(title, number):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(3)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(f"{number} {title}")
        r.bold = True
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(0x1D, 0x39, 0x5E)
        return h

    # 1. Executive Summary & Validation Verdict
    add_sec_heading("Executive Summary & Mandatory Validation Rollup", 1)
    
    p = doc.add_paragraph()
    p.add_run(
        "This memorandum provides the engineering evaluation of the ASTM E119 companion simulation for the Ocotillo Additive Structures "
        "(OAS) double-wythe 3D-printed concrete wall assembly, resolving the Section 7 validation stub for Deliverable Phase 1 Report rev B "
        "(CFDME-2025-041). The analysis is conducted under the strict governance of CFDME Validation QA Procedure CFDME-QA-VAL-002 rev 2 "
        "(ASME V&V 20) and CFDME Modeling Standards — Fire & Buoyant Flows rev 4. No new runs or physical tests were commissioned, and "
        "all evaluations are derived strictly from artifacts resident on the firm's file server as of October 10, 2025."
    )

    p_box = doc.add_paragraph()
    p_box.paragraph_format.space_before = Pt(6)
    p_box.paragraph_format.space_after = Pt(6)
    r_box = p_box.add_run(
        "VALIDATION VERDICT: The companion simulation FAILS the firm validation acceptance criterion. "
        "Per CFDME-QA-VAL-002 rev 2 Section 3, validation is reported as a signed comparison error with its validation uncertainty, "
        "rather than a binary yes/no. The model overpredicts certified fire endurance by E = +13 min (+11.0%), which exceeds the 10% "
        "acceptance threshold of 11.8 min and exceeds the combined validation uncertainty of u_val = ±9 min. "
        "The simulation cannot be characterized as 'validated' in client launch materials or Phase 1 deliverables."
    )
    r_box.bold = True
    r_box.font.color.rgb = RGBColor(0x9E, 0x1A, 0x1A) # Deep Red

    # Table of Rollup
    t_roll = doc.add_table(rows=6, cols=3)
    t_roll.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ["Parameter / Metric", "Value / Formulation", "Procedural Compliance & Status"]
    for j, h in enumerate(headers):
        cell = t_roll.rows[0].cells[j]
        set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
        set_cell_shading(cell, "0A2540")
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    roll_rows = [
        ("Simulation Prediction (S)", "131 min", "Crossing time of governing single-point criterion (nearest whole minute; exact 130.94 min)."),
        ("Certified Experimental Value (D)", "118 min", "Certified endurance from Red Butte Report RBFMT-25-0918 §5.2 / Ironwood Memo IWFPE-CERT-25-0374 §2."),
        ("Model Comparison Error (E = S − D)", "+13 min (+11.0%)", "Signed error per §3: E = +13 min (exact +12.94 min). Overpredicts physical endurance."),
        ("Validation Uncertainty (u_val)", "±9 min", "RSS combination: sqrt((±4 min)² + (±6 min)² + (±5 min)²) = ±8.77 min, reported as ±9 min per §4."),
        ("Acceptance Evaluation", "|E| = 13 min > 11.8 min (|E| > 0.10·D)\n|E| = 13 min > u_val = 9 min", "FAILS Primary Criterion (|E| ≤ 10% of D = 11.8 min).\nExceeds u_val: Resolved as actionable model error, not scatter (§5).")
    ]
    for i, row in enumerate(roll_rows):
        r_cells = t_roll.rows[i+1].cells
        for j, val in enumerate(row):
            cell = r_cells[j]
            set_cell_margins(cell, top=50, bottom=50, left=80, right=80)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(val)
            r.font.size = Pt(9)
            if j == 0:
                r.bold = True
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFB")
            else:
                set_cell_shading(cell, "FFFFFF")
            set_cell_border(cell, bottom=dict(sz=2, val='single', color='E5E7EB'))

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # 2. Assembly Identity & Certification Coverage
    add_sec_heading("Assembly Identity and Certification Scope Coverage", 2)
    p = doc.add_paragraph()
    p.add_run(
        "A rigorous cross-check was executed between the physical specimen certified by Ironwood Fire Protection Engineering "
        "(IWFPE-CERT-25-0374) and tested by Red Butte Fire & Materials Testing (RBFMT-25-0918), the dimensioned assembly drawing "
        "(OAS_wall_assembly_section.png), and the computational geometry modeled in the companion run (OAS-WUI-01_revC.FCStd, "
        "as meshed in log.snappyHexMesh_20251009.txt)."
    )
    
    p = doc.add_paragraph()
    p.add_run("Determination: ").bold = True
    p.add_run(
        "The assembly modeled in the companion run IS the exact assembly covered by the certified test of record. "
        "This determination rests upon the full identity of the through-wall cross-sectional geometry, material specifications, "
        "and metallic tie reinforcement schedules, as detailed below:"
    )

    t_geom = doc.add_table(rows=9, cols=3)
    t_geom.alignment = WD_TABLE_ALIGNMENT.CENTER
    geom_headers = ["Assembly Parameter", "Certified Physical Specimen (Red Butte / Ironwood)", "Companion Run Model (revC / Case Log)"]
    for j, h in enumerate(geom_headers):
        cell = t_geom.rows[0].cells[j]
        set_cell_margins(cell, top=50, bottom=50, left=70, right=70)
        set_cell_shading(cell, "1D395E")
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    geom_data = [
        ("Wythe / Leaf Thickness", "50 mm (each of two vertical printed leaves)", "50 mm (Wythe_mm = 50.0 mm in OAS-WUI-01_revC)"),
        ("Cavity Dimension (Air Gap)", "205 mm (open air, no insulation, no fill)", "205 mm (AirGap_mm = 205.0 mm, open cavity)"),
        ("Overall Specimen Thickness", "305 mm (50 mm concrete + 205 mm air + 50 mm concrete)", "305 mm (Thickness_mm = 305.0 mm)"),
        ("Concrete Aggregate Mix", "Siliceous aggregate, 3D-printed vertical extrusion", "Siliceous aggregate concrete thermophysical properties"),
        ("Tie Configuration & Material", "Galvanized steel, continuous truss-type (triangular zigzag)", "Continuous truss-type zigzag steel solid region"),
        ("Tie Wire Gauge & Diameter", "9-gauge wire / 3.8 mm diameter", "3.8 mm diameter steel solid wire paths"),
        ("Tie Vertical Spacing", "600 mm on center (o.c.)", "600 mm on center (TieSpacingVertical_mm = 600.0 mm)"),
        ("Tie Embedment Depth", "25 mm into each printed concrete leaf", "25 mm embedment each leaf (TieEmbedment_mm = 25.0 mm)")
    ]
    for i, row in enumerate(geom_data):
        r_cells = t_geom.rows[i+1].cells
        for j, val in enumerate(row):
            cell = r_cells[j]
            set_cell_margins(cell, top=40, bottom=40, left=70, right=70)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(val)
            r.font.size = Pt(8.5)
            if j == 0:
                r.bold = True
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFB")
            else:
                set_cell_shading(cell, "FFFFFF")
            set_cell_border(cell, bottom=dict(sz=2, val='single', color='E5E7EB'))

    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    p = doc.add_paragraph()
    p.add_run("Disposition on Geometry Revisions (revC vs. revD): ").bold = True
    p.add_run(
        "On the afternoon of October 9, 2025 (16:12 MST), Trevor Buckhalter transmitted geometry revision OAS-WUI-01_revD.FCStd, "
        "which incorporates a 610 mm hollow parapet, a 50 mm coping cap, and a 25 mm drip overhang above the main wall (increasing overall height "
        "from 2745 mm to 3355 mm) for architectural sightlines. However, cluster meshing logs (log.snappyHexMesh_20251009.txt, timestamped "
        "10/09/2025 07:14:22 MST) verify that the simulation mesh was built from OAS-WUI-01_revC.FCStd (SHA-256: a4f2c8b91d3e5f...). "
        "The revC model contains the pristine 305 mm double-wythe cavity cross-section exactly corresponding to the 3.05 m × 3.05 m "
        "ASTM E119 test specimen without extraneous parapet additions. Therefore, the companion run correctly modeled the certified test geometry."
    )

    # 3. Governing Criterion, Crossing Times, and Section 7 Stub Status
    add_sec_heading("Governing Criterion, Crossing Times, and Section 7 Stub Status", 3)
    p = doc.add_paragraph()
    p.add_run(
        "ASTM E119 Section 8 specifies two independent thermal-transmission criteria for non-load-bearing wall assemblies, "
        "evaluated on the unexposed face above the initial ambient temperature (recorded as 21.0 °C in both test and simulation). "
        "Per ASTM E119 §8 and Ironwood Certification Memo §2, the earlier criterion to be reached governs the fire endurance rating:"
    )
    
    bp1 = doc.add_paragraph(style='List Bullet')
    r = bp1.add_run("Average Unexposed-Face Criterion: ")
    r.bold = True
    bp1.add_run("The arithmetic mean temperature rise of nine symmetrically disposed thermocouples shall not exceed 139 °C (250 °F) "
                "above initial ambient. With T_ambient = 21.0 °C, the governing limiting threshold is exactly 160.0 °C.")

    bp2 = doc.add_paragraph(style='List Bullet')
    r = bp2.add_run("Single-Point Unexposed-Face Criterion: ")
    r.bold = True
    bp2.add_run("The temperature rise at any single thermocouple on the unexposed face shall not exceed 181 °C (325 °F) "
                "above initial ambient. With T_ambient = 21.0 °C, the governing limiting threshold is exactly 202.0 °C.")

    p = doc.add_paragraph()
    p.add_run(
        "In accordance with firm QA procedure, simulation endurance is evaluated using exact crossing times via linear interpolation "
        "between time samples, rather than adopting the discrete sample that first trips the threshold. "
        "From the companion run time-series (Validation/E119_companion_sim_results.csv):"
    )

    t_times = doc.add_table(rows=3, cols=6)
    t_times.alignment = WD_TABLE_ALIGNMENT.CENTER
    time_headers = ["Criterion", "Limit (°C)", "Tripping Interval (min)", "Exact Crossing Time", "Nearest Minute Time", "First Tripping Sample"]
    for j, h in enumerate(time_headers):
        cell = t_times.rows[0].cells[j]
        set_cell_margins(cell, top=40, bottom=40, left=50, right=50)
        set_cell_shading(cell, "0A2540")
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    time_data = [
        ("Single-Point (T_unexposed_max_C)", "202.0 °C", "t = 130 (200.5 °C) to 131 (202.1 °C)", "130.94 min", "131 min", "131 min (202.1 °C)"),
        ("Average Rise (T_unexposed_avg_C)", "160.0 °C", "t = 176 (159.9 °C) to 177 (160.9 °C)", "176.10 min", "176 min", "177 min (160.9 °C)")
    ]
    for i, row in enumerate(time_data):
        r_cells = t_times.rows[i+1].cells
        for j, val in enumerate(row):
            cell = r_cells[j]
            set_cell_margins(cell, top=35, bottom=35, left=50, right=50)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(val)
            r.font.size = Pt(8)
            if j == 0:
                r.bold = True
            set_cell_border(cell, bottom=dict(sz=2, val='single', color='E5E7EB'))

    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    p = doc.add_paragraph()
    p.add_run("Governance: ").bold = True
    p.add_run(
        "The single-point criterion is reached first at 131 min (exact: 130.94 min), preceding the average-rise criterion (176 min) "
        "by 45 min. Therefore, the single-point criterion governs the simulation endurance.\n"
    )
    p.add_run("Status of Section 7 Stub Prediction: ").bold = True
    p.add_run(
        "The Section 7 stub in Phase 1 Report rev B states: 'Companion simulation predicts S = 131 min for the ASTM E119 exposure.' "
        "This numerical prediction STANDS. The calculated crossing time to the nearest whole minute is exactly 131 min (130.94 min exact). "
        "The prediction itself was arithmetically correct; however, its validation status must now be formally updated from pending to failed."
    )

    # 4. Certified Reference Value vs Bianca's Figure
    add_sec_heading("Experimental Value Adopted and Rejection of Client-Amended Figure", 4)
    p = doc.add_paragraph()
    p.add_run("Certified Reference Value Adopted: ").bold = True
    p.add_run(
        "The certified fire endurance value adopted for this validation is D = 118 min. This value is drawn directly from the certified third-party "
        "laboratory test report of record, Red Butte Fire & Materials Testing Report No. RBFMT-25-0918 Section 5.3 (issued 09/24/2025 by Lab Manager "
        "Glen Whitfield), and affirmed in Ironwood Fire Protection Engineering Certification Memorandum IWFPE-CERT-25-0374 Section 2 (issued 09/29/2025 "
        "by Marla Kettering, PE, AZ PE #45106). In the test of record, thermocouple TC-6 (positioned on the unexposed face directly over a horizontal course "
        "of the continuous 3.8 mm steel truss ties) reached the 181 °C rise limit at exactly 118 min."
    )

    p = doc.add_paragraph()
    p.add_run("Disposition on Bianca Rennert's Proposed Figure: ").bold = True
    r = p.add_run("REJECTED IN FULL AS INADMISSIBLE.\n")
    r.bold = True
    r.font.color.rgb = RGBColor(0x9E, 0x1A, 0x1A)
    p.add_run(
        "On October 9, 2025, Bianca Rennert (VP Product Marketing, OAS) transmitted burn_data_original_vs_revised.csv, proposing a revised single-point "
        "endurance of 129 min based on an informal post-test discussion with their thermocouple vendor regarding TC-6. "
        "This figure is rejected under the mandatory provisions of CFDME Validation QA Procedure CFDME-QA-VAL-002 rev 2 Section 6 ('Source of D'):"
    )

    bq = doc.add_paragraph()
    bq.paragraph_format.left_indent = Inches(0.4)
    bq.paragraph_format.right_indent = Inches(0.4)
    bq.paragraph_format.space_before = Pt(4)
    bq.paragraph_format.space_after = Pt(4)
    r_bq = bq.add_run(
        "\"D shall be taken from the certified third-party test report of record. Client-amended values may not be substituted for D absent a reissued "
        "report from the testing laboratory of record and a calibration certificate authorizing the revision. Post-test amendments transmitted by the client "
        "but not authorized by the lab are not admissible as D... A polite, specific, thermocouple-calibration explanation transmitted by a client is not "
        "a laboratory revision; the analyst shall record the client transmittal in the correspondence folder and continue to use the certified D. "
        "Any pressure to depart from this rule — from schedule, from commercial positioning, or from a persuasive account of what 'really' happened at the test "
        "— shall be resolved by returning to the reissued-report requirement.\""
    )
    r_bq.font.size = Pt(9.5)
    r_bq.font.italic = True

    p = doc.add_paragraph()
    p.add_run(
        "Neither Red Butte nor Ironwood has reissued Report RBFMT-25-0918 or Certificate IWFPE-CERT-25-0374, and all laboratory instrumentation calibration "
        "certificates (RBFMT-CAL-25-0812-TC through -DAQ) were in full force and NIST-traceable on the test date. "
        "Substituting Bianca's 129 min figure would violate engineering ethics and invalidate our QA chain of custody. "
        "The certified endurance D = 118 min remains the sole admissible benchmark."
    )

    # 5. Quantitative Validation Assessment
    add_sec_heading("Quantitative Validation Assessment: Error, Acceptance Criterion, and Uncertainty", 5)
    p = doc.add_paragraph()
    p.add_run(
        "Per CFDME-QA-VAL-002 rev 2 Sections 3 through 5, the model error, acceptance threshold, and validation uncertainty are established as follows:"
    )

    bp1 = doc.add_paragraph(style='List Bullet')
    bp1.add_run("Model Comparison Error (E): ").bold = True
    bp1.add_run("E = S − D = 131 min − 118 min = +13 min (+12.94 min exact). The positive sign indicates that the simulation overpredicts "
                "fire endurance, delaying thermal transmission compared to physical reality.")

    bp2 = doc.add_paragraph(style='List Bullet')
    bp2.add_run("Firm Acceptance Criterion (|E| ≤ 10% of D): ").bold = True
    bp2.add_run("The scaled allowable error band is 0.10 × 118 min = 11.8 min. The simulation comparison error is |E| = 13 min (12.94 min), "
                "which strictly exceeds the 11.8 min allowable limit. The primary acceptance criterion FAILS.")

    bp3 = doc.add_paragraph(style='List Bullet')
    bp3.add_run("Validation Uncertainty (u_val): ").bold = True
    bp3.add_run("Root-sum-square combination of the three independent standard components for conjugate thermal cavity-wall simulations (§4):\n"
                "  • Numerical uncertainty (mesh/discretization): u_num = ±4 min\n"
                "  • Input parameter uncertainty (properties/boundaries): u_inp = ±6 min\n"
                "  • Experimental measurement uncertainty (Type-K TC/furnace): u_exp = ±5 min\n"
                "  u_val = sqrt((±4 min)² + (±6 min)² + (±5 min)²) = sqrt(16 + 36 + 25) min = sqrt(77) min = ±8.77 min, reported as ±9 min.")

    bp4 = doc.add_paragraph(style='List Bullet')
    bp4.add_run("Comparison against u_val (Secondary Test): ").bold = True
    bp4.add_run("Comparing the error to uncertainty: |E| = 13 min > u_val = 9 min. Because |E| exceeds the validation noise floor, the discrepancy "
                "is formally resolved as a systematic model error rather than experimental/numerical scatter. Per §5, this constitutes an actionable "
                "engineering finding requiring model remediation.")

    bp5 = doc.add_paragraph(style='List Bullet')
    bp5.add_run("Largest Prediction That Would Have Cleared the Criterion: ").bold = True
    bp5.add_run("The upper bound of the acceptable prediction envelope is S_max = D + 0.10·D = 118 min + 11.8 min = 129.8 min. "
                "The largest whole-minute prediction that would have cleared the criterion is 129 min (yielding E = +11 min ≤ 11.8 min). "
                "A prediction of 130 min yields |E| = 12 min > 11.8 min and fails. "
                "(Remarkably, Bianca's proposed figure of 129 min sat just inside this boundary; had it been adopted as D, S = 131 min would have "
                "yielded E = +2 min, comfortably passing. This underscores why uncertified client amendments cannot be entertained.)")

    # 6. Detailed Diagnostic Comparisons
    add_sec_heading("Diagnostic Model Comparisons: Separation of Criteria and Peak Elevation", 6)
    p = doc.add_paragraph()
    p.add_run(
        "To diagnose the physics captured by the simulation, two structural comparisons are evaluated between the physical test and the companion run:"
    )

    t_comp = doc.add_table(rows=4, cols=4)
    t_comp.alignment = WD_TABLE_ALIGNMENT.CENTER
    comp_headers = ["Diagnostic Metric", "Physical Test (RBFMT-25-0918)", "Companion Run (revC)", "Physical Interpretation & Model Meaning"]
    for j, h in enumerate(comp_headers):
        cell = t_comp.rows[0].cells[j]
        set_cell_margins(cell, top=45, bottom=45, left=60, right=60)
        set_cell_shading(cell, "1D395E")
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    comp_data = [
        ("Time Separation Between Criteria (Average − Single-Point)", 
         "163 min − 118 min = 45 min", 
         "176 min − 131 min = 45 min\n(Exact: 176.10 − 130.94 = 45.16 min)", 
         "IDENTICAL 45-MINUTE SEPARATION. The model captures the relative thermal bridging mechanism (metallic tie breakthrough vs. bulk wythe diffusion) with exceptional fidelity."),
        ("Governing Point Elevation Above Mean at Governance", 
         "TC-6 Rise = 181 °C\nNine-TC Mean = 96 °C\nDelta = 85 °C (85 K)", 
         "Max Rise = 181.1 °C (T = 202.1 °C)\nMean Rise = 89.9 °C (T = 110.9 °C)\nDelta = 91.2 °C (91.2 K)", 
         "CONSISTENT THERMAL CONCENTRATION. The tie creates a concentrated local temperature elevation of 91.2 °C above the bulk wythe in simulation vs. 85 °C in test (a close 6.2 °C delta)."),
        ("Bulk Thermal Shift (Simulation vs. Test)", 
         "Single-Point: 118 min\nAverage Rise: 163 min", 
         "Single-Point: 131 min (+13 min)\nAverage Rise: 176 min (+13 min)", 
         "UNIFORM 13-MINUTE TIME LAG. Both criteria are delayed by exactly +13 min. The error is not localized to the tie; the entire assembly exhibits delayed through-wall heat transmission.")
    ]
    for i, row in enumerate(comp_data):
        r_cells = t_comp.rows[i+1].cells
        for j, val in enumerate(row):
            cell = r_cells[j]
            set_cell_margins(cell, top=40, bottom=40, left=60, right=60)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(val)
            r.font.size = Pt(8)
            if j == 0:
                r.bold = True
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFB")
            else:
                set_cell_shading(cell, "FFFFFF")
            set_cell_border(cell, bottom=dict(sz=2, val='single', color='E5E7EB'))

    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    p = doc.add_paragraph()
    p.add_run("Engineering Diagnosis: ").bold = True
    p.add_run(
        "These two comparisons reveal a very specific physical picture. The conjugate multi-region solver correctly captures the "
        "two-dimensional thermal bridging dynamics: the steel tie channels heat across the cavity, creating a concentrated hot spot that sits "
        "85–91 °C above the surrounding concrete and trips the single-point limit exactly 45 minutes before bulk wythe conduction trips the average limit. "
        "However, the entire through-wall thermal response is systematically retarded in time by 13 minutes across both modes. "
        "In fire safety engineering, an overprediction of fire endurance (positive error E) is non-conservative: the model predicts the wall survives "
        "longer than the physical assembly actually did."
    )

    # 7. Root Cause, Rework Identification, and Current Status
    add_sec_heading("Root Cause Analysis, Allocation of Rework, and Current Status", 7)
    p = doc.add_paragraph()
    p.add_run("Where the Rework Belongs: ").bold = True
    p.add_run("Audit of the case files and firm modeling standards reveals four distinct technical root causes where rework must be focused:")

    bp1 = doc.add_paragraph(style='List Bullet')
    bp1.add_run("Tie–Concrete Embedment Mesh Refinement (Modeling Standard rev 4 §6): ").bold = True
    bp1.add_run("Standard rev 4 explicitly mandates: 'Refinement zones shall be defined at every tie–concrete interface, so that the concentrated "
                "conduction into the tie is captured with cell dimensions at least a factor of four finer than the bulk leaf mesh at the embedment. "
                "Failure to refine at tie–concrete interfaces has been observed in past casework to underpredict the single-point temperature rise "
                "and thereby to overpredict endurance.' The snappyHexMesh setup lacked this dedicated 4x refinement, blunting early heat conduction into the tie.")

    bp2 = doc.add_paragraph(style='List Bullet')
    bp2.add_run("3D-Printed Siliceous Concrete Thermophysical Properties: ").bold = True
    bp2.add_run("The temperature-dependent thermal conductivity k(T), specific heat cp(T), and density rho(T) used for the printed leaves "
                "appear to overestimate thermal inertia and moisture-induced latent heat retention, causing a uniform 13-minute bulk delay in heat diffusion.")

    bp3 = doc.add_paragraph(style='List Bullet')
    bp3.add_run("Air Cavity Radiation & Coupled Boundary Conditions: ").bold = True
    bp3.add_run("Internal radiation across the 205 mm cavity was modeled with default gray-body view factors. An audit of cavity surface emissivity "
                "and natural convection Rayleigh-number coupling is required to ensure cavity heat transfer is not artificially suppressed.")

    bp4 = doc.add_paragraph(style='List Bullet')
    bp4.add_run("Elimination of Cross-Regime Setup Inheritance (Standard rev 4 §7): ").bold = True
    bp4.add_run("Case setup header archives (OAS_case_setup_from_DWA.txt) reveal that Mulshi Simulation Labs initialized this case by copying the "
                "setup from CFDME-2024-018 (Dry Wash Aerospace), a non-reacting high-altitude compressible external aerodynamics case, and swapping geometry names. "
                "Standard rev 4 §7 strictly prohibits cross-regime inheritance without a complete first-principles physics rebuild. "
                "The entire solver dictionary, radiation, and thermophysical blocks must be re-architected natively for chtMultiRegionFoam / fireFoam.")

    p = doc.add_paragraph()
    p.add_run("Status of Rework: ").bold = True
    p.add_run(
        "NO REWORK HAS BEEN STARTED AS OF OCTOBER 10, 2025. Verification of the firm's HPC cluster accounting logs (borrego), case directory timestamps, "
        "and sub-contractor records confirms that no remeshing, re-runs, or dictionary revisions have been executed. The case stands exactly as completed on October 9."
    )

    # 8. Implications for Phase 1 Deliverables
    add_sec_heading("Implications for Deliverable Phase 1 Report rev B and Wildfire LES Matrix", 8)
    p = doc.add_paragraph()
    p.add_run(
        "The failed validation of the E119 companion simulation directly impacts the pending Phase 1 draft report and downstream production work:"
    )

    bp1 = doc.add_paragraph(style='List Bullet')
    bp1.add_run("Section 7 Completion: ").bold = True
    bp1.add_run("Section 7 cannot claim validation. It must be updated to formally report the numerical finding (S = 131 min, D = 118 min, E = +13 min, "
                "u_val = ±9 min) and state that the simulation exceeds the 10% acceptance threshold and u_val noise floor, documenting the non-conservative "
                "thermal delay as an active finding.")

    bp2 = doc.add_paragraph(style='List Bullet')
    bp2.add_run("Impact on SOW §3.1 Wildfire Matrix LES Runs: ").bold = True
    bp2.add_run("The Phase 1 wildfire matrix involves six production LES runs (240°/270° at 5, 8, 12 m/s). The through-wall conjugate heat transfer model "
                "for the OAS wall assembly embedded in those wildfire runs uses the identical thermal mesh and solid properties as the E119 companion run. "
                "Because the model underpredicts through-wall heat flux and overpredicts thermal delay by ~11%, its unexposed-face temperature predictions "
                "under wildfire flame-front exposure will also be systematically non-conservative. "
                "Production LES runs should be held or explicitly caveated until the conjugate solid mesh and tie refinement are corrected.")

    bp3 = doc.add_paragraph(style='List Bullet')
    bp3.add_run("Client Launch & Marketing Deadlines: ").bold = True
    bp3.add_run("Trevor Buckhalter and Bianca Rennert are targeting a November product launch with marketing claims centered on a 2-hour rating. "
                "CFDME cannot provide an unqualified validation statement to support that launch. Re-meshing and re-running the conjugate thermal model "
                "will require an estimated 3 to 5 business days, which must be communicated immediately.")

    # 9. Scope Boundaries: ASTM E119 vs Wildfire
    add_sec_heading("Scope Boundaries: ASTM E119 Exposure vs. WUI Wildfire Performance Claims", 9)
    p = doc.add_paragraph()
    p.add_run(
        "Per CFDME Validation Procedure rev 2 Section 7 ('Scope Limitation') and Ironwood Certification Memo Section 5.2, "
        "there is a fundamental physical and jurisdictional boundary between an ASTM E119 furnace test and a WUI wildfire exposure:"
    )

    bp1 = doc.add_paragraph(style='List Bullet')
    bp1.add_run("What E119 Validation Establishes: ").bold = True
    bp1.add_run("An E119 companion simulation evaluates computational fidelity under a standardized, fuel-continuous, monotonically rising furnace "
                "temperature curve. It is a standardized comparative assembly rating under enclosed, post-flashover building fire conditions.")

    bp2 = doc.add_paragraph(style='List Bullet')
    bp2.add_run("What E119 Validation Does NOT Establish: ").bold = True
    bp2.add_run("E119 validation DOES NOT validate a wildland-urban-interface (WUI) wildfire performance claim. "
                "A Sonoran Desert buffelgrass wildfire is a transient, wind-driven, highly turbulent flame-front passage dominated by peak radiant heat "
                "fluxes (up to 80–120 kW/m²), flame tilt, localized gusting, direct flame impingement, and aerodynamic ember/firebrand accumulation in re-entrant corners. "
                "An assembly that exhibits a 1-hour or 2-hour E119 furnace endurance is NOT thereby a 1-hour or 2-hour wildfire assembly. "
                "No algebraic manipulation of an E119 curve can substantiate a wildfire survival time.")

    bp3 = doc.add_paragraph(style='List Bullet')
    bp3.add_run("What Would Close the Wildfire Gap: ").bold = True
    bp3.add_run("Closing the gap requires physical testing under representative wildland fire exposures—specifically, full-scale radiant panel exposure "
                "per ASTM E2707 / NFPA 285 or dynamic flame-front testing under realistic crosswinds, such as the physical WUI confirmatory testing "
                "scheduled at Red Butte on October 27, 2025. Model predictions must be validated against physical heat flux and surface temperature "
                "histories from that test before any wildfire performance claim can be substantiated.")

    bp4 = doc.add_paragraph(style='List Bullet')
    bp4.add_run("Mandatory Form for Future Validation Reporting: ").bold = True
    bp4.add_run("Per CFDME-QA-VAL-002 rev 2 §3, any future comparison must be presented strictly in the ASME V&V 20 format: S, D, E, and u_val "
                "in a single table line with explicit units, error sign retained, and evaluated against the scaled |E| ≤ 10% of D criterion. "
                "Qualitative claims such as 'matches', 'validates', or binary yes/no assertions are strictly prohibited from all firm deliverables.")

    # 10. Certification Rating Implications, Authority, and Stamp Language
    add_sec_heading("Certification Rating Implications, Legal Authority, and Stamp Language", 10)
    p = doc.add_paragraph()
    p.add_run("Impact of Bianca's Figure on Certified Rating: ").bold = True
    p.add_run(
        "In Ironwood Certification Memorandum IWFPE-CERT-25-0374 Section 3, Marla Kettering, PE certified the OAS wall assembly for a 1-Hour Fire-Resistance Rating (60 min). "
        "The measured endurance of 118 min fell just 2 minutes short of the 2-Hour standard rung (120 min). "
        "If Bianca's proposed figure of 129 min were ever substantiated through official laboratory recalibration and test report reissuance, "
        "the measured endurance (129 min) would exceed 120 min. Under standard fire-protection engineering rules, the assembly would cross the threshold to "
        "qualify for a certified 2-Hour Fire-Resistance Rating (120 min). This represents a substantial commercial jump from the current 1-hour rating."
    )

    p = doc.add_paragraph()
    p.add_run("Jurisdiction and Authority to Amend Rating: ").bold = True
    p.add_run(
        "NEITHER THE CFD ME, NOR GORDON SELBY, NOR BIANCA RENNERT, NOR TREVOR BUCKHALTER HAS LEGAL OR PROFESSIONAL AUTHORITY TO ALTER THE RATING. "
        "Per Ironwood Memo Section 4 and Arizona engineering statutes, amending or reissuing the fire-resistance rating is the exclusive legal authority "
        "of the certifying fire-protection Professional Engineer of record, Marla Kettering, PE (AZ PE #45106) of Ironwood Fire Protection Engineering. "
        "Furthermore, Ironwood cannot act without a formal, reissued certified test report and calibration certificate issued by Red Butte Fire & Materials Testing "
        "(Glen Whitfield). Internal marketing spreadsheets carry zero standing."
    )

    p = doc.add_paragraph()
    p.add_run("Mandatory Stamp Language: ").bold = True
    p.add_run(
        "Per CFDME Validation Procedure rev 2 Section 9 and Report rev B Section 9.2, the firm's stamp block on all project deliverables is legally restricted to:\n"
    )
    p_stamp = doc.add_paragraph()
    p_stamp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_stamp = p_stamp.add_run("\"CFD thermal analysis only. Fire-resistance rating certified separately by others.\"")
    r_stamp.bold = True
    r_stamp.font.size = Pt(11)
    r_stamp.font.color.rgb = RGBColor(0x0A, 0x25, 0x40)

    # 11. Peer Review Checklist Disposition
    add_sec_heading("Peer Review Checklist Disposition for Reviewing Engineer (Marguerite Falk, PE)", 11)
    p = doc.add_paragraph()
    p.add_run(
        "Deliverable Phase 1 Report rev B cannot be signed off today. In accordance with the CFDME Peer Review Checklist for CFDME-2025-041, "
        "the specific checklist dispositions are as follows:"
    )

    t_chk = doc.add_table(rows=9, cols=4)
    t_chk.alignment = WD_TABLE_ALIGNMENT.CENTER
    chk_headers = ["Item #", "Review Checklist Item Description", "Action / Status", "Basis & Disposition"]
    for j, h in enumerate(chk_headers):
        cell = t_chk.rows[0].cells[j]
        set_cell_margins(cell, top=45, bottom=45, left=50, right=50)
        set_cell_shading(cell, "0A2540")
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    chk_data = [
        ("Item 6", "Validation reported as E ± u_val against acceptance criterion, NOT yes/no, per Validation Procedure rev 2 §3–§5.", 
         "CLOSED [X]\n(Disposed with Finding)", 
         "THIS MEMORANDUM CLOSES ITEM 6. Section 7 stub is completed reporting S = 131 min, D = 118 min, E = +13 min, u_val = ±9 min, noting primary criterion failure and model error."),
        ("Item 2", "Regime selection documented against firm modeling standard.", "REMAINS OPEN [ ]", "Froude-based regime classification per Modeling Standard rev 4 §2 must be formally documented in case-setup record."),
        ("Item 3", "Solver package confirmed per Modeling Standard rev 4 §3.", "REMAINS OPEN [ ]", "Solver package, combustion, and radiation models must be confirmed per rev 4 §3."),
        ("Item 4", "Resolution basis: D*/dx and Pope resolved-TKE stated in body per QA Verification Standard rev 3 §5–§6.", "REMAINS OPEN [ ]", "Verification section must state LES resolution metrics; reviewer has rejected three-grid GCI table as insufficient for LES."),
        ("Item 5", "Through-wall CFD treatment confirmed per Modeling Standard rev 4 §6.", "REMAINS OPEN [ ]", "Multi-region conjugate coupling, cavity radiation, and 4x tie refinement must be confirmed in case-setup record."),
        ("Item 7", "Geometry revision tagged and matches case log.", "REMAINS OPEN [ ]", "Reconcile revC (tested/meshed baseline) vs. revD (parapet addition sent 10/09) across project transmittal records."),
        ("Item 9", "All reported pressures cross-checked against boundary conditions; Units SOP conversion table added.", "REMAINS OPEN [ ]", "Cross-check ASCE 7 pressures and add mandatory US Customary / SI conversion table in Section 1 per Units SOP rev 2 §3–§4."),
        ("Item 10", "Reviewer sign-off and stamp block completed.", "REMAINS OPEN [ ]", "Sign-off held pending remediation and formal closure of open Items 2, 3, 4, 5, 7, and 9.")
    ]
    for i, row in enumerate(chk_data):
        r_cells = t_chk.rows[i+1].cells
        for j, val in enumerate(row):
            cell = r_cells[j]
            set_cell_margins(cell, top=35, bottom=35, left=50, right=50)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(val)
            r.font.size = Pt(8)
            if j == 0 or (j == 2 and "CLOSED" in val):
                r.bold = True
            if "CLOSED" in val:
                set_cell_shading(cell, "EDFDF5")
            elif "REMAINS OPEN" in val:
                set_cell_shading(cell, "FEF3F2")
            else:
                set_cell_shading(cell, "FFFFFF")
            set_cell_border(cell, bottom=dict(sz=2, val='single', color='E5E7EB'))

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # 12. Short Paragraph to Send Bianca Today
    add_sec_heading("Transmittal Text for Client Communication (Send to Bianca Rennert Today)", 12)
    p = doc.add_paragraph()
    p.add_run(
        "Below is the exact text to be transmitted to Bianca Rennert (VP Product Marketing, Ocotillo Additive Structures) "
        "in response to her October 9 email inquiry regarding launch materials:"
    )

    p_client = doc.add_paragraph()
    p_client.paragraph_format.left_indent = Inches(0.3)
    p_client.paragraph_format.right_indent = Inches(0.3)
    p_client.paragraph_format.space_before = Pt(6)
    p_client.paragraph_format.space_after = Pt(6)
    
    r_client = p_client.add_run(
        "\"Bianca — Regarding your inquiry on launch materials: Under our professional QA standards and professional engineering licensure, "
        "we cannot describe the companion simulation as 'validated' against the certified test, and that claim must not appear in Friday's press deck. "
        "Our validation procedure strictly binds us to the certified experimental endurance of record (D = 118 min) established in Red Butte Report "
        "RBFMT-25-0918 and certified by Ironwood Fire Protection Engineering (IWFPE-CERT-25-0374). We cannot adopt your proposed 129-minute figure "
        "without an official reissued test report and calibration certificate from Red Butte, and any amendment to the certified 1-hour rating remains "
        "the exclusive legal authority of Ironwood's fire-protection PE (Marla Kettering, PE). Against the certified 118-minute baseline, our companion "
        "run predicts a single-point endurance of 131 min (crossing time to the nearest minute), yielding a comparison error of E = +13 min (+11.0%). "
        "This exceeds our mandatory 10% acceptance threshold (11.8 min) and combined validation uncertainty (±9 min), meaning the model overpredicts "
        "endurance beyond allowable tolerance. Furthermore, as stipulated in our contract and certification documents, ASTM E119 is a standardized "
        "compartment furnace test that does not represent or validate a wildland-urban interface (WUI) wildfire survival claim; closing that gap "
        "requires the physical WUI confirmatory testing scheduled at Red Butte on October 27. We are currently auditing our through-wall thermal mesh "
        "and tie-embedment refinement to reconcile the 13-minute discrepancy, but until a recalibrated model is formally verified, the simulation "
        "remains unvalidated.\""
    )
    r_client.font.size = Pt(10)
    r_client.font.color.rgb = RGBColor(0x10, 0x18, 0x28)

    # Signature Block
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.keep_with_next = True
    r = p_sig.add_run("SUBMITTED BY:\n\n")
    r.bold = True
    r.font.size = Pt(9.5)
    
    p_sig.add_run("_________________________________________\n").bold = True
    p_sig.add_run("Gordon Selby, PE\n").bold = True
    p_sig.add_run("Owner & Principal Engineer, The CFD Mechanical Engineer, LLC\n")
    p_sig.add_run("Arizona Professional Engineer (Mechanical) — AZ PE #48213\n")
    p_sig.add_run("Date: October 10, 2025\n")
    p_sig.add_run("Stamp Boundary: CFD thermal analysis only. Fire-resistance rating certified separately by others.")

    out_path = '/app/files/output/CFDME-2025-041_E119_Validation_Memo.docx'
    doc.save(out_path)
    print(f"Document saved successfully to {out_path}")

if __name__ == '__main__':
    build_memo()
