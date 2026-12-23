import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def set_table_borders(table, color="D3D3D3", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="none"/>'
        f'<w:left w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def make_doc():
    doc = docx.Document('/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx')
    
    # Let's inspect paragraphs in template
    # P0: THELBRIDGE PROJECT MANAGEMENT SERVICES
    # P1: address line
    # P2: MATERIALS ACCEPTANCE RECORD
    # P3: To:\t
    # P4: From:
    # P5: Date:
    # P6: Subject:
    # P7: 1.  PURPOSE
    # P8: [placeholder italic]
    # P9: [blank]
    # P10: 2.  DOCUMENTS REVIEWED
    # P11: [placeholder italic]
    # P12: [blank]
    # P13: 3.  BASIS OF REVIEW
    # P14: [placeholder italic]
    # P15: [blank]
    # P16: 4.  FINDINGS
    # P17: [placeholder italic]
    # P18: [blank]
    # P19: 5.  CONCLUSION AND RECOMMENDATION
    # P20: [placeholder italic]
    # P21: [blank]
    # P22: [blank]
    # P23: Name
    # P24: Title
    # P25: Thelbridge Project Management Services - Owner's Representative
    # P26: Date
    
    # We will clear and rebuild or replace the placeholder paragraphs cleanly.
    # To keep exact template formatting, let's see how we can replace runs.
    
    # Update Header
    p3 = doc.paragraphs[3]
    p3.text = ""
    r = p3.add_run("To:\t")
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r2 = p3.add_run("Adrian Vance, Project Engineer, Thelbridge Project Management Services")
    r2.font.name = "Calibri"
    r2.font.size = Pt(10)
    
    p4 = doc.paragraphs[4]
    p4.text = ""
    r = p4.add_run("From:\t")
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r2 = p4.add_run("Karen Tarbray, Materials / QA Reviewer, Thelbridge Project Management Services")
    r2.font.name = "Calibri"
    r2.font.size = Pt(10)
    
    p5 = doc.paragraphs[5]
    p5.text = ""
    r = p5.add_run("Date:\t")
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r2 = p5.add_run("July 15, 2026")
    r2.font.name = "Calibri"
    r2.font.size = Pt(10)
    
    p6 = doc.paragraphs[6]
    p6.text = ""
    r = p6.add_run("Subject:\t")
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r2 = p6.add_run("Materials Acceptance Determination — Verification Register Item 054: Block A Slab-on-Grade Compacted Fill Testing (Field Density Report SF-26-0708)")
    r2.font.name = "Calibri"
    r2.font.size = Pt(10)
    
    # Save a first version to check
    doc.save('/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx')
    print("Initial file saved successfully.")

make_doc()
