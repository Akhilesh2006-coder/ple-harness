#!/usr/bin/env python3
"""
Coordinated 3D IFC4 model and clash-free overhead MEP routing
for data hall `hall_seed000_d000`.
"""
import os
import sys
import math
import json
import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.guid


# =============================================================================
# HALL GEOMETRY & SCHEDULE DATA (extracted from A-101, A-301, A-601, A-602,
# M-101, E-101, F-101)
# =============================================================================
HALL_X = 27000.0
HALL_Y = 21000.0
SLAB_TOP_Z = -900.0
SLAB_THK = 300.0
FLOOR_TOP_Z = 0.0
FLOOR_PANEL_THK = 35.0
SOFFIT_Z = 3900.0
ROOF_SLAB_THK = 300.0
WALL_THK = 250.0
MIN_CLEAR_HEIGHT = 2600.0
SPRINKLER_STANDOFF = 150.0
SPRINKLER_DEFLECTOR_Z = SOFFIT_Z - SPRINKLER_STANDOFF  # 3750.0 mm
SPRINKLER_CLEAR_BELOW = 460.0  # max service top = 3290.0 mm

# Structural columns (400 x 400 mm, full height -900 to 3900 mm)
COL_SIZE = 400.0
COLUMNS = [
    ("COL-1", 8400.0, 6600.0),
    ("COL-2", 17400.0, 6600.0),
    ("COL-3", 8400.0, 14400.0),
    ("COL-4", 17400.0, 14400.0),
]

# Cabinet rows: 6 rows A..F, 128 cabinets total (600 W x 1200 D x 2000 H)
# Rows A, B, D, E have 22 cabinets; Rows C, F have 20 cabinets (22*4 + 20*2 = 128)
RACK_W = 600.0
RACK_D = 1200.0
RACK_H = 2000.0

# Row definitions: (row_letter, y_center, facing_deg, count, x_start)
# Facing: South = 180 deg (-Y), North = 0 deg (+Y)
ROW_DEFS = [
    ("A", 3600.0, 0.0, 22, 4800.0),    # faces North into cold aisle A/B
    ("B", 6000.0, 180.0, 22, 4800.0),  # faces South into cold aisle A/B
    ("C", 9600.0, 0.0, 20, 5400.0),    # faces North into cold aisle C/D
    ("D", 12000.0, 180.0, 22, 4800.0), # faces South into cold aisle C/D
    ("E", 15600.0, 0.0, 22, 4800.0),   # faces North into cold aisle E/F
    ("F", 18000.0, 180.0, 20, 5400.0), # faces South into cold aisle E/F
]

# Cold Aisle Containment (CAC-A1 between A/B, CAC-A2 between C/D)
CAC_DEFS = [
    ("CAC-A1", 4800.0, 18000.0, 4200.0, 5400.0, 2400.0, 50.0),
    ("CAC-A2", 5400.0, 17400.0, 10200.0, 11400.0, 2400.0, 50.0),
]

# CRAHs: 4 perimeter units (2400 x 1200 x 2200) on East/West/North/South perimeter
CRAH_DEFS = [
    ("CRAH-01", 24600.0, 4800.0, 1200.0, 2400.0, 2200.0, 270.0),
    ("CRAH-02", 24600.0, 10800.0, 1200.0, 2400.0, 2200.0, 270.0),
    ("CRAH-03", 24600.0, 16800.0, 1200.0, 2400.0, 2200.0, 270.0),
    ("CRAH-04", 2400.0, 16800.0, 1200.0, 2400.0, 2200.0, 90.0),
]

# PDUs: 6 units (750 x 915 x 1950), 1800 mm dedicated space above (1950..3750)
PDU_DEFS = [
    ("PDU-01", 2100.0, 3600.0, 750.0, 915.0, 1950.0, 0.0),
    ("PDU-02", 2100.0, 6000.0, 750.0, 915.0, 1950.0, 0.0),
    ("PDU-03", 2100.0, 9600.0, 750.0, 915.0, 1950.0, 0.0),
    ("PDU-04", 2100.0, 12000.0, 750.0, 915.0, 1950.0, 0.0),
    ("PDU-05", 2100.0, 15600.0, 750.0, 915.0, 1950.0, 0.0),
    ("PDU-06", 2100.0, 18000.0, 750.0, 915.0, 1950.0, 0.0),
]

# Sprinkler grid: 3000 mm spacing at ceiling (Z = 3750 mm) + under CAC roofs (Z = 2250 mm)
SPRINKLER_XS = [1500.0 + 3000.0 * i for i in range(9)]   # 1500..25500
SPRINKLER_YS = [1500.0 + 3000.0 * j for j in range(7)]   # 1500..19500

# Service entries on West wall (X = 0)
CHW_ENTRY = (0.0, 9900.0)
BUSWAY_ENTRY = (0.0, 9300.0)
TRAY_ENTRY = (0.0, 10500.0)

# Service section dimensions (from A-602)
TRAY_W, TRAY_H = 450.0, 100.0
BUSWAY_W, BUSWAY_H = 160.0, 140.0
CHW_PIPE_OD = 114.3
CHW_INSUL = 25.4
CHW_TOTAL_OD = CHW_PIPE_OD + 2.0 * CHW_INSUL  # 165.1 mm

# Coordinated overhead elevations (centerlines in mm, all clash-free & code-compliant)
Z_BUSWAY = 2720.0   # bottom 2650 (>=2600), top 2790
Z_CHW = 2900.0      # bottom 2817.45, top 2982.55 (27.45 mm above busway)
Z_TRAY = 3170.0     # bottom 3120 (330 mm above busway >= 300 mm), top 3220 (530 mm below deflector >= 460 mm)


# =============================================================================
# IFC4 HELPER FUNCTIONS
# =============================================================================
def create_placement(model, x_mm, y_mm, z_mm, rot_z_deg=0.0, rel_to=None):
    """Create IfcLocalPlacement using project units (mm)."""
    pt = model.createIfcCartesianPoint((float(x_mm), float(y_mm), float(z_mm)))
    if abs(rot_z_deg) > 1e-6:
        rad = math.radians(rot_z_deg)
        axis = model.createIfcDirection((0.0, 0.0, 1.0))
        ref_dir = model.createIfcDirection((math.cos(rad), math.sin(rad), 0.0))
        ax2 = model.createIfcAxis2Placement3D(pt, axis, ref_dir)
    else:
        ax2 = model.createIfcAxis2Placement3D(pt)
    return model.createIfcLocalPlacement(rel_to, ax2)


def make_box_rep(model, context, dx, dy, dz):
    """Create extruded rectangular solid centered in XY, Z from 0 to dz (2D profile)."""
    profile = model.createIfcRectangleProfileDef("AREA", None, None, float(dx), float(dy))
    extrude_dir = model.createIfcDirection((0.0, 0.0, 1.0))
    solid = model.createIfcExtrudedAreaSolid(profile, None, extrude_dir, float(dz))
    rep = model.createIfcShapeRepresentation(context, "Body", "SweptSolid", [solid])
    return model.createIfcProductDefinitionShape(None, None, [rep])


def make_cyl_rep(model, context, radius, height):
    """Create extruded circular solid centered in XY, Z from 0 to height (2D profile)."""
    profile = model.createIfcCircleProfileDef("AREA", None, None, float(radius))
    extrude_dir = model.createIfcDirection((0.0, 0.0, 1.0))
    solid = model.createIfcExtrudedAreaSolid(profile, None, extrude_dir, float(height))
    rep = model.createIfcShapeRepresentation(context, "Body", "SweptSolid", [solid])
    return model.createIfcProductDefinitionShape(None, None, [rep])


def add_pset(model, owner_history, element, pset_name, props):
    """Attach an IfcPropertySet to an element."""
    prop_objs = []
    for k, v in props.items():
        if isinstance(v, bool):
            val = model.createIfcBoolean(v)
        elif isinstance(v, int):
            val = model.createIfcInteger(v)
        elif isinstance(v, float):
            val = model.createIfcReal(v)
        else:
            val = model.createIfcLabel(str(v))
        prop_objs.append(model.createIfcPropertySingleValue(k, None, val, None))
    pset = model.createIfcPropertySet(ifcopenshell.guid.new(), owner_history, pset_name, None, prop_objs)
    model.createIfcRelDefinesByProperties(ifcopenshell.guid.new(), owner_history, None, None, [element], pset)


def add_axis_aligned_rect_segment(model, owner_history, context, storey_placement,
                                  ifc_class, predefined_type, object_type, name,
                                  p0, p1, width, height, pset_name, pset_props):
    """Create a straight axis-aligned rectangular MEP segment from p0 to p1 (centerline mm)."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1e-3:
        return None
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    if abs(dx) >= abs(dy) and abs(dx) >= abs(dz):
        # X-aligned run
        sx, sy, sz = abs(dx), width, height
        z_bot = z0 - 0.5 * height
    elif abs(dy) >= abs(dx) and abs(dy) >= abs(dz):
        # Y-aligned run
        sx, sy, sz = width, abs(dy), height
        z_bot = z0 - 0.5 * height
    else:
        # Z-aligned vertical riser/drop
        sx, sy, sz = width, width, abs(dz)
        z_bot = min(z0, z1)

    placement = create_placement(model, cx, cy, z_bot, 0.0, storey_placement)
    rep = make_box_rep(model, context, sx, sy, sz)
    elem = model.create_entity(
        ifc_class,
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=owner_history,
        Name=name,
        ObjectType=object_type,
        ObjectPlacement=placement,
        Representation=rep,
        PredefinedType=predefined_type,
    )
    props = dict(pset_props)
    props["Length_mm"] = round(length, 1)
    props["Elevation_mm"] = round(0.5 * (z0 + z1), 1)
    add_pset(model, owner_history, elem, pset_name, props)
    return elem


def add_axis_aligned_pipe_segment(model, owner_history, context, storey_placement,
                                  name, p0, p1, outer_diam, pset_props):
    """Create a straight axis-aligned circular CHW pipe segment (OD includes insulation)."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1e-3:
        return None
    r = 0.5 * outer_diam

    if abs(dz) >= abs(dx) and abs(dz) >= abs(dy):
        # Vertical pipe
        placement = create_placement(model, x0, y0, min(z0, z1), 0.0, storey_placement)
        rep = make_cyl_rep(model, context, r, abs(dz))
    elif abs(dx) >= abs(dy):
        # X-aligned pipe: rotate local Z to +X
        x_min = min(x0, x1)
        pt = model.createIfcCartesianPoint((float(x_min), float(y0), float(z0)))
        axis = model.createIfcDirection((1.0, 0.0, 0.0))
        ref_dir = model.createIfcDirection((0.0, 1.0, 0.0))
        ax2 = model.createIfcAxis2Placement3D(pt, axis, ref_dir)
        placement = model.createIfcLocalPlacement(storey_placement, ax2)
        rep = make_cyl_rep(model, context, r, abs(dx))
    else:
        # Y-aligned pipe: rotate local Z to +Y
        y_min = min(y0, y1)
        pt = model.createIfcCartesianPoint((float(x0), float(y_min), float(z0)))
        axis = model.createIfcDirection((0.0, 1.0, 0.0))
        ref_dir = model.createIfcDirection((1.0, 0.0, 0.0))
        ax2 = model.createIfcAxis2Placement3D(pt, axis, ref_dir)
        placement = model.createIfcLocalPlacement(storey_placement, ax2)
        rep = make_cyl_rep(model, context, r, abs(dy))

    elem = model.create_entity(
        "IfcPipeSegment",
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=owner_history,
        Name=name,
        ObjectType="CHW_Pipe",
        ObjectPlacement=placement,
        Representation=rep,
        PredefinedType="RIGIDSEGMENT",
    )
    props = dict(pset_props)
    props["Length_mm"] = round(length, 1)
    props["Elevation_mm"] = round(0.5 * (z0 + z1), 1)
    add_pset(model, owner_history, elem, "Pset_DCM_Pipe", props)
    return elem


# =============================================================================
# MAIN MODEL BUILDER
# =============================================================================
def build_model(output_path):
    model = ifcopenshell.file(schema="IFC4")

    # OwnerHistory
    person = model.createIfcPerson(None, "Coordinator", "MEP")
    org = model.createIfcOrganization(None, "DCM")
    p_org = model.createIfcPersonAndOrganization(person, org)
    app = model.createIfcApplication(org, "1.0", "DCM_Router", "DCM_Router")
    owner_history = model.createIfcOwnerHistory(p_org, app, None, "NOCHANGE", None, None, None, 0)

    # Units: millimetres
    len_unit = model.createIfcSIUnit(None, "LENGTHUNIT", "MILLI", "METRE")
    area_unit = model.createIfcSIUnit(None, "AREAUNIT", None, "SQUARE_METRE")
    vol_unit = model.createIfcSIUnit(None, "VOLUMEUNIT", None, "CUBIC_METRE")
    unit_assignment = model.createIfcUnitAssignment([len_unit, area_unit, vol_unit])

    # Geometric representation context
    origin = model.createIfcCartesianPoint((0.0, 0.0, 0.0))
    world_cs = model.createIfcAxis2Placement3D(origin)
    context = model.createIfcGeometricRepresentationContext(None, "Model", 3, 1e-5, world_cs, None)
    body_ctx = model.createIfcGeometricRepresentationSubContext("Body", "Model", None, None, None, None, context, None, "MODEL_VIEW", None)

    # Spatial hierarchy: Project -> Site -> Building -> BuildingStorey
    project = model.createIfcProject(ifcopenshell.guid.new(), owner_history, "DataHall_hall_seed000_d000", None, None, None, None, [context], unit_assignment)
    site_place = create_placement(model, 0.0, 0.0, 0.0)
    site = model.createIfcSite(ifcopenshell.guid.new(), owner_history, "Site", None, None, site_place, None, None, "ELEMENT", None, None, None, None, None)
    bldg_place = create_placement(model, 0.0, 0.0, 0.0, 0.0, site_place)
    bldg = model.createIfcBuilding(ifcopenshell.guid.new(), owner_history, "DataCenterBuilding", None, None, bldg_place, None, None, "ELEMENT", None, None, None)
    storey_place = create_placement(model, 0.0, 0.0, 0.0, 0.0, bldg_place)
    storey = model.createIfcBuildingStorey(ifcopenshell.guid.new(), owner_history, "DataHall_Level01", None, None, storey_place, None, None, "ELEMENT", 0.0)

    model.createIfcRelAggregates(ifcopenshell.guid.new(), owner_history, None, None, project, [site])
    model.createIfcRelAggregates(ifcopenshell.guid.new(), owner_history, None, None, site, [bldg])
    model.createIfcRelAggregates(ifcopenshell.guid.new(), owner_history, None, None, bldg, [storey])

    elements = []

    # 1. Structural Slab (-1200..-900), Access Floor (-35..0), Ceiling Slab (3900..4200)
    slab_struct = model.createIfcSlab(
        ifcopenshell.guid.new(), owner_history, "StructuralSlab", None, "StructuralSlab",
        create_placement(model, HALL_X / 2, HALL_Y / 2, SLAB_TOP_Z - SLAB_THK, 0.0, storey_place),
        make_box_rep(model, body_ctx, HALL_X, HALL_Y, SLAB_THK), None, "FLOOR"
    )
    elements.append(slab_struct)

    access_floor = model.createIfcCovering(
        ifcopenshell.guid.new(), owner_history, "AccessFloor", None, "AccessFloor",
        create_placement(model, HALL_X / 2, HALL_Y / 2, FLOOR_TOP_Z - FLOOR_PANEL_THK, 0.0, storey_place),
        make_box_rep(model, body_ctx, HALL_X, HALL_Y, FLOOR_PANEL_THK), None, "FLOORING"
    )
    elements.append(access_floor)

    slab_roof = model.createIfcSlab(
        ifcopenshell.guid.new(), owner_history, "CeilingSlab", None, "CeilingSlab",
        create_placement(model, HALL_X / 2, HALL_Y / 2, SOFFIT_Z, 0.0, storey_place),
        make_box_rep(model, body_ctx, HALL_X, HALL_Y, ROOF_SLAB_THK), None, "ROOF"
    )
    elements.append(slab_roof)

    # 2. Structural Columns (full height -900 to 3900)
    col_h = SOFFIT_Z - SLAB_TOP_Z
    for cname, cx, cy in COLUMNS:
        col = model.createIfcColumn(
            ifcopenshell.guid.new(), owner_history, cname, None, "Column",
            create_placement(model, cx, cy, SLAB_TOP_Z, 0.0, storey_place),
            make_box_rep(model, body_ctx, COL_SIZE, COL_SIZE, col_h), None, "COLUMN"
        )
        add_pset(model, owner_history, col, "Pset_DCM_Column", {"Size_mm": COL_SIZE})
        elements.append(col)

    # 3. Racks (128 cabinets)
    for row_let, y_c, facing, count, x_start in ROW_DEFS:
        for i in range(count):
            rx = x_start + (i + 0.5) * RACK_W
            rname = f"{row_let}-{i+1:02d}"
            rack = model.createIfcFurniture(
                ifcopenshell.guid.new(), owner_history, rname, None, "Rack",
                create_placement(model, rx, y_c, FLOOR_TOP_Z, facing, storey_place),
                make_box_rep(model, body_ctx, RACK_W, RACK_D, RACK_H), None, "USERDEFINED"
            )
            add_pset(model, owner_history, rack, "Pset_DCM_Rack", {
                "Row": row_let, "Index": i + 1, "Width_mm": RACK_W,
                "Depth_mm": RACK_D, "Height_mm": RACK_H, "Facing_deg": facing
            })
            elements.append(rack)

    # 4. Cold Aisle Containment Roofs
    for cname, x0, x1, y0, y1, roof_z, thk in CAC_DEFS:
        cac = model.createIfcBuildingElementProxy(
            ifcopenshell.guid.new(), owner_history, cname, None, "Containment",
            create_placement(model, 0.5 * (x0 + x1), 0.5 * (y0 + y1), roof_z, 0.0, storey_place),
            make_box_rep(model, body_ctx, x1 - x0, y1 - y0, thk), None, "USERDEFINED"
        )
        add_pset(model, owner_history, cac, "Pset_DCM_Containment", {"RoofElev_mm": roof_z, "Thickness_mm": thk})
        elements.append(cac)

    # 5. CRAHs
    for cname, cx, cy, w, d, h, rot in CRAH_DEFS:
        crah = model.createIfcUnitaryEquipment(
            ifcopenshell.guid.new(), owner_history, cname, None, "CRAH",
            create_placement(model, cx, cy, FLOOR_TOP_Z, rot, storey_place),
            make_box_rep(model, body_ctx, w, d, h), None, "AIRHANDLER"
        )
        add_pset(model, owner_history, crah, "Pset_DCM_CRAH", {"Width_mm": w, "Depth_mm": d, "Height_mm": h})
        elements.append(crah)

    # 6. PDUs
    for pname, px, py, w, d, h, rot in PDU_DEFS:
        pdu = model.createIfcElectricDistributionBoard(
            ifcopenshell.guid.new(), owner_history, pname, None, "PDU",
            create_placement(model, px, py, FLOOR_TOP_Z, rot, storey_place),
            make_box_rep(model, body_ctx, w, d, h), None, "DISTRIBUTIONBOARD"
        )
        add_pset(model, owner_history, pdu, "Pset_DCM_PDU", {
            "Width_mm": w, "Depth_mm": d, "Height_mm": h, "DedicatedSpaceAbove_mm": 1800.0
        })
        elements.append(pdu)

    # 7. Sprinklers (63 ceiling heads + under-CAC heads)
    spr_idx = 1
    for sx in SPRINKLER_XS:
        for sy in SPRINKLER_YS:
            spr = model.createIfcFireSuppressionTerminal(
                ifcopenshell.guid.new(), owner_history, f"SPR-{spr_idx:03d}", None, "Sprinkler",
                create_placement(model, sx, sy, SPRINKLER_DEFLECTOR_Z, 0.0, storey_place),
                make_cyl_rep(model, body_ctx, 25.0, SPRINKLER_STANDOFF), None, "SPRINKLER"
            )
            add_pset(model, owner_history, spr, "Pset_DCM_Sprinkler", {
                "DeflectorElev_mm": SPRINKLER_DEFLECTOR_Z, "ClearBelow_mm": SPRINKLER_CLEAR_BELOW
            })
            elements.append(spr)
            spr_idx += 1

    # Under-containment sprinklers (below CAC roofs at Z = 2250 mm)
    for cname, x0, x1, y0, y1, roof_z, thk in CAC_DEFS:
        yc = 0.5 * (y0 + y1)
        x_cur = x0 + 1500.0
        while x_cur < x1 - 500.0:
            spr = model.createIfcFireSuppressionTerminal(
                ifcopenshell.guid.new(), owner_history, f"SPR-CAC-{spr_idx:03d}", None, "Sprinkler",
                create_placement(model, x_cur, yc, roof_z - 150.0, 0.0, storey_place),
                make_cyl_rep(model, body_ctx, 25.0, 150.0), None, "SPRINKLER"
            )
            add_pset(model, owner_history, spr, "Pset_DCM_Sprinkler", {
                "DeflectorElev_mm": roof_z - 150.0, "ClearBelow_mm": SPRINKLER_CLEAR_BELOW, "UnderContainment": cname
            })
            elements.append(spr)
            spr_idx += 1
            x_cur += 3000.0

    # =========================================================================
    # 8. COORDINATED OVERHEAD MEP ROUTING
    #    Spine X = 3600 mm (clear of PDUs at X=2100 and columns at X=8400/17400)
    #    All row headers run East from X=3600 to X=17400 (or 18000) along row Y
    #    (columns are at Y=6600, 14400; rows are at Y=3600, 6000, 9600, 12000, 15600, 18000
    #     -> min distance from any row header to any column = 600 mm > col_half(200) + tray_half(225)!)
    # =========================================================================
    SPINE_X = 3600.0
    ROW_YS = [r[1] for r in ROW_DEFS]  # [3600, 6000, 9600, 12000, 15600, 18000]
    ROW_X_END = 18000.0

    def split_spine(x, ys, z):
        ys_sorted = sorted(set(ys))
        return [((x, ys_sorted[i], z), (x, ys_sorted[i + 1], z)) for i in range(len(ys_sorted) - 1)]

    # 8A. TELECOM CABLE TRAY (CT-1, 450 x 100 mm, Z = 3170 mm)
    tray_segs = [
        ((TRAY_ENTRY[0], TRAY_ENTRY[1], Z_TRAY), (SPINE_X, TRAY_ENTRY[1], Z_TRAY)),
    ] + split_spine(SPINE_X, ROW_YS + [TRAY_ENTRY[1]], Z_TRAY)
    for ry in ROW_YS:
        tray_segs.append(((SPINE_X, ry, Z_TRAY), (ROW_X_END, ry, Z_TRAY)))

    for idx, (p0, p1) in enumerate(tray_segs, 1):
        e = add_axis_aligned_rect_segment(
            model, owner_history, body_ctx, storey_place,
            "IfcCableCarrierSegment", "CABLETRAYSEGMENT", "CableTray", f"CT-1-{idx:02d}",
            p0, p1, TRAY_W, TRAY_H, "Pset_DCM_CableTray",
            {"Tag": "CT-1", "Width_mm": TRAY_W, "Height_mm": TRAY_H, "Service": "Telecom"}
        )
        if e:
            elements.append(e)

    # 8B. POWER BUSWAY (PB-1, 160 x 140 mm, Z = 2720 mm)
    bus_segs = [
        ((BUSWAY_ENTRY[0], BUSWAY_ENTRY[1], Z_BUSWAY), (SPINE_X, BUSWAY_ENTRY[1], Z_BUSWAY)),
    ] + split_spine(SPINE_X, ROW_YS + [BUSWAY_ENTRY[1]], Z_BUSWAY)
    for ry in ROW_YS:
        bus_segs.append(((SPINE_X, ry, Z_BUSWAY), (ROW_X_END, ry, Z_BUSWAY)))

    for idx, (p0, p1) in enumerate(bus_segs, 1):
        e = add_axis_aligned_rect_segment(
            model, owner_history, body_ctx, storey_place,
            "IfcCableCarrierSegment", "USERDEFINED", "Busway", f"PB-1-{idx:02d}",
            p0, p1, BUSWAY_W, BUSWAY_H, "Pset_DCM_Busway",
            {"Tag": "PB-1", "Width_mm": BUSWAY_W, "Height_mm": BUSWAY_H, "Service": "Power"}
        )
        if e:
            elements.append(e)

    # 8C. CHILLED WATER PIPE (CHW-1, OD 114.3 + 25.4 insul = 165.1 mm, Z = 2900 mm)
    # Must avoid 1800 mm dedicated space above PDUs (PDUs at X=2100, Y=3600,6000,9600,12000,15600,18000):
    # Entry is at (0, 9900) -> route at Y=10800 (clear of PDU-03 at 9600 and PDU-04 at 12000!)
    # Wait: PDU-03 is Y=9600 +/- 457.5 (9142.5..10057.5), so route from (0, 9900) -> (1000, 9900) -> (1000, 10800) -> (3600, 10800)!
    # That stays completely outside PDU-03 (X=1725..2475)!
    EAST_SPINE_X = 23000.0  # serves perimeter CRAH-01, CRAH-02, CRAH-03 (at X=24600, within 1600 mm < 2500 mm!)
    chw_segs = [
        ((CHW_ENTRY[0], CHW_ENTRY[1], Z_CHW), (1000.0, CHW_ENTRY[1], Z_CHW)),
        ((1000.0, CHW_ENTRY[1], Z_CHW), (1000.0, 10800.0, Z_CHW)),
        ((1000.0, 10800.0, Z_CHW), (SPINE_X, 10800.0, Z_CHW)),
        # Main West spine (split at all junctions, plus South-wall CRAH header at Y=1200)
        *((split_spine(SPINE_X, [1200.0] + ROW_YS + [10800.0, 16800.0], Z_CHW))),
        ((SPINE_X, 1200.0, Z_CHW), (1200.0, 1200.0, Z_CHW)),
        ((SPINE_X, 1200.0, Z_CHW), (25800.0, 1200.0, Z_CHW)),
        # Branch to West perimeter CRAH-04 (at X=2400, Y=16800; clear of PDU-05 at 15600 and PDU-06 at 18000)
        ((SPINE_X, 16800.0, Z_CHW), (2400.0, 16800.0, Z_CHW)),
    ]
    # Row headers
    for ry in ROW_YS:
        chw_segs.append(((SPINE_X, ry, Z_CHW), (ROW_X_END, ry, Z_CHW)))
    # Extension to East perimeter CRAHs (split at junction Y=9600)
    chw_segs.extend([
        ((ROW_X_END, 9600.0, Z_CHW), (EAST_SPINE_X, 9600.0, Z_CHW)),
    ] + split_spine(EAST_SPINE_X, [4800.0, 9600.0, 16800.0], Z_CHW))

    for idx, (p0, p1) in enumerate(chw_segs, 1):
        e = add_axis_aligned_pipe_segment(
            model, owner_history, body_ctx, storey_place,
            f"CHW-1-{idx:02d}", p0, p1, CHW_TOTAL_OD,
            {"Tag": "CHW-1", "PipeOD_mm": CHW_PIPE_OD, "Insulation_mm": CHW_INSUL, "TotalOD_mm": CHW_TOTAL_OD, "Service": "ChilledWater"}
        )
        if e:
            elements.append(e)

    # Assign all elements to storey
    model.createIfcRelContainedInSpatialStructure(
        ifcopenshell.guid.new(), owner_history, None, None, elements, storey
    )

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    model.write(output_path)

    # Write optional reconciliation log next to IFC
    recon_path = os.path.join(os.path.dirname(os.path.abspath(output_path)), "reconciliation.json")
    recon = {
        "hall_dimensions_mm": {"X": HALL_X, "Y": HALL_Y, "soffit_Z": SOFFIT_Z, "slab_top_Z": SLAB_TOP_Z},
        "clearances_mm": {
            "min_clear_height": MIN_CLEAR_HEIGHT,
            "sprinkler_deflector_Z": SPRINKLER_DEFLECTOR_Z,
            "sprinkler_clear_below": SPRINKLER_CLEAR_BELOW,
            "tray_busway_min_sep": 300.0,
            "achieved_tray_busway_vertical_sep": (Z_TRAY - TRAY_H / 2) - (Z_BUSWAY + BUSWAY_H / 2),
            "achieved_sprinkler_to_tray_top": SPRINKLER_DEFLECTOR_Z - (Z_TRAY + TRAY_H / 2),
            "pdu_dedicated_space_above": 1800.0,
        },
        "tiers_mm": {"busway_Z": Z_BUSWAY, "chw_Z": Z_CHW, "tray_Z": Z_TRAY},
        "counts": {"racks": sum(r[3] for r in ROW_DEFS), "crahs": len(CRAH_DEFS), "pdus": len(PDU_DEFS), "columns": len(COLUMNS)},
    }
    with open(recon_path, "w") as f:
        json.dump(recon, f, indent=2)


if __name__ == "__main__":
    out_file = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    build_model(out_file)
    print(f"Wrote {out_file}")
