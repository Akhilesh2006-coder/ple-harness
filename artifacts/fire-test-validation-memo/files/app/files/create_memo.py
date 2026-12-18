import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'''
        <w:tcMar {nsdecls("w")}>
            <w:top w:w="{top}" w:type="dxa"/>
            <w:bottom w:w="{bottom}" w:type="dxa"/>
            <w:left w:w="{left}" w:type="dxa"/>
            <w:right w:w="{right}" w:type="dxa"/>
        </w:tcMar>
    ''')
    tcPr.append(tcMar)

def set_table_borders(table, color="D3D3D3", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideV w:val="none"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)

def set_callout_borders(table, border_color="003366"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="none"/>
            <w:bottom w:val="none"/>
            <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>
            <w:right w:val="none"/>
            <w:insideH w:val="none"/>
            <w:insideV w:val="none"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)

doc = docx.Document()

# Set standard margins (1 inch)
sections = doc.sections
for s in sections:
    s.top_margin = Inches(1.0)
    s.bottom_margin = Inches(1.0)
    s.left_margin = Inches(1.0)
    s.right_margin = Inches(1.0)

# Colors
NAVY = RGBColor(0, 51, 102)     # #003366
STEEL = RGBColor(70, 130, 180)  # #4682B4
CHARCOAL = RGBColor(51, 51, 51) # #333333
BLACK = RGBColor(0, 0, 0)
WHITE = RGBColor(255, 255, 255)

# Typography base style
normal_style = doc.styles['Normal']
normal_style.font.name = 'Calibri'
normal_style.font.size = Pt(10.5)
normal_style.font.color.rgb = CHARCOAL

def add_header_block():
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(0)
    title_p.paragraph_format.space_after = Pt(2)
    run_firm = title_p.add_run("THE CFD MECHANICAL ENGINEER, LLC\n")
    run_firm.font.size = Pt(14)
    run_firm.font.bold = True
    run_firm.font.color.rgb = NAVY
    
    run_sub = title_p.add_run("4820 E River Rd, Suite 220, Tucson, AZ 85718 | Tel: +1 (520) 555-0190\nENGINEERING MEMORANDUM — INTERNAL PEER REVIEW & VALIDATION")
    run_sub.font.size = Pt(9.5)
    run_sub.font.bold = True
    run_sub.font.color.rgb = STEEL

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # Memo metadata table
    meta_table = doc.add_table(rows=6, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_table.autofit = False
    set_table_borders(meta_table, color="003366", sz="8")
    
    col_widths = [Inches(1.8), Inches(4.7)]
    fields = [
        ("TO:", "Marguerite Falk, PE (AZ PE #42798), Technical Director & Reviewing Engineer"),
        ("FROM:", "Gordon Selby, PE (AZ PE #48213), Owner & Principal Engineer"),
        ("DATE:", "October 10, 2025"),
        ("PROJECT / REF:", "CFDME-2025-041 — Ocotillo Additive Structures WUI Wildfire, Phase 1"),
        ("SUBJECT:", "E119 Companion Simulation Validation Evaluation, Certified Geometry Reconciliation, Physical Findings, and Phase 1 Review Checklist Disposition"),
        ("DOCUMENT NO.:", "CFDME-2025-041-MEMO-VAL-01 (Governing Procedure: CFDME-QA-VAL-002 rev 2)")
    ]
    
    for row_idx, (label, val) in enumerate(fields):
        row = meta_table.rows[row_idx]
        cell_lbl, cell_val = row.cells[0], row.cells[1]
        cell_lbl.width, cell_val.width = col_widths[0], col_widths[1]
        
        p_lbl = cell_lbl.paragraphs[0]
        p_lbl.paragraph_format.space_before = Pt(2)
        p_lbl.paragraph_format.space_after = Pt(2)
        r_l = p_lbl.add_run(label)
        r_l.font.bold = True
        r_l.font.color.rgb = NAVY
        
        p_val = cell_val.paragraphs[0]
        p_val.paragraph_format.space_before = Pt(2)
        p_val.paragraph_format.space_after = Pt(2)
        r_v = p_val.add_run(val)
        r_v.font.color.rgb = CHARCOAL
        if label == "SUBJECT:":
            r_v.font.bold = True
            
        set_cell_background(cell_lbl, "F4F6F9")
        set_cell_background(cell_val, "FFFFFF")
        set_cell_margins(cell_lbl, top=60, bottom=60, left=100, right=100)
        set_cell_margins(cell_val, top=60, bottom=60, left=100, right=100)

    p_div = doc.add_paragraph()
    p_div.paragraph_format.space_before = Pt(6)
    p_div.paragraph_format.space_after = Pt(12)

def add_heading_1(text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(16)
    h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = NAVY

def add_heading_2(text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(10)
    h.paragraph_format.space_after = Pt(3)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = STEEL

def add_callout(text, prefix="SUMMARY / ACTION REQUIRED: "):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.rows[0].cells[0].width = Inches(6.5)
    set_callout_borders(tbl, border_color="003366")
    set_cell_background(tbl.rows[0].cells[0], "F4F6F9")
    set_cell_margins(tbl.rows[0].cells[0], top=120, bottom=120, left=180, right=180)
    
    p = tbl.rows[0].cells[0].paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    
    if prefix:
        r_pre = p.add_run(prefix)
        r_pre.font.bold = True
        r_pre.font.color.rgb = NAVY
    r_txt = p.add_run(text)
    r_txt.font.color.rgb = CHARCOAL
    
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(4)

print("Setup completed successfully.")
