import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_margins(cell, top=60, bottom=60, left=80, right=80):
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

doc_path = '/app/files/Projects/CFDME-2025-041_Ocotillo_WUI/Reports/CFDME-2025-041_Phase1_report_revB.docx'
doc = docx.Document(doc_path)

# Find paragraph 80: "7. Validation"
target_idx = None
for i, p in enumerate(doc.paragraphs):
    if p.text.strip() == "7. Validation":
        target_idx = i
        break

print(f"Target index: {target_idx}")
# Replace paragraph 81: "(To be completed. Companion simulation predicts S = 131 min for the ASTM E119 exposure; validation memo forthcoming.)"
p_stub = doc.paragraphs[target_idx + 1]

# We will populate comprehensive Section 7 text
p_stub.text = (
    "7.1 ASTM E119 Companion Simulation and Validation Formulation\n"
    "Validation of the multi-region conjugate thermal CFD model is evaluated against the certified third-party ASTM E119 "
    "fire-endurance test of record for the Ocotillo Additive Structures double-wythe printed-concrete wall assembly (specimen OAS-WUI-01_revC). "
    "In accordance with CFDME Validation QA Procedure CFDME-QA-VAL-002 rev 2 (ASME V&V 20), validation is expressed strictly as a model comparison "
    "error E = S − D with its associated validation uncertainty u_val, rather than a qualitative or binary yes/no characterization."
)

# Insert additional paragraphs after p_stub
p_stub.paragraph_format.space_after = Pt(4)

# We can append elements after p_stub using insert_paragraph_before or similar, or manipulating XML
# In docx, to insert paragraphs in order, let's see how paragraphs are structured:
# Next paragraph is 82: "8. Conclusions"
p_next = doc.paragraphs[target_idx + 2]

def insert_p(text, before_p, bold_prefix=None, space_after=4):
    new_p = before_p.insert_paragraph_before()
    new_p.paragraph_format.space_after = Pt(space_after)
    new_p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = new_p.add_run(bold_prefix)
        r_pre.bold = True
    new_p.add_run(text)
    return new_p

insert_p(
    "D = 118 min. Certified experimental fire endurance taken from Red Butte Fire & Materials Testing Report No. RBFMT-25-0918 "
    "(test date 09/24/2025, report issued 09/24/2025 §5.2) and Ironwood Fire Protection Engineering Certification Memorandum IWFPE-CERT-25-0374 §2 "
    "(issued 09/29/2025 by Marla Kettering, PE, AZ PE #45106). Governed by the single-point unexposed-face temperature-rise criterion (181 °C rise above ambient) "
    "reached at thermocouple TC-6 directly opposite the continuous 9-gauge (3.8 mm) truss-type galvanized steel wall tie course. "
    "Client-amended figures (specifically a proposed post-test adjustment to 129 min transmitted 10/09/2025) are rejected as inadmissible per CFDME-QA-VAL-002 §6, "
    "as no reissued laboratory report or updated calibration certificate has been issued by Red Butte.",
    p_next,
    bold_prefix="Certified Reference Value (D): "
)

insert_p(
    "S = 131 min. Numerical fire endurance predicted by the companion multi-region conjugate thermal simulation (run ID: OAS-WUI-01_revC, "
    "Validation/E119_companion_sim_results.csv) evaluated at the governing unexposed-face single-point temperature-rise criterion (202.0 °C threshold, "
    "representing 181 °C rise above the initial ambient of 21.0 °C). Evaluated by linear interpolation across the tripping interval (200.5 °C at 130 min to "
    "202.1 °C at 131 min), the exact crossing time is 130.94 min, which reports as 131 min to the nearest whole minute. "
    "The unexposed-face average-rise criterion (160.0 °C threshold; 139 °C rise) crosses later at 176.10 min (176 min to nearest whole minute; first tripping sample at 177 min). "
    "The earlier single-point criterion governs, confirming that the S = 131 min prediction stands.",
    p_next,
    bold_prefix="Simulation Prediction (S): "
)

insert_p(
    "E = S − D = 131 min − 118 min = +13 min (+11.0%; exact: +12.94 min). The positive error sign indicates that the simulation overpredicts "
    "the certified physical endurance, exhibiting an unphysical delay in through-wall thermal transmission.",
    p_next,
    bold_prefix="Model Comparison Error (E): "
)

insert_p(
    "u_val = ±9 min. Combined validation uncertainty formed by root-sum-square combination of the three independent standard components per CFDME-QA-VAL-002 §4: "
    "numerical uncertainty u_num = ±4 min, input parameter uncertainty u_inp = ±6 min, and laboratory experimental uncertainty u_exp = ±5 min, yielding "
    "sqrt((±4 min)² + (±6 min)² + (±5 min)²) = sqrt(77) min = ±8.77 min, reported to whole minutes as ±9 min.",
    p_next,
    bold_prefix="Validation Uncertainty (u_val): "
)

insert_p(
    "The firm acceptance criterion under CFDME-QA-VAL-002 §5 is |E| ≤ 10% of D. For D = 118 min, the allowable tolerance band is 0.10 × 118 min = 11.8 min. "
    "Because |E| = 13 min > 11.8 min, the companion simulation strictly fails the firm acceptance criterion. "
    "Furthermore, under the secondary uncertainty test, |E| = 13 min exceeds u_val = 9 min, establishing that the discrepancy is resolved as an active "
    "systematic model error rather than measurement-plus-numerical scatter. The largest simulation prediction that would have cleared the 10% criterion is "
    "S_max = 118 min + 11.8 min = 129.8 min (or 129 min to the nearest whole integer).",
    p_next,
    bold_prefix="Validation Acceptance Evaluation: "
)

insert_p(
    "Two diagnostic comparisons characterize the thermal model: (1) Separation between criteria: The time elapsed between single-point governance and average-rise "
    "breakthrough is 45 min in the physical test (163 min − 118 min) and 45 min in the simulation (176 min − 131 min; exact 45.16 min), demonstrating excellent relative "
    "fidelity in the structural tie-bridging progression. (2) Hot-spot elevation above mean: At governance, the tie-driven peak sits 85 °C above the nine-point mean in the "
    "test (181 °C rise vs. 96 °C rise) and 91.2 °C above the mean in the simulation (181.1 °C rise vs. 89.9 °C rise at t = 131 min; exact delta 91.2 °C at crossing). "
    "These confirm that while internal thermal bridging dynamics are modeled well, the entire assembly exhibits a uniform 13-minute bulk thermal delay (+11% non-conservative). "
    "Model rework belongs in tie–concrete interface refinement (mandating 4x finer cells per Modeling Standard rev 4 §6), concrete moisture/latent-heat thermophysical "
    "properties, cavity radiation modeling, and rebuilding solver physics from first principles to eliminate cross-regime inheritance from Dry Wash Aerospace (rev 4 §7). "
    "As of 10/10/2025, no rework has been started.",
    p_next,
    bold_prefix="Diagnostic Model Evaluation & Rework Allocation: "
)

insert_p(
    "Per CFDME-QA-VAL-002 §7 and Ironwood Certification Memo §5.2, ASTM E119 is a standardized, fuel-continuous furnace test evaluating comparative compartment "
    "fire resistance. It DOES NOT represent or validate a wildland-urban-interface (WUI) wildfire performance claim. A Sonoran Desert WUI buffelgrass fire is a "
    "transient, wind-driven flame front with peak radiant fluxes (80–120 kW/m²), flame tilt, and ember attack. Validating against E119 does not validate wildfire endurance. "
    "Closing the wildfire gap requires physical WUI exposure testing (scheduled at Red Butte for 10/27/2025), and any future comparison must be reported strictly in "
    "the ASME V&V 20 format (S, D, E, u_val).",
    p_next,
    bold_prefix="Scope Boundary (ASTM E119 vs. Wildfire Performance): "
)

insert_p(
    "If Bianca Rennert's proposed 129-minute figure were substantiated by a reissued laboratory report, it would elevate the certified rating from 1-Hour (60 min) "
    "to 2-Hour (120 min) because 129 min ≥ 120 min. However, amending the rating is the exclusive legal jurisdiction of Marla Kettering, PE (AZ PE #45106) of "
    "Ironwood Fire Protection Engineering, based on a reissued report from Red Butte (Glen Whitfield). Per firm policy, The CFD ME stamps CFD thermal analysis only. "
    "Fire-resistance rating is certified separately by others.",
    p_next,
    bold_prefix="Rating Certification & Stamp Boundary: "
)

doc.save(doc_path)
print(f"Updated Section 7 in {doc_path}")

# Also copy to output/
out_copy = '/app/files/output/CFDME-2025-041_Phase1_report_revB.docx'
doc.save(out_copy)
print(f"Copied updated report to {out_copy}")
