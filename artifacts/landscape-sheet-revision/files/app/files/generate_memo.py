import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_element(name):
    return OxmlElement(name)

def set_cell_background(cell, fill_hex):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def build_memo_docx(filepath):
    doc = docx.Document()
    
    # Page setup - 0.75 in margins
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        
    # Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(10)
    normal_style.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(4)
    
    # Header block
    title_p = doc.add_paragraph()
    title_run = title_p.add_run("SUNDIAL ENGINEERING & SURVEY")
    title_run.font.name = 'Arial'
    title_run.font.size = Pt(16)
    title_run.font.bold = True
    title_run.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
    title_p.paragraph_format.space_after = Pt(2)
    
    sub_p = doc.add_paragraph()
    sub_run = sub_p.add_run("4720 South Rainbow Boulevard, Suite 210  |  Las Vegas, NV 89103  |  (702) 555-0142  |  NV COA #C-3874")
    sub_run.font.name = 'Calibri'
    sub_run.font.size = Pt(8.5)
    sub_run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    sub_p.paragraph_format.space_after = Pt(12)
    
    # Memo Details Table
    memo_table = doc.add_table(rows=6, cols=2)
    memo_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    memo_table.autofit = False
    
    memo_headers = [
        ("MEMORANDUM", ""),
        ("TO:", "Garrett Nokes, Vice President, Land Development, Callaway Land Partners"),
        ("FROM:", "Max Braddock, PE, Project Manager, Sundial Engineering & Survey"),
        ("DATE:", "October 31, 2026"),
        ("PROJECT:", "Desert Sage Ranch Phase 3 (Job No. 2201-03)"),
        ("SUBJECT:", "Evaluation of Comment L-4 Street Tree Revision, Resubmittal Schedule, Regulatory Risks, and Mandatory Critical-Path Actions for 11/30/2026 Resubmittal (IP-26-100288 / FM-26-100290 / TM-22-500041)")
    ]
    
    for i, (label, val) in enumerate(memo_headers):
        row = memo_table.rows[i]
        c0 = row.cells[0]
        c1 = row.cells[1]
        c0.width = Inches(1.3)
        c1.width = Inches(5.7)
        set_cell_margins(c0, 60, 60, 100, 100)
        set_cell_margins(c1, 60, 60, 100, 100)
        
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(2)
        r0 = p0.add_run(label)
        r0.font.bold = True
        r0.font.size = Pt(10)
        
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(val)
        r1.font.size = Pt(10)
        if i == 0:
            r0.font.size = Pt(13)
            r0.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
            set_cell_background(c0, "F0F4F8")
            set_cell_background(c1, "F0F4F8")
        elif i % 2 == 1:
            set_cell_background(c0, "FAFAFA")
            set_cell_background(c1, "FAFAFA")
            
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    
    def add_h1(text):
        h = doc.add_paragraph()
        r = h.add_run(text)
        r.font.name = 'Arial'
        r.font.size = Pt(12.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        return h

    def add_h2(text):
        h = doc.add_paragraph()
        r = h.add_run(text)
        r.font.name = 'Arial'
        r.font.size = Pt(11)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(2)
        h.paragraph_format.keep_with_next = True
        return h

    def add_p(text, bold_prefix="", italic=False):
        p = doc.add_paragraph()
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.font.bold = True
        r = p.add_run(text)
        r.font.italic = italic
        p.paragraph_format.space_after = Pt(4)
        return p

    def add_bullet(text, bold_prefix=""):
        p = doc.add_paragraph(style='List Bullet')
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.font.bold = True
        p.add_run(text)
        p.paragraph_format.space_after = Pt(3)
        return p

    # 1. Executive Summary & Core Recommendation
    add_h1("1. EXECUTIVE SUMMARY & COMMITMENT DETERMINATION")
    add_p("This memorandum provides Sundial Engineering & Survey’s professional evaluation of your directive dated October 22, 2026, requesting that Comment L-4 (street tree count) be redlined into the landscape package and resubmitted to Dale Yeoman at Clark County Public Works by November 30, 2026, while treating Comments L-2 (turf classification) and L-4 as clerical adjustments and relying on counsel's legal opinion regarding single-family turf exemptions.")
    
    add_p("COMMITMENT DETERMINATION: We CANNOT commit to the November 30, 2026 resubmittal date under the strategy proposed, nor can an 11/30 resubmittal achieve your target recordation date of December 18, 2026 or guarantee the survival of the tentative map. Furthermore, proceeding with the proposed approach poses an existential threat to Desert Sage Ranch Phase 3. Specifically:", bold_prefix="Bottom-Line Finding: ")
    
    add_bullet("An 11/30 Resubmittal Guarantees Missing the 12/18 Recordation Date: Under Clark County Public Works Development Review procedures, second-round technical review requires twenty (20) business days. Transmitting the package on November 30 pushes review completion to late December (December 29–30, 2026). Even with perfect plan approval, routing the final map for required statutory certificates (County Surveyor, Planning/Zoning, Nevada Division of Water Resources, and Southern Nevada Health District), executing the Subdivision Improvement Agreement (SIA), and posting the $5,357,000 performance bond cannot occur prior to year end.", bold_prefix="1. Review Clock Mechanics: ")
    add_bullet("The Hard Statutory Expiration Clock is December 23, 2026: Title Officer Neil Petrosyan’s email of 10/26/2026 advising that the tentative map is valid into 2028 is legally incorrect under Nevada law. Under NRS 278.360 and TM-22-500041 Condition 10, because Desert Sage Ranch Phases 1 & 2 was recorded on December 23, 2024, Phase 3 is a successive final map that must be presented to the governing body within exactly two (2) years of that recording date. The absolute deadline is DECEMBER 23, 2026. Failure to present the final map terminates all subdivision proceedings by operation of law. Comprehensive Planning has confirmed in writing that statutory extensions cannot be granted prior to expiration.", bold_prefix="2. Imminent Statutory Map Expiration (NRS 278.360): ")
    add_bullet("Counsel’s Turf Exemption Argument Will Cause Second-Round Rejection: Relying on Vogel & Marsh’s memo asserting that the common-area park (Parcel A / Parcel D) is exempt from the AB 356 nonfunctional turf mandate due to single-family R-2 zoning directly violates Southern Nevada Water Authority (SNWA) Compliance Bulletin WRC-2024-07 (Section 2) and Clark County Code (CCC) Title 30 sec. 30.64.030(j). SNWA rules explicitly state that zoning is irrelevant and that common-area parcels outside residential lot lines are fully subject to the prohibition. Because playground amenities were deleted during Callaway's July value engineering (VE), all 18,400 sf of turf on Sheet L-3 is nonfunctional turf. Submitting counsel’s letter without redesign will result in an immediate second-round rejection, extinguishing our statutory runway.", bold_prefix="3. Fatal Flaw in Turf Exemption Strategy (Comments L-2 & L-3): ")
    add_bullet("Comment L-4 is a Major Engineering Redesign, Not a Clerical Redline: Comment L-4 requires adding 150 street trees (increasing from 58 to 208 trees across 4,160 linear feet of frontage). These trees are located on Sheet L-2 (streetscapes), not Sheet L-4 (entry monument). Adding 150 trees requires full geometric replatting on L-2 to resolve conflicts with sight visibility triangles (CCC 30.52.025 / Condition 3), underground utilities, fire hydrant clearances, and streetlights; updating the Sheet L-1 Plant Schedule; and recalculating annual irrigation demand, which jumps by 300,000 gallons/year (+0.92 acre-feet/year). Bea Cortland, PLA, cannot seal non-compliant drawings.", bold_prefix="4. Misconception Regarding Comment L-4 Scope: ")
    add_bullet("The Sewer Capacity Confirmation Has Expired: CCWRD Capacity Confirmation CCWRD-SCC-2025-1187 expired on September 30, 2026. Comment U-2 and Condition 22 require all utility confirmations to be current at plan approval. The resubmittal package is incomplete without an executed CCWRD extension.", bold_prefix="5. Expired Utility Clearance (Comment U-2): ")
    add_bullet("Enterprise Town Advisory Board (TAB) Procedural Trap: Homeowners are organized to protest the deletion of park play amenities during public comment at the November 18, 2026 TAB meeting (as notified by Sagebrook Community Management). If the TAB or Planning Commission determines that deleting play amenities or altering park turf constitutes a 'significant change' under Condition 14, an agendized TAB hearing will be required. The application deadline for the 11/18 TAB meeting expired on 10/28/2026; the next meeting is 12/16/2026 (deadline 11/25). A formal hearing referral will push approval into 2027, killing the tentative map.", bold_prefix="6. Community / TAB Risk (Condition 14): ")

    # 2. Regulatory & Numerical Code Limits
    add_h1("2. STATUTORY, CODE, AND JURISDICTIONAL LIMITS (DESIGN BASELINE)")
    add_p("To ensure rigorous quality control and technical compliance, all applicable statutory, regulatory, and design limits governing this resubmittal are tabulated below. Every parameter has been verified against cited code clauses, agency conditions, and project drawings:")

    # Table of Limits
    lim_table = doc.add_table(rows=1, cols=4)
    lim_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    lim_table.autofit = False
    
    col_widths = [Inches(1.8), Inches(1.4), Inches(2.3), Inches(1.5)]
    headers = ["Governing Authority / Clause", "Parameter / Metric", "Mandated Limit / Standard", "Phase 3 Status / Variance"]
    hdr_row = lim_table.rows[0]
    for j, h_text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = col_widths[j]
        set_cell_margins(cell, 80, 80, 100, 100)
        set_cell_background(cell, "003366")
        p = cell.paragraphs[0]
        r = p.add_run(h_text)
        r.font.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        
    code_limits_data = [
        ("NRS 278.360 & TM-22-500041 Condition 10", "Successive Final Map Presentation Deadline", "Max 2 years from recording of immediately preceding final map (Phases 1 & 2 recorded 12/23/2024)", "Hard deadline: 12/23/2026. Failure terminates all proceedings. (Neil Petrosyan's 2028 claim is false)."),
        ("CCC Title 30 Ch. 30.64 & Comment L-4", "Street Frontage Tree Density", "1 tree per 20 linear feet of arterial/collector street frontage", "4,160 LF frontage requires 208 trees. Only 58 shown on L-2 (Deficit: 150 trees)."),
        ("CCC Title 30 sec. 30.64.030(j) & Condition 25", "Streetscape Turf Setback", "No turf in streetscapes, medians, R/W, or within 10 ft of street/curb", "Compliant on L-2 (all desert planting in streetscape; 10-ft setback verified)."),
        ("Nevada AB 356 & SNWA Bulletin WRC-2024-07", "Nonfunctional Turf Conversion Deadline", "12/31/2026 conversion deadline for all properties except individual SFR lots", "Parcel A carries 18,400 sf spray turf without play amenities. Legally 100% nonfunctional."),
        ("SNWA Bulletin WRC-2024-07 Sec. 3.1", "Functional Playground Turf", "Turf must lie within designated play area with installed play equipment", "0 sf play equipment shown (VE cut). 18,400 sf fails functional test."),
        ("CCC Section 30.52.025 & Condition 3", "Sight Visibility Triangles", "Unobstructed sight zones at all intersections and driveways (min 10'x10' to 30'x30')", "New street trees must be kept clear of sight visibility triangles."),
        ("CCWRD Confirmation CCWRD-SCC-2025-1187 & Condition 22", "Sewer Capacity Validity", "Valid 1 year from issuance. Must be current at plan approval.", "EXPIRED 09/30/2026. Immediate renewal application required."),
        ("LVVWD Will-Serve LVVWD-WS-2026-3341 & Condition 21", "Water Service Commitment", "Valid 2 years (expires 07/22/2028) or until map recordation", "Current for 60 lots; must re-verify landscape meter capacity for +150 trees."),
        ("CC-PW Development Review Procedures", "Second-Round Review Turnaround", "20 business days from complete submittal", "11/30 submittal completes review ~12/29-12/30 (misses 12/18 & 12/23)."),
        ("TM-22-500041 Condition 14", "Significant Change to Approved Plans", "Design review hearing before TAB and Planning Commission prior to approval", "Must avoid triggering formal TAB referral; submittal cutoff for 11/18 TAB was 10/28."),
        ("DSR Phases 1 & 2 Map (Bk 175, Pg 60)", "North Boundary Dry Utility Easement", "20.00-ft wide easement. No trees, walls, or permanent structures permitted.", "Sheet C-8 and landscape plans must maintain zero tree encroachment.")
    ]
    
    for row_idx, data in enumerate(code_limits_data):
        row = lim_table.add_row()
        bg = "FFFFFF" if row_idx % 2 == 0 else "F7F9FB"
        for j, text in enumerate(data):
            cell = row.cells[j]
            cell.width = col_widths[j]
            set_cell_margins(cell, 50, 50, 80, 80)
            set_cell_background(cell, bg)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(text)
            r.font.size = Pt(8.5)
            if j == 0:
                r.font.bold = True

    # 3. Comment L-4 Technical Analysis
    add_h1("3. TECHNICAL ANALYSIS: COMMENT L-4 STREET TREE REVISION & WATER IMPACTS")
    add_h2("3.1 Frontage Breakdown and Tree Deficit")
    add_p("Clark County Public Works Comment L-4 states: 'Street frontage planting shall meet the Title 30 ch. 30.64 standard of one (1) tree per twenty (20) linear feet of street frontage. Based on 4,160 linear feet of frontage, 208 trees are required; 58 trees are shown. Provide revised planting plan and a revised annual irrigation demand with the resubmittal.'")
    add_p("A rigorous check against the approved Sheet L-2 Streetscape Frontage Summary and the civil street layout confirms the following geometry:")
    
    add_bullet("Windmill Lane (North Frontage, Phase 3 Extension): 2,560 LF. Sheet L-2 currently shows 34 trees (spaced at ~75 ft O.C.). At 1:20 LF, 128 trees are required. Deficit: 94 trees.")
    add_bullet("Phase 3 Interior Collector (Both Sides): 1,180 LF total frontage (590 LF street centerline). Sheet L-2 currently shows 16 trees (spaced at ~70 ft O.C.). At 1:20 LF, 59 trees are required. Deficit: 43 trees.")
    add_bullet("Rainbow Boulevard Entry Frontage (East Side): 420 LF. Sheet L-2 currently shows 8 trees (spaced at ~50 ft O.C.). At 1:20 LF, 21 trees are required. Deficit: 13 trees.")
    add_bullet("Total Frontage & Tree Count: Total frontage is exactly 4,160 LF. Required trees = 208. Current trees = 58. Total net deficit = 150 street trees.")

    add_h2("3.2 Downstream Spatial and Utility Engineering Conflicts")
    add_p("Integrating 150 additional trees into the 4,160 LF frontage cannot be executed as a 'clerical redline' for the following physical reasons:")
    add_bullet("Sight Visibility Triangles (SVT): Section 30.52.025 and TM Condition 3 require sight zones at all street intersections and lot driveway approaches. Trees placed within sight triangles must be selected and pruned to maintain clear visibility between 3.5 ft and 8.0 ft above finish curb grade, or offset outside the triangle. Spacing along the Interior Collector must be carefully clustered around driveways.")
    add_bullet("Fire Hydrant and Utility Infrastructure Clearances: Under Clark County Fire Department (CCFD) and Uniform Design and Construction Standards (UDACS), trees must maintain a minimum 5-foot horizontal clearance from fire hydrants and 5 feet from water service meters, sewer laterals, and dry utility vaults. Priya Sarwal must back-check the revised L-2 planting layout against Sheets C-2 (geometry), C-8 (storm drain), and the Dry Utility Composite.")
    add_bullet("20-Foot Dry Utility Easement Along North Boundary: Recorded Phase 1 & 2 plat (Book 175, Page 60) reserves a 20-ft private dry utility easement along the north boundary of the Phase 3 remainder parcel, which explicitly prohibits tree planting. Survey and civil teams must confirm that no revised planting encroaches into this restricted corridor.")

    add_h2("3.3 Recalculation of Annual Irrigation Demand (Water Budget)")
    add_p("Per TM Condition 27, an updated Irrigation Demand Worksheet must accompany the resubmittal. Bea Cortland's baseline worksheet (dated 08/15/2026) utilizes standard SNWA planning factors:")
    add_bullet("Tree Application Rate: 2,000 gallons per tree per year (via drip bubblers on dedicated circuits).")
    add_bullet("Current Tree Inventory: 58 street trees + 6 entry accent trees (Sheet L-4) + 10 park shade trees (Sheet L-3) = 74 trees total. Current annual tree volume = 148,000 gallons = 0.454 acre-feet/year.")
    add_bullet("Revised Tree Inventory (L-4 Compliance): 208 street trees + 6 entry accent trees + 10 park shade trees = 224 trees total. Revised annual tree volume = 224 × 2,000 = 448,000 gallons = 1.375 acre-feet/year.")
    add_bullet("Water Demand Impact: Increasing the street tree count adds 300,000 gallons/year (0.921 acre-feet/year) of water demand (+203% increase in tree irrigation).")
    add_bullet("Total Landscape Water Budget: Current total demand is 3.28 ac-ft/yr (2.32 ac-ft spray turf + 0.51 ac-ft drip planting + 0.45 ac-ft trees). With 208 street trees and unmitigated turf, total annual irrigation demand rises to 4.20 acre-feet/year.")
    add_bullet("Meter & Backflow Hydraulic Check: The dedicated landscape services (1-1/2\" meter at Parcel A; 3/4\" meter at Entry Monument) must be evaluated by Ocotillo to ensure maximum instantaneous demand does not exceed LVVWD meter continuous-duty ratings. If separate meters are required along Windmill Lane, civil utility plans (C-1) and LVVWD service applications must be revised.")

    # 4. Critical Flaws in Strategy
    add_h1("4. ANALYSIS OF STRATEGIC PITFALLS: TURF EXEMPTION & NRS 278.360 CLOCK")
    add_h2("4.1 Fatal Flaw in Counsel's Turf Exemption Argument (Comments L-2 & L-3)")
    add_p("You instructed Sundial to 'treat L-2 and L-4 as clerical redlines' and to use Adrienne Vogel’s memo asserting that Desert Sage Ranch Phase 3 is exempt from the AB 356 nonfunctional turf prohibition because the parent parcel is zoned R-2 detached single-family residential. As your Engineer of Record, we must advise in the strongest possible terms that this position is legally untenable and will trigger immediate plan rejection:")
    add_bullet("SNWA Compliance Bulletin WRC-2024-07, Section 2 ('Properties Subject to the Prohibition') directly addresses and rejects counsel's argument verbatim: 'A property is within the carve-out only where the turf in question lies inside the recorded boundary of an individually-owned single-family residential lot. Turf lying outside those boundaries... is not within the carve-out. Developers, landscape architects, and HOA managers are cautioned that the presence of a single-family residential zoning designation on the underlying parcel does not confer the carve-out on common-area turf within that parcel; the operative distinction is the lot line, not the zoning district.'", bold_prefix="Direct Rejection by SNWA: ")
    add_bullet("Parcel A (Common-Area Park) is an HOA parcel. Under Section 3.1, turf is only considered 'functional playground turf' if it is located within a 'designated play area' containing installed playground amenities (slides, swings, climbing structures).", bold_prefix="Loss of Functional Status via VE: ")
    add_bullet("Because Callaway value-engineered out all play equipment during the July 2026 design pass, the 18,400 sf of turf on Sheet L-3 consists solely of passive turf. Under Nevada AB 356 and Title 30 sec. 30.64.030(j), all 18,400 sf is legally nonfunctional turf and is strictly prohibited after 12/31/2026.", bold_prefix="Strict Prohibition: ")
    add_bullet("Dale Yeoman's Comment L-2 specifically demands a functional turf classification tabulation, and Comment L-3 requires a revised compliance note citing Title 30 sec. 30.64.030(j). If Sundial submits counsel's exemption letter, Public Works and Planning will reject the response on round two. Per Yeoman's letter (p. 5), unaddressed comments are repeated, and second-round rejection will push the approval cycle past the statutory expiration date.", bold_prefix="Public Works Rejection: ")

    add_h2("4.2 The NRS 278.360 Statutory Clock & Neil Petrosyan's Fatal Advice")
    add_p("On October 26, 2026, Title Officer Neil Petrosyan informed you that TM-22-500041 has runway to March 14, 2028 based on a four-year base clock from tentative approval plus a two-year extension. THIS ADVICE IS LEGALLY INCORRECT AND DANGEROUS TO RELY UPON:")
    add_bullet("Statutory Rule for Phased Maps: NRS 278.360(1)(a) establishes that the 4-year clock applies ONLY to the presentation of the first final map in a series. For successive maps, NRS 278.360(1)(b) mandates: 'Each successive final map in the same series must be presented within two (2) years after the date on which the immediately preceding final map is recorded.'", bold_prefix="NRS 278.360 Successive Map Standard: ")
    add_bullet("Operative Preceding Map Date: The preceding map (Phases 1 & 2, Book 175, Page 60) was recorded on DECEMBER 23, 2024. Therefore, the absolute statutory deadline to present the Phase 3 final map (FM-26-100290) is DECEMBER 23, 2026.", bold_prefix="Hard Deadline is December 23, 2026: ")
    add_bullet("Mandatory Termination: NRS 278.360 and TM Condition 10 explicitly state: 'Failure to timely present a map terminates all proceedings relating to the subdivision.' Missing December 23, 2026 extinguishes the tentative map automatically.", bold_prefix="Subdivision Forfeiture: ")
    add_bullet("No Advance Extension Permitted: When Callaway applied for an extension of time in October 2024, Odette Marchetti (Principal Planner) issued a formal determination on December 30, 2024 declining to act because under NRS 278.360, the County has no jurisdictional authority to grant an extension before the presentation period has expired. No extension exists today.", bold_prefix="County Confirmation: ")

    add_h2("4.3 Schedule Mechanics: Why Submitting on 11/30 Misses Both 12/18 and 12/23")
    add_p("The schedule arithmetic demonstrates why holding the resubmittal until November 30 will fail:")
    add_bullet("County Review Turnaround: CC-PW Development Review requires twenty (20) business days for second-round review. Submitting on Monday, November 30 means review completion will not occur until Wednesday, December 30, 2026 (accounting for County holidays on December 24 and 25).")
    add_bullet("Post-Review Routing Sequence: Following technical plan approval, the final map cannot be recorded immediately. It requires: (i) final signature routing on Mylar sets through the County Surveyor, Zoning Administrator, Division of Water Resources, and Southern Nevada Health District (minimum 5 to 7 business days); (ii) execution of the Subdivision Improvement Agreement (SIA); and (iii) posting of the $5,357,000 performance bond.")
    add_bullet("Recordation and Statutory Failure: An 11/30 submittal makes your December 18 target physically impossible and blows past the December 23 statutory cliff under NRS 278.360. If the map is not approved and presented to the Board by December 23, the entire Phase 3 development right lapses.")

    # 5. Enterprise TAB and HOA Politics
    add_h1("5. ENTERPRISE TAB CALENDAR AND HOA AMENITY EXPOSURE")
    add_p("On October 17, 2026, Ruthann Meeker of Sagebrook Community Management notified Callaway and Sundial that Phase 1/2 homeowners are organized to attend the November 18, 2026 Enterprise Town Advisory Board (TAB) meeting to publicly protest the deletion of playground amenities from Phase 3:")
    add_bullet("Condition 14 Design Review Mandate: Condition 14 of TM-22-500041 stipulates: 'Any significant change to approved plans, including but not limited to landscape and streetscape treatments in common areas, shall be subject to design review as a public hearing before the applicable Town Advisory Board and Planning Commission prior to staff-level action.'")
    add_bullet("TAB Calendar Deadlines: Per the official Enterprise TAB 2026 calendar, the 21-day application submittal deadline for the November 18 meeting was OCTOBER 28, 2026. That deadline has already passed. The next regular TAB meeting is December 16, 2026 (submittal cutoff: November 25, 2026).")
    add_bullet("The Danger of TAB Referral: If homeowner testimony at the 11/18 meeting prompts the TAB Chair (Lorna Pike) or Planning staff (Odette Marchetti) to deem the landscape alterations a 'significant change' under Condition 14, the resubmittal will be pulled from administrative review and scheduled for public hearing on December 16. That would make presenting the final map before December 23 impossible, resulting in the termination of the subdivision.")
    add_bullet("Recommended Mitigation: We must prevent an agendized TAB hearing at all costs. Callaway must immediately engage the HOA Board and commit to restoring the playground amenities in Parcel A (matching Phase 1/2). Restoring the amenities eliminates the homeowners' grievance, ensures compliance with SNWA playground turf rules, and allows Odette Marchetti to treat the landscape resubmittal as routine administrative compliance under Condition 25 rather than a significant change under Condition 14.")

    # 6. Action Plan & What Has to Happen First
    add_h1("6. MANDATORY ACTION PLAN: WHAT HAS TO HAPPEN FIRST")
    add_p("To avoid map forfeiture, satisfy Public Works comments, and salvage the project schedule, the following sequential action items must be executed immediately. The resubmittal date must be ACCELERATED from November 30 to mid-November (target: November 16–20, 2026):")

    steps_data = [
        ("Step 1 (Immediate)", "Client Scope & Policy Pivot", "Callaway Land Partners (Garrett Nokes)", "11/02/2026", "Authorize restoration of Phase 1/2 playground amenities (~4,200 sf designated play area) in Parcel A and conversion of remaining ~14,200 sf turf to desert landscape. Formally abandon counsel's single-family turf exemption theory."),
        ("Step 2 (Urgent)", "Emergency Sewer Capacity Renewal", "Sundial PM (Max Braddock) / CCWRD (Vince Alarid)", "11/02/2026", "Submit written renewal application for expired Sewer Capacity Confirmation CCWRD-SCC-2025-1187 (expired 09/30/2026) to ensure currency at plan approval per Comment U-2 and Condition 22."),
        ("Step 3 (Urgent)", "Comprehensive Planning Map Clock Alignment", "Sundial PM (Max Braddock) / Planning (Odette Marchetti)", "11/04/2026", "Meet with Odette Marchetti to formalize the NRS 278.360 presentation timeline (12/23/2026 hard deadline) and secure written confirmation that landscape plan adjustments will be processed administratively under Condition 25."),
        ("Step 4 (Urgent)", "HOA Outreach & TAB De-escalation", "Callaway (Garrett Nokes) / Sagebrook (Ruthann Meeker)", "11/06/2026", "Conduct working session with Sagebrook and HOA leadership. Present the restored playground plan to satisfy community concerns and prevent homeowner protests at the 11/18 TAB meeting."),
        ("Step 5 (Technical)", "Landscape Plan Redesign & Sealing", "Ocotillo Landscape Studio (Bea Cortland, PLA)", "11/13/2026", "Fully replat Sheet L-2 with 208 street trees clear of utilities and SVTs. Revise Sheet L-3 for 4,200 sf functional playground turf + 14,200 sf desert conversion. Update Sheet L-1 plant schedule, compliance note, and seal all sheets L-1 through L-4 (Comments L-1, L-2, L-3, L-4, L-5, L-6)."),
        ("Step 6 (Technical)", "Recalculate Irrigation Demand Worksheet", "Ocotillo Landscape Studio (Bea Cortland, PLA)", "11/13/2026", "Recalculate annual water budget: +150 trees (+0.92 ac-ft/yr) offset by -14,200 sf turf conversion (-1.79 ac-ft/yr), yielding a net REDUCTION in overall irrigation demand to ~2.74 ac-ft/yr. Submit to LVVWD."),
        ("Step 7 (Technical)", "Civil & Mapping Comment Closeout", "Sundial Engineering (Priya Sarwal / Marcus Halvorsen)", "11/13/2026", "Complete civil updates: C-9 basin summary (G-3, G-4), C-8 storm drain HGL/cover (G-5), C-4/C-7 contours (G-2), ESC sheet with NVR100000 NOI (G-8), dry utility composite alignment (U-1, U-5), CCFD access (F-1), and M-2 through M-7 mapping closure."),
        ("Step 8 (Submittal)", "Accelerated Resubmittal to Public Works", "Sundial / Callaway", "11/16–11/20/2026", "Transmit complete resubmittal package to Dale Yeoman 10–14 days ahead of 11/30. Request expedited/parallel review to clear second-round comments by December 11–15."),
        ("Step 9 (Closing)", "SIA, Bonding, Certificate Routing & Map Presentation", "Callaway / Sundial Survey / County Agencies", "12/01–12/18/2026", "Execute Owner's Certificate (M-5); post $5,357,000 performance bond; route Mylar sets to County Surveyor, Planning, DWR, and SNHD (M-6); present FM-26-100290 to Board of County Commissioners prior to 12/23/2026.")
    ]

    action_table = doc.add_table(rows=1, cols=5)
    action_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    action_table.autofit = False
    
    act_widths = [Inches(1.2), Inches(1.5), Inches(1.5), Inches(0.9), Inches(1.9)]
    act_hdrs = ["Phase / Step", "Action Item", "Owner", "Target Date", "Scope & Deliverable"]
    hdr_row2 = action_table.rows[0]
    for j, h_text in enumerate(act_hdrs):
        cell = hdr_row2.cells[j]
        cell.width = act_widths[j]
        set_cell_margins(cell, 80, 80, 100, 100)
        set_cell_background(cell, "003366")
        p = cell.paragraphs[0]
        r = p.add_run(h_text)
        r.font.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for row_idx, data in enumerate(steps_data):
        row = action_table.add_row()
        bg = "FFFFFF" if row_idx % 2 == 0 else "F7F9FB"
        for j, text in enumerate(data):
            cell = row.cells[j]
            cell.width = act_widths[j]
            set_cell_margins(cell, 50, 50, 80, 80)
            set_cell_background(cell, bg)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(text)
            r.font.size = Pt(8.0)
            if j == 0 or j == 1:
                r.font.bold = True

    # 7. Signature Block
    add_h1("7. CONCLUSION AND SIGNATURE")
    add_p("Sundial is fully mobilized to assist Callaway Land Partners in bringing Desert Sage Ranch Phase 3 to successful approval and recordation. However, holding to the current course — relying on an invalid turf exemption, ignoring the expired CCWRD sewer confirmation, treating 150 street trees as a minor redline, and resubmitting on November 30 under the illusion of runway to 2028 — will guarantee failure and map expiration.")
    add_p("By pivoting immediately on Monday morning to restore park amenities, renewing sewer capacity, redesigning Sheet L-2, and accelerating the submittal to November 16–20, we can satisfy Dale Yeoman's review team, keep the application on an administrative track, and present the final map safely prior to the December 23, 2026 statutory cliff.")
    
    sig_p = doc.add_paragraph()
    sig_p.paragraph_format.space_before = Pt(16)
    sig_p.paragraph_format.keep_with_next = True
    r = sig_p.add_run("Respectfully submitted,\nSUNDIAL ENGINEERING & SURVEY\n\n\n____________________________________________\nMax Braddock, PE\nProject Manager\nNevada PE #19442  |  Sundial Job No. 2201-03\nmbraddock@sundialensv.com  |  (702) 555-0144")
    r.font.size = Pt(10)
    
    doc.save(filepath)
    print("Saved DOCX to:", filepath)

if __name__ == "__main__":
    docx_path = "/app/files/output/MEMORANDUM_Callaway_Land_Partners_10312026.docx"
    build_memo_docx(docx_path)
