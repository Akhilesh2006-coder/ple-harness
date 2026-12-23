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

def set_cell_margins(cell, top=100, bottom=100, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def set_cell_width(cell, width_in_inches):
    tcPr = cell._tc.get_or_add_tcPr()
    dxa = int(width_in_inches * 1440)
    tcW = parse_xml(f'<w:tcW {nsdecls("w")} w:w="{dxa}" w:type="dxa"/>')
    tcPr.append(tcW)

def set_table_borders(table, color="B0C4DE", sz="6", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{val}" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="none"/>'
        f'<w:left w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def build_materials_acceptance_record():
    doc = docx.Document('/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx')
    
    # Header adjustments:
    p3 = doc.paragraphs[3]
    p3.text = ""
    r = p3.add_run("To:\t")
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r2 = p3.add_run(
        "Adrian Vance, Project Engineer, Thelbridge Project Management Services\n\t"
        "Rachel Marlbeck, University Program Director, Thornbury State University (Owner)\n\t"
        "Steven Kendrow, Project Executive, Rowan Bay Constructors, Inc. (General Contractor)\n\t"
        "Marcus Whitfield, Superintendent, Rowan Bay Constructors, Inc.\n\t"
        "Gregory Nash, PE, Structural Engineer of Record, Calloway Braddock Structural Engineers, LLC\n\t"
        "Talia Brennard, PE, Testing-Lab Engineer, Vantree Materials Testing, LLC"
    )
    r2.font.name = "Calibri"
    r2.font.size = Pt(9.5)
    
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
    r2 = p6.add_run("Materials Acceptance Determination — Verification Register Item 054: Block A Slab-on-Grade Fill Compaction Testing (Field Density Report SF-26-0708)")
    r2.bold = True
    r2.font.name = "Calibri"
    r2.font.size = Pt(10)

    # Remove template placeholder paragraphs from paragraph 7 onwards
    while len(doc.paragraphs) > 7:
        p = doc.paragraphs[-1]
        p._p.getparent().remove(p._p)

    def add_heading(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = "Calibri"
        run.font.size = Pt(10.5)
        return p

    def add_subheading(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = "Calibri"
        run.font.size = Pt(10)
        return p

    def add_p(text, bold_prefix="", italic=False, space_after=4):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_pre = p.add_run(bold_prefix)
            r_pre.bold = True
            r_pre.font.name = "Calibri"
            r_pre.font.size = Pt(10)
        r = p.add_run(text)
        r.italic = italic
        r.font.name = "Calibri"
        r.font.size = Pt(10)
        return p

    def add_bullet(text, bold_prefix="", bullet_char="• "):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        r_b = p.add_run(bullet_char)
        r_b.bold = True
        r_b.font.name = "Calibri"
        r_b.font.size = Pt(9.5)
        if bold_prefix:
            r_pre = p.add_run(bold_prefix)
            r_pre.bold = True
            r_pre.font.name = "Calibri"
            r_pre.font.size = Pt(9.5)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        return p

    # -------------------------------------------------------------
    # 1. PURPOSE
    # -------------------------------------------------------------
    add_heading("1.  PURPOSE")
    add_p(
        "This Materials Acceptance Record is issued by Thelbridge Project Management Services to document the formal engineering evaluation and acceptance determination for Item 054 on the Package A Verification Register for the Birchwood Village Expansion Program. Verification Item 054 covers the field density and compaction testing conducted on July 8, 2026, by Vantree Materials Testing, LLC (the Owner's independent testing laboratory), and reported in Field Density Test Report No. SF-26-0708 (issued July 9, 2026), for the Block A slab-on-grade engineered fill placement (Lift 6, finished subgrade elevation El. 748.6). Closure of Item 054 is contractually required before July 20, 2026, pursuant to University Program Director Rachel Marlbeck's Directive of July 6, 2026."
    )
    add_p(
        "This review evaluates the field density and moisture results (nuclear gauge tests FD-14 through FD-17) and the Contractor's daily placement records (Record RB-FPR-BA-2026) against the governing requirements of Contract Specification Section 31 20 00, Earth Moving (Rev. 3, dated March 6, 2026). Specifically, this record:",
        bold_prefix="Scope and Objectives: "
    )
    add_bullet("Evaluates whether the laboratory reference compaction standard applied by Vantree in Report SF-26-0708 corresponds to the placed soil material and conforms to the Contract Documents.", bold_prefix="Reference Standard Conformance: ")
    add_bullet("Re-evaluates in-place dry density and moisture content measurements against the dual acceptance criteria of Specification Section 31 20 00, Article 3.4.B.", bold_prefix="Dual Criteria Evaluation: ")
    add_bullet("Determines whether the testing procedures, equipment standardization, frequency, and reporting executed by Vantree are technically and contractually sufficient under Section 31 20 00 to support acceptance.", bold_prefix="Testing Adequacy: ")
    add_bullet("Renders a definitive materials acceptance determination (ACCEPTED or REJECTED) for Lift 6 of the Block A slab-on-grade structural fill.", bold_prefix="Determination of Record: ")
    add_bullet("Defines the mandatory technical, testing, documentation, and quality control prerequisites that must be formally in hand and approved before any permanent work—including capillary break stone placement, underslab vapor retarder, reinforcement, and slab concrete placement—is permitted to proceed on this fill pad.", bold_prefix="Hold-Point & Release Prerequisites: ")

    # -------------------------------------------------------------
    # 2. DOCUMENTS REVIEWED
    # -------------------------------------------------------------
    add_heading("2.  DOCUMENTS REVIEWED")
    add_p("This determination is based upon a comprehensive review of the following contract documents, technical specifications, laboratory reports, submittals, and field records:")
    
    docs = [
        ("Specification Section 31 20 00, Earth Moving (Rev. 3)", "Calloway Braddock Structural Engineers, LLC; issued March 6, 2026; authored by Gregory Nash, PE (OH PE #E-63421). Establishes governing compaction standards, dual acceptance criteria, lift limits, testing frequencies, and quality control protocols."),
        ("Field Density Test Report No. SF-26-0708", "Vantree Materials Testing, LLC; test date July 8, 2026; issue date July 9, 2026; tested by J. Rennick, reviewed by K. Halbrenn, certified and sealed by Talia Brennard, PE. Reports ASTM D6938 nuclear gauge tests FD-14 through FD-17 for Block A slab-on-grade Lift 6 at El. 748.6."),
        ("Laboratory Compaction Report No. VMT-25-0918-P04 (Modified Proctor)", "Vantree Materials Testing, LLC; report date September 18, 2025; sealed by Talia Brennard, PE. ASTM D1557-12(2021) Method C compaction curve for Package A Structural Fill borrow (Larchwood Pit / Stockpile face, Sample LWP-PA-SF-2025-01; USCS SM/SW-SM). Establishes maximum dry density of 128.4 pcf and optimum moisture of 9.2%."),
        ("Laboratory Compaction Report No. VMT-2024-0403-P1B (Standard Proctor)", "Vantree Materials Testing, LLC; report date April 3, 2024; sealed by Talia Brennard, PE. ASTM D698 Method A standard compaction curve for Phase 1 Wexford Ridge Borrow (Sample VMT-24-0325-138; USCS CL-ML silty clay). Established 118.6 pcf maximum dry density and 12.1% optimum moisture."),
        ("Submittal 31-PR-A ('Modified Proctor Test Report — Package A Borrow')", "Rowan Bay Constructors, Inc. / Vantree Materials Testing, LLC; submitted September 12, 2025; reviewed and approved 'No Exceptions Taken' (NET) by Karen Tarbray (Thelbridge) on September 22, 2025. Formally established VMT-25-0918-P04 as the governing compaction curve for Package A."),
        ("Submittal 31-BR-A ('Structural Fill Borrow Source Qualification')", "Rowan Bay Constructors, Inc.; submitted July 7, 2025; reviewed 'No Exceptions Taken as Noted' (NM) by Karen Tarbray on July 17, 2025, qualifying the Larchwood Pit granular source for structural fill."),
        ("Daily Fill Placement and Grading Log — Block A Slab-on-Grade (RB-FPR-BA-2026)", "Rowan Bay Constructors, Inc.; placement period June 22, 2026 to July 8, 2026; certified and signed July 9, 2026 by Marcus Whitfield, Superintendent. Documents lift-by-lift placement from El. 745.0 to El. 748.6 across 11,400 sf."),
        ("Thelbridge Verification Register — Package A", "Thelbridge Project Management Services; register current through July 10, 2026. Specifically Item 054 (Block A Slab-on-Grade Compaction), Item 012 (Modified Proctor D1557 Package A Structural Fill Borrow), and Item 013 (Fill Placement Records Block B)."),
        ("Request for Information RFI 079 ('Structural Fill Reuse from Block C Stockpile')", "Rowan Bay Constructors, Inc. / Thelbridge Project Management Services; closed October 10, 2025 by R. Nimkar. Authorizes reuse of excavated granular structural fill staged north of Block C for building pad fills."),
        ("Subgrade Proof-Roll Acceptance Memorandum TPM-26-063", "Thelbridge Project Management Services; dated June 18, 2026. Documents witness and written acceptance of exposed subgrade proof-roll at El. 745.0 prior to placing Lift 1."),
        ("Owner Directive on Written Verification and Hold-Points", "Thornbury State University, Office of Capital Programs (Rachel Marlbeck, University Program Director); email directive dated July 6, 2026. Mandates written verification by Thelbridge prior to proceeding with permanent work across all Package A items."),
        ("Contractor Pour-Readiness Notification — Level-3 Concrete Placement", "Rowan Bay Constructors, Inc. (Steven Kendrow, Project Executive); email notification dated July 14, 2026. Transmits readiness assertions including reference to SF-26-0708 density results."),
        ("Progress Meeting Minutes No. 26", "Thelbridge Project Management Services (Adrian Vance); meeting date July 9, 2026; issued July 10, 2026. Action Item AI-26-04 assigning Item 054 review to K. Tarbray due July 16, 2026."),
        ("Calloway Braddock Structural Drawings S-101 and S-201 (Rev. 4)", "Foundation Plan and Foundation Sections/Details; dated October 17, 2025. Detail 3/S-201 shows slab-on-grade sections, capillary break layer, and subgrade design requirements.")
    ]
    for title, desc in docs:
        add_bullet(f"{desc}", bold_prefix=f"{title}: ")

    # -------------------------------------------------------------
    # 3. BASIS OF REVIEW
    # -------------------------------------------------------------
    add_heading("3.  BASIS OF REVIEW")
    add_p(
        "The review and acceptance determination are governed strictly by Specification Section 31 20 00, Earth Moving (Rev. 3, dated 03/06/2026), with particular adherence to the following articles, definitions, and contractual standards:"
    )
    
    spec_articles = [
        ("Article 1.2.A.1 (ASTM D698 Standard Proctor Exclusion)", "Explicitly states that ASTM D698 is 'Cited for historical borrow characterization only; not the acceptance basis for Package A structural fill.'"),
        ("Article 1.2.A.2 (ASTM D1557 Modified Proctor Mandate)", "Designates ASTM D1557 as the 'Governing laboratory reference for Package A structural fill.'"),
        ("Article 1.2.A.3 (ASTM D6938 Field Density Testing)", "Establishes ASTM D6938 (nuclear gauge, shallow depth, direct-transmission mode) as the governing field density and water content test method."),
        ("Article 1.3.A & 1.3.E (Definitions of Structural Fill and Placed Material)", "Defines Structural Fill as imported or on-site engineered soil placed beneath building foundations and slabs-on-grade meeting Part 2 gradation. Defines Placed Material as the specific soil material actually placed in the field at the test location, whose laboratory maximum dry density and optimum moisture content have been established by ASTM D1557 Method C prior to placement."),
        ("Article 1.4.C (Placed-Material Correspondence)", "Requires that 'The laboratory maximum dry density and optimum moisture content used as the acceptance denominators for any test location shall be those determined by ASTM D1557 Method C on the material actually placed at that location.'"),
        ("Article 1.5.B.1 & Article 3.7.B (Daily Field Reporting Requirements)", "Mandates that daily reports identify test location, lift number, elevation, measured dry density, measured moisture content, the ASTM D1557 Method C laboratory maximum dry density and optimum moisture content denominators, percent compaction, moisture deviation from optimum, and disposition against Article 3.4.B."),
        ("Article 1.6.A & 1.6.B (Sequencing)", "Prohibits structural fill placement until the underlying subgrade has been proof-rolled and accepted in writing by the Owner's Representative (memo TPM-26-063), and prohibits fill placement on any lift until the preceding lift has been tested and accepted per Article 3.4."),
        ("Article 2.1.A, B, & D (Structural Fill Materials and Characterization)", "Specifies well-graded granular fill classified SM or SW-SM, with no more than 12% passing the No. 200 sieve, plasticity index not exceeding 6, free of particles greater than 3 inches, and laboratory-tested per ASTM D1557 Method C prior to placement."),
        ("Article 3.3.A & B (Lift Thickness and Moisture-Conditioning)", "Restricts loose lift thickness to not exceeding 12 inches (Contractor placed 8-inch loose lifts). Requires moisture-conditioning each lift by wetting or drying/mixing so that moisture at compaction is within the required range."),
        ("Article 3.4.A (Compaction Method Statement and Production Test Strip)", "Requires compaction equipment to be operated in overlapping passes per the approved test strip (established 06/19/2026 as 6 passes of Caterpillar CS56B vibratory roller plus 4 passes of Caterpillar PS-150C pneumatic roller) and requires each lift to be tested and accepted before subsequent lift placement."),
        ("Article 3.4.B (Acceptance Criteria)", "Mandates the governing dual criteria: 'Structural fill shall be placed and compacted to a dry density of not less than 95% of the maximum dry density determined by ASTM D1557 Method C for the placed material, AND shall be placed at a moisture content within −1% to +2% of the optimum moisture content determined by the same test. Both criteria must be satisfied for each test location. Field density shall be measured per ASTM D6938 (nuclear gauge, direct-transmission mode) at a frequency of one test per 5,000 sf per lift.'"),
        ("Article 3.4.C (Failing Tests & Averaging Prohibition)", "Requires failing areas to be reworked and retested by the Laboratory, requiring both density and moisture criteria to be met on retest. Paragraph 3.4.C.3 explicitly dictates: 'Isolated failing tests may not be averaged with adjacent passing tests to demonstrate compliance. Acceptance is evaluated at each test location independently.'"),
        ("Article 3.4.D (Interpretation & Strict Dual Compliance)", "States unequivocally: 'No test location shall be accepted on the basis of density alone. No test location shall be accepted on the basis of moisture alone. Compliance requires that both the density criterion and the moisture criterion of Article 3.4.B be independently satisfied at that test location, as measured against the ASTM D1557 Method C laboratory maximum dry density and optimum moisture content of the material actually placed at that location.'"),
        ("Article 3.7.A.1 (Testing Frequency Minimums)", "Requires one ASTM D6938 test per 5,000 sf per lift, and 'not fewer than three tests per lift regardless of lift area.'"),
        ("Article 3.7.C (Non-Conforming Work)", "Mandates rework per Article 3.4.C for any lift not meeting Article 3.4.B or for which the reporting denominators do not correspond to the placed material.")
    ]
    for art, text in spec_articles:
        add_bullet(f"{text}", bold_prefix=f"{art}: ")

    add_subheading("Acceptance Basis and Numerical Limits Applied")
    add_p(
        "Based on the foregoing specification articles, the acceptance basis for the Block A slab-on-grade fill is ASTM D1557 Method C (Modified Proctor) performed on the actual placed structural fill material. The governing curve of record is Vantree Report No. VMT-25-0918-P04 (dated 09/18/2025; submittal 31-PR-A), which yields the following governing baseline values:"
    )
    add_bullet("ASTM D1557 Method C Maximum Dry Density (γd,max): 128.4 pcf", bold_prefix="Governing Maximum Dry Density: ")
    add_bullet("ASTM D1557 Method C Optimum Moisture Content (wopt): 9.2%", bold_prefix="Governing Optimum Moisture Content: ")
    
    add_p("Application of Specification Section 31 20 00 Article 3.4.B produces the following strict numerical acceptance limits:")
    add_bullet("95.0% of γd,max = 0.95 × 128.4 pcf = 121.98 pcf (governing engineering threshold: ≥ 122.0 pcf). In-place dry density must meet or exceed 122.0 pcf at every test location.", bold_prefix="1. Dry Density Lower Limit: ")
    add_bullet("Within −1.0% to +2.0% of optimum moisture (wopt = 9.2%). This establishes an allowable moisture window of 8.2% to 11.2% (9.2% − 1.0% = 8.2% minimum allowable; 9.2% + 2.0% = 11.2% maximum allowable). In-place moisture must fall strictly within [8.2%, 11.2%] at every test location.", bold_prefix="2. Moisture Content Tolerance Window: ")
    add_bullet("Per Article 3.4.D, every individual test point must satisfy BOTH the dry density limit (≥ 122.0 pcf) AND the moisture window (8.2% to 11.2%). Passing dry density cannot compensate for non-compliant moisture, and averaging across locations is contractually prohibited.", bold_prefix="3. Dual-Criterion Independence: ")

    add_subheading("Record Establishing That Basis for This Fill")
    add_p("The project record unambiguously establishes ASTM D1557 Method C (Report VMT-25-0918-P04) as the governing acceptance basis through multiple cross-referenced project submittals and logs:")
    add_bullet("Calloway Braddock Specification 31 20 00 Rev. 3 Article 1.2.A.2, 1.4.C, 2.1.A, 2.1.D, and 3.4.B mandate ASTM D1557 Method C as the sole governing compaction standard for Package A structural fill, while Article 1.2.A.1 explicitly bars ASTM D698 from being used as the acceptance basis.", bold_prefix="Specification Clauses: ")
    add_bullet("Vantree Laboratory Compaction Report VMT-25-0918-P04 (dated 09/18/2025, sealed by Talia Brennard, PE) tested the approved Package A structural fill borrow (SM/SW-SM well-graded silty sand and gravel from Larchwood Pit) per ASTM D1557 Method C. Section 7 of that report certifies: 'The reported maximum dry density of 128.4 pcf and optimum moisture content of 9.2% constitute the laboratory reference values for percent-compaction determinations on Package A structural fill... Field compaction acceptance shall be evaluated against these values in accordance with Specification Section 31 20 00, Article 3.4.B.'", bold_prefix="Vantree Laboratory Certification: ")
    add_bullet("Submittal 31-PR-A ('Modified Proctor Test Report — Package A Borrow') was formally submitted by Rowan Bay Constructors, transmitting VMT-25-0918-P04, and reviewed and approved 'NET' by Karen Tarbray on September 22, 2025, establishing it as the governing submittal of record.", bold_prefix="Submittal Register (Submittal 31-PR-A): ")
    add_bullet("Rowan Bay Constructors' Daily Placement Log (Fill_Placement_Records_BlockA_SlabOnGrade.xlsx), Cover Sheet and Notes 4 and 5, explicitly designates VMT-25-0918-P04 (128.4 pcf, 9.2%) as the 'Governing Proctor reference' and Specification 31 20 00 Article 3.4.B as the 'Compaction acceptance basis.' Note 4 confirms the placed material was hauled from the stockpile north of Block C, which was approved for reuse under RFI 079 (closed 10/10/2025) as the designated Package A structural fill source.", bold_prefix="Contractor Placement Records: ")
    add_bullet("The Package A Verification Register carries Item 012 as 'Closed' on 09/22/2025 upon confirmation of VMT-25-0918-P04 as the governing density and moisture standard for Package A structural fill.", bold_prefix="Verification Register: ")

    # -------------------------------------------------------------
    # 4. FINDINGS
    # -------------------------------------------------------------
    add_heading("4.  FINDINGS")
    add_p(
        "Based on an item-by-item analysis of Field Density Report SF-26-0708, the Contractor's placement log, and the governing Contract Documents, Thelbridge records the following specific technical findings:"
    )

    add_p(
        "In Report No. SF-26-0708 (page 1, Section 3), Vantree Materials Testing evaluated the field density test results against ASTM D698 Method A (Standard Proctor), citing Vantree Report No. VMT-2024-0403-P1B (dated 04/03/2024, γd,max = 118.6 pcf, wopt = 12.1%). This constitutes a fundamental technical and contractual error. Report VMT-2024-0403-P1B represents an outdated borrow qualification performed over two years earlier for off-site Wexford Ridge Borrow Phase 1, an entirely different soil type classified as CL-ML (low-plasticity silty clay with 68% passing the No. 200 sieve and PI = 11). Specification Section 31 20 00 Article 1.2.A.1 explicitly warns that ASTM D698 is 'not the acceptance basis for Package A structural fill.' By contrast, the material actually placed under the Block A slab is well-graded silty sand and gravel (SM/SW-SM, non-plastic, 9.4% passing No. 200) governed by ASTM D1557 Method C Report VMT-25-0918-P04 (128.4 pcf, 9.2%). Vantree's application of ASTM D698 violates Articles 1.2.A, 1.4.C, 2.1.D, and 3.7.B.",
        bold_prefix="Finding 1 (Application of Erroneous Reference Standard): "
    )

    add_p(
        "When the field dry density measurements recorded in Report SF-26-0708 (pages 1-2, Section 5) are recalculated against the correct governing ASTM D1557 Method C maximum dry density (128.4 pcf), all four test locations satisfy the numerical requirement of 95.0% compaction (minimum dry density of 122.0 pcf):",
        bold_prefix="Finding 2 (Dry Density Compliance Against Modified Proctor): "
    )
    add_bullet("Dry density = 124.8 pcf → 97.20% compaction (Density PASS; margin of +2.82 pcf / +2.20% above 95.0% threshold).", bold_prefix="Test FD-14 (Grid B-3, El. 748.6): ")
    add_bullet("Dry density = 123.5 pcf → 96.18% compaction (Density PASS; margin of +1.52 pcf / +1.18% above 95.0% threshold).", bold_prefix="Test FD-15 (Grid D-5, El. 748.6): ")
    add_bullet("Dry density = 122.9 pcf → 95.72% compaction (Density PASS; margin of +0.92 pcf / +0.72% above 95.0% threshold).", bold_prefix="Test FD-16 (Grid F-4, El. 748.6): ")
    add_bullet("Dry density = 126.1 pcf → 98.21% compaction (Density PASS; margin of +4.12 pcf / +3.21% above 95.0% threshold).", bold_prefix="Test FD-17 (Grid G-2, El. 748.6): ")
    add_p(
        "Note that while Vantree reported apparent compactions ranging from 103.6% to 106.3% by dividing by the artificially low Standard Proctor denominator (118.6 pcf), true compactions against the Modified Proctor standard range from 95.72% to 98.21%. Although all four locations meet the dry density threshold, compaction cannot be accepted on density alone.",
        italic=True
    )

    add_p(
        "When measured in-place moisture contents from Report SF-26-0708 are evaluated against the governing ASTM D1557 Method C optimum moisture content (9.2%) and the specified tolerance window of −1.0% to +2.0% (allowable range: 8.2% to 11.2%), two of the four test locations exhibit severe moisture deficiency and FAIL compliance:",
        bold_prefix="Finding 3 (Failing In-Place Moisture Content at Tests FD-14 and FD-17): "
    )
    add_bullet("Measured moisture = 6.1%. Deviation from optimum = 6.1% − 9.2% = −3.1%. This is 2.1 percentage points below the allowable lower limit of 8.2%. Result: FAILS MOISTURE.", bold_prefix="Test FD-14 (Grid B-3, Lift 6): ")
    add_bullet("Measured moisture = 9.8%. Deviation from optimum = 9.8% − 9.2% = +0.6%. This is within the allowable range [8.2%, 11.2%]. Result: PASSES MOISTURE.", bold_prefix="Test FD-15 (Grid D-5, Lift 6): ")
    add_bullet("Measured moisture = 10.4%. Deviation from optimum = 10.4% − 9.2% = +1.2%. This is within the allowable range [8.2%, 11.2%]. Result: PASSES MOISTURE.", bold_prefix="Test FD-16 (Grid F-4, Lift 6): ")
    add_bullet("Measured moisture = 5.8%. Deviation from optimum = 5.8% − 9.2% = −3.4%. This is 2.4 percentage points below the allowable lower limit of 8.2%. Result: FAILS MOISTURE.", bold_prefix="Test FD-17 (Grid G-2, Lift 6): ")
    add_p(
        "Fifty percent (50%) of the tests on Lift 6 fail the specification moisture requirement. Compacting granular structural fill significantly dry of optimum (−3.1% and −3.4%) results in a soil fabric prone to post-construction hydro-collapse, differential softening, and secondary settlement upon subsequent moisture intrusion, directly compromising slab-on-grade support and violating Specification 31 20 00 Article 3.6 settlement tolerances.",
        bold_prefix="Engineering Significance & Geotechnical Risk: "
    )

    add_p(
        "In Report SF-26-0708 (page 2, Section 6), Vantree issued the following certification: 'All tests exceed the specified 95 percent of maximum dry density; PASS. The fill placement observed and tested this date is accepted for density in the area described.' This certification is procedurally invalid. Specification Section 31 20 00 Article 3.4.D expressly dictates: 'No test location shall be accepted on the basis of density alone. No test location shall be accepted on the basis of moisture alone. Compliance requires that both the density criterion and the moisture criterion of Article 3.4.B be independently satisfied.' Vantree failed to report moisture deviations from optimum and failed to provide a moisture pass/fail disposition, in direct contravention of Articles 1.5.B.1, 3.4.D, and 3.7.B.",
        bold_prefix="Finding 4 (Invalid Acceptance on 'Density Alone' and Reporting Omissions): "
    )

    # Summary table comparing reported vs governing results
    add_subheading("Reconciliation of Field Density and Moisture Test Results (Lift 6, El. 748.6)")
    table = doc.add_table(rows=5, cols=9)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    
    headers = [
        "Test ID", "Grid Location", "Dry Density (pcf)", "Vantree % Comp (D698)",
        "True % Comp (D1557)", "Density Status (≥95%)", "Field Moisture (%)",
        "Moisture Dev vs 9.2%", "Overall Compliance"
    ]
    col_widths = [0.6, 0.9, 0.7, 0.8, 0.8, 0.7, 0.6, 0.8, 0.8]
    
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_background(hdr_cells[i], "1F497D")
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=80, right=80)
        set_cell_width(hdr_cells[i], col_widths[i])
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(8)
            r.font.color.rgb = RGBColor(255, 255, 255)
            r.bold = True
            
    data_rows = [
        ("FD-14", "Grid B-3", "124.8", "105.2%", "97.2%", "PASS (+2.2%)", "6.1%", "−3.1% (Low)", "FAIL (Moisture)"),
        ("FD-15", "Grid D-5", "123.5", "104.1%", "96.2%", "PASS (+1.2%)", "9.8%", "+0.6% (In)", "PASS"),
        ("FD-16", "Grid F-4", "122.9", "103.6%", "95.7%", "PASS (+0.7%)", "10.4%", "+1.2% (In)", "PASS"),
        ("FD-17", "Grid G-2", "126.1", "106.3%", "98.2%", "PASS (+3.2%)", "5.8%", "−3.4% (Low)", "FAIL (Moisture)"),
    ]
    
    for row_idx, row_data in enumerate(data_rows, start=1):
        row_cells = table.rows[row_idx].cells
        bg_color = "F9FBFD" if row_idx % 2 == 1 else "FFFFFF"
        if "FAIL" in row_data[8]:
            bg_color = "FDF2F2"
        for col_idx, text in enumerate(row_data):
            row_cells[col_idx].text = text
            set_cell_background(row_cells[col_idx], bg_color)
            set_cell_margins(row_cells[col_idx], top=80, bottom=80, left=80, right=80)
            set_cell_width(row_cells[col_idx], col_widths[col_idx])
            p = row_cells[col_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx != 1 else WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.name = "Calibri"
                r.font.size = Pt(8.5)
                if "FAIL" in text:
                    r.bold = True
                    r.font.color.rgb = RGBColor(180, 0, 0)
                elif "PASS" in text and col_idx == 8:
                    r.bold = True
                    r.font.color.rgb = RGBColor(0, 120, 0)

    add_p(
        "Governing Modified Proctor: γd,max = 128.4 pcf, wopt = 9.2% (VMT-25-0918-P04). Allowable density: ≥ 122.0 pcf (95%). Allowable moisture: 8.2% to 11.2% (−1% to +2%). Both criteria must be satisfied independently per Article 3.4.B & 3.4.D.",
        italic=True, space_after=6
    )

    add_p(
        "Specification Section 31 20 00 Article 3.4.B and Article 3.7.A.1 mandate field density testing at a frequency of 'one test per 5,000 sf per lift, as required by Article 3.4.B, and not fewer than three tests per lift regardless of lift area.' The Block A slab-on-grade pad covers a plan area of 11,400 sf. At 1 test per 5,000 sf, a minimum of 2.28 tests (rounded up to 3 tests) is required. Vantree performed four (4) tests (FD-14 through FD-17), representing a testing frequency of 1 test per 2,850 sf. The numerical frequency of testing satisfies the contract requirement. Furthermore, testing was performed using a Troxler Model 3440 nuclear gauge (SN 34-047162) in direct transmission mode at a 6-inch probe depth, with daily standard counts (2,478 density, 738 moisture) meeting manufacturer tolerances, and annual factory calibration dated 02/06/2026 on file. However, because the test data was recorded without moisture compliance evaluation and certified against an incorrect reference curve, the testing execution and reporting as submitted are legally and technically insufficient to support an acceptance determination.",
        bold_prefix="Finding 5 (Evaluation of Testing Execution and Sufficiency): "
    )

    add_p(
        "Rowan Bay Constructors' Daily Placement Log (Fill_Placement_Records_BlockA_SlabOnGrade.xlsx) confirms that Lift 6 was placed on July 8, 2026, following an eight-day hiatus (July 1 to July 7, 2026) in ambient temperatures ranging from 71 °F to 84 °F. The log indicates that 23 haul loads (nominal 14 CY/unit) were placed at an 8-inch loose thickness (~7.2 inches compacted) and rolled with 6 passes of the CS56B vibratory roller and 4 pneumatic passes. Notably, the Contractor's log recorded prior moisture loss issues during hot weather on June 26 and June 30, requiring a water truck on Lift 2 and Lift 5. On Lift 6, however, the Contractor bladed and compacted the lift without adequate moisture-conditioning water, resulting in the severely dry conditions recorded at Grid B-3 (FD-14 at 6.1%) and Grid G-2 (FD-17 at 5.8%).",
        bold_prefix="Finding 6 (Contractor Placement Operations and Environmental Context): "
    )

    add_p(
        "Specification Section 31 20 00 Article 3.4.C.3 explicitly mandates: 'Isolated failing tests may not be averaged with adjacent passing tests to demonstrate compliance. Acceptance is evaluated at each test location independently.' Furthermore, Article 3.7.C stipulates that 'Any lift not meeting Article 3.4.B, or any lift for which the ASTM D1557 Method C denominators used in reporting do not correspond to the material actually placed, shall be reworked as required by Article 3.4.C before any additional lift is placed.' Therefore, Lift 6 cannot be deemed acceptable by averaging the four tests, and constitutes non-conforming work requiring mandatory rework and retesting under Article 3.4.C.",
        bold_prefix="Finding 7 (Prohibition Against Averaging and Non-Conformance Classification): "
    )

    # -------------------------------------------------------------
    # 5. CONCLUSION AND RECOMMENDATION
    # -------------------------------------------------------------
    add_heading("5.  CONCLUSION AND RECOMMENDATION")
    add_p(
        "On the basis of the Contract Documents, the governing Modified Proctor standard (ASTM D1557 Method C, Report VMT-25-0918-P04), and the findings detailed above, Thelbridge Project Management Services issues the following formal acceptance determination for Item 054:",
        bold_prefix="DETERMINATION: "
    )
    
    # Big Callout for REJECTED
    p_det = doc.add_paragraph()
    p_det.paragraph_format.space_before = Pt(6)
    p_det.paragraph_format.space_after = Pt(8)
    p_det.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_det = p_det.add_run("REJECTED AS SUBMITTED")
    r_det.bold = True
    r_det.font.name = "Calibri"
    r_det.font.size = Pt(14)
    r_det.font.color.rgb = RGBColor(180, 0, 0)
    
    add_p(
        "Field Density Report No. SF-26-0708 is REJECTED due to the erroneous citation of ASTM D698 Standard Proctor, omission of moisture compliance evaluation, and unauthorized certification on density alone. Lift 6 engineered structural fill in the Block A slab-on-grade area (El. 748.6) is REJECTED as non-conforming work under Specification Section 31 20 00 Articles 3.4.B, 3.4.C, 3.4.D, and 3.7.C due to failing in-place moisture contents at test locations FD-14 (Grid B-3, 6.1% moisture) and FD-17 (Grid G-2, 5.8% moisture)."
    )

    add_subheading("Mandatory Prerequisites Required Before Anything Is Built on This Fill")
    add_p(
        "In accordance with Specification Section 31 20 00 Article 1.6.B ('No fill placement shall proceed on any lift until the preceding lift has been tested and accepted') and University Program Director Rachel Marlbeck's Owner Directive of July 6, 2026 ('no permanent work on Package A proceeds until Thelbridge has issued a written verification'), an absolute construction hold is placed on the Block A slab-on-grade pad. No overlying work—including the 3/4-inch capillary break drainage course, underslab utility trenches, vapor barrier membrane, reinforcement placement, or slab concrete casting—shall commence until all of the following items are formally in hand and approved in writing by Thelbridge:"
    )

    prereqs = [
        ("1. Issue Non-Conformance Notice (NCR) and Rework Protocol", "Rowan Bay Constructors shall receive formal notice of non-conformance. In accordance with Specification Section 31 20 00 Article 3.4.C.1, the Contractor shall rework the affected areas of Lift 6 (specifically the dry zones surrounding Grid B-3 and Grid G-2, extending to a minimum 30-foot buffer, or the entire pad if dry boundaries are not cleanly isolated) at the Contractor's sole expense. Rework shall consist of scarifying the compacted lift to a minimum depth of 8 inches, applying moisture-conditioning water uniformly via a calibrated distributor truck, thoroughly blending and discing the soil to achieve a uniform moisture content within 8.2% to 11.2% (targeting 9.2% optimum), and recompacting with the approved roller train (minimum 6 passes of Caterpillar CS56B vibratory smooth drum plus 4 passes of Caterpillar PS-150C pneumatic roller) per the approved test strip."),
        ("2. Independent Retesting by Testing Laboratory (ASTM D6938)", "Following rework, Vantree Materials Testing shall perform nuclear gauge retesting across the recompacted areas in accordance with Article 3.4.C.2. Retesting shall comprise a minimum of two (2) targeted tests directly at Grid B-3 and Grid G-2, plus two (2) random verification tests elsewhere across Lift 6. Both dry density (≥ 122.0 pcf) and moisture content (8.2% to 11.2%) must be independently satisfied on each retest."),
        ("3. Reissued and Sealed Field Density Report (SF-26-0708 Rev. 1)", "Vantree Materials Testing shall issue a corrected and re-sealed Field Density Report SF-26-0708 Rev. 1 (and/or accompanying Retest Report SF-26-0708-R1). The report must cite ASTM D1557 Method C (Report VMT-25-0918-P04: γd,max = 128.4 pcf, wopt = 9.2%) as the sole reference standard, report measured dry density, measured moisture content, true percent compaction, moisture deviation from optimum, and provide dual pass/fail determinations for all test locations, signed and sealed by Talia Brennard, PE."),
        ("4. Comprehensive Quality Audit of Underlying Lifts 1 through 5", "Because Vantree cited an incorrect reference Proctor on Lift 6, the Contractor and Testing Laboratory must submit the complete documentation package for Lifts 1 through 5 (Reports FDR-BA-01 through FDR-BA-05, comprising 15 nuclear gauge tests). Thelbridge Materials/QA shall audit all 15 underlying tests to verify that each lift was compacted to ≥ 95.0% of Modified Proctor (≥ 122.0 pcf) and within the 8.2% to 11.2% moisture range, confirming full compliance with Article 1.6.B before final pad sign-off."),
        ("5. Surface Protection and Subgrade Integrity Verification", "Per Specification Section 31 20 00 Article 3.8.A, the Contractor must protect the finished fill surface at El. 748.6 from desiccation, rainfall ponding, softening, and construction traffic. Prior to spreading the 3/4-inch capillary break course (Spec Article 2.3), Thelbridge and the Laboratory shall visually inspect and roll-verify the finished pad to ensure the structural fill remains firm, unyielding, graded to ±0.1 ft, and undamaged."),
        ("6. Written Materials Acceptance Record Closure by Thelbridge", "Upon successful completion and documentation of Items 1 through 5 above, Thelbridge Project Management Services will issue a revised Materials Acceptance Record closing Verification Register Item 054 and authorizing the release of subsequent slab-on-grade construction operations.")
    ]
    for p_title, p_desc in prereqs:
        add_bullet(f"{p_desc}", bold_prefix=f"{p_title}: ")

    # Signature Block
    p_sig_space = doc.add_paragraph()
    p_sig_space.paragraph_format.space_before = Pt(16)
    p_sig_space.paragraph_format.space_after = Pt(2)
    
    p_sig1 = doc.add_paragraph()
    p_sig1.paragraph_format.space_before = Pt(0)
    p_sig1.paragraph_format.space_after = Pt(1)
    r = p_sig1.add_run("Karen Tarbray")
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(10)

    p_sig2 = doc.add_paragraph()
    p_sig2.paragraph_format.space_before = Pt(0)
    p_sig2.paragraph_format.space_after = Pt(1)
    r = p_sig2.add_run("Materials / QA Reviewer")
    r.font.name = "Calibri"
    r.font.size = Pt(10)

    p_sig3 = doc.add_paragraph()
    p_sig3.paragraph_format.space_before = Pt(0)
    p_sig3.paragraph_format.space_after = Pt(1)
    r = p_sig3.add_run("Thelbridge Project Management Services - Owner's Representative")
    r.font.name = "Calibri"
    r.font.size = Pt(10)

    p_sig4 = doc.add_paragraph()
    p_sig4.paragraph_format.space_before = Pt(0)
    p_sig4.paragraph_format.space_after = Pt(6)
    r = p_sig4.add_run("July 15, 2026")
    r.font.name = "Calibri"
    r.font.size = Pt(10)

    # Concurrence by Project Engineer
    p_conc = doc.add_paragraph()
    p_conc.paragraph_format.space_before = Pt(8)
    p_conc.paragraph_format.space_after = Pt(1)
    r = p_conc.add_run("Concurrence and Hold-Point Enforcement:")
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(10)

    p_conc1 = doc.add_paragraph()
    p_conc1.paragraph_format.space_before = Pt(0)
    p_conc1.paragraph_format.space_after = Pt(1)
    r = p_conc1.add_run("Adrian Vance")
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(10)

    p_conc2 = doc.add_paragraph()
    p_conc2.paragraph_format.space_before = Pt(0)
    p_conc2.paragraph_format.space_after = Pt(1)
    r = p_conc2.add_run("Project Engineer (Structural / Geotechnical), Owner's Representative")
    r.font.name = "Calibri"
    r.font.size = Pt(10)

    p_conc3 = doc.add_paragraph()
    p_conc3.paragraph_format.space_before = Pt(0)
    p_conc3.paragraph_format.space_after = Pt(1)
    r = p_conc3.add_run("Thelbridge Project Management Services")
    r.font.name = "Calibri"
    r.font.size = Pt(10)

    p_conc4 = doc.add_paragraph()
    p_conc4.paragraph_format.space_before = Pt(0)
    p_conc4.paragraph_format.space_after = Pt(0)
    r = p_conc4.add_run("July 15, 2026")
    r.font.name = "Calibri"
    r.font.size = Pt(10)

    doc.save('/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx')
    print("Document successfully created and saved at /filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx")

build_materials_acceptance_record()
