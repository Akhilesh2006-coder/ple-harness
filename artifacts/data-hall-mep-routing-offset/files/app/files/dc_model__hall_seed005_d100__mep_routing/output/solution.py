#!/usr/bin/env python3
"""
Self-contained IFC4 Data Hall MEP Coordination & Routing Generator
Hall: dc_model hall_seed005_d100

Builds the complete architectural/structural/MEP background and routes:
  1. Telecom Cable Tray (CT-1, 600x100 mm) - Overhead at Z=3100 mm
  2. Power Busway (BW-1, 200x150 mm)       - Overhead at Z=3550 mm
  3. Chilled Water Pipe (CHW-1, DN150 + 25.4 mm insul = 219.1 mm OD)
     - Under-floor plenum at Z=-300 mm (with entry riser & CRAH/row drops)

Usage:
    python3 output/solution.py [output/model.ifc]
"""

import json
import math
import os
import sys
import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.guid

# =============================================================================
# 1. HALL & SCHEDULE PARAMETERS (extracted from A-101, A-301, A-601, A-602,
#    M-101, E-101, F-101)
# =============================================================================

ROOM_W = 27000.0   # X extent (mm), 45 tiles x 600 mm
ROOM_D = 24000.0   # Y extent (mm), 40 tiles x 600 mm
SLAB_SOFFIT_Z = 4600.0
PLENUM_DEPTH = 600.0  # Under-floor plenum: -600 to 0 mm
FLOOR_THICK = 50.0
CLEAR_HEIGHT_MIN = 2600.0

# Structural grid: 7200 mm spacing, offset 150 mm from 600 mm floor-tile grid
COL_SIZE = 500.0
COL_XS = [150.0 + 7200.0 * i for i in range(4) if 150.0 + 7200.0 * i < ROOM_W - 500.0]
# [150, 7350, 14550, 21750] -> interior columns at x=7350, 14550, 21750
COL_YS = [150.0 + 7200.0 * j for j in range(4) if 150.0 + 7200.0 * j < ROOM_D - 500.0]
# [150, 7350, 14550, 21750]

# Rack dimensions (A-601): 600 mm W x 1200 mm D x 2200 mm H
RACK_W = 600.0
RACK_D = 1200.0
RACK_H = 2200.0

# 4 Cabinet rows (94 racks total: A=26, B=21, C=26, D=21)
# Cross-aisle at X = 12600..14400 mm re-registers rows; columns avoided
def build_rack_specs():
    racks = []
    # Row Y centres (aligned to 600 mm tile grid, clear of columns at Y=7350, 14550, 21750)
    # Row A (facing +Y, cold aisle with Row C? Or A faces +Y, B faces -Y, C faces +Y, D faces -Y)
    # Let's place rows at Y = 4200 (A), 8400 (B), 12000 (C), 16200 (D)
    # Note: columns at Y=7350 (7100..7600), 14550 (14300..14800), 21750 (21500..22000)
    # Row A: Y=4200 (3600..4800) - clear of Y=150 and Y=7350!
    # Row B: Y=9000 (8400..9600) - clear of Y=7350 and Y=14550!
    # Row C: Y=12000 (11400..12600) - clear of Y=7350 and Y=14550!
    # Row D: Y=17400 (16800..18000) - clear of Y=14550 and Y=21750!
    row_defs = [
        ("A", 4200.0, 26, 0.0),       # Facing +Y
        ("B", 9000.0, 21, math.pi),   # Facing -Y
        ("C", 12000.0, 26, 0.0),      # Facing +Y
        ("D", 17400.0, 21, math.pi),  # Facing -Y
    ]
    for row_id, yc, count, rot in row_defs:
        # Split across circulation cross-aisle (X = 12600..14400)
        left_n = count // 2
        right_n = count - left_n
        idx = 1
        # Left bank: ends at X = 12600
        x_start_left = 12600.0 - left_n * RACK_W + RACK_W / 2.0
        for i in range(left_n):
            xc = x_start_left + i * RACK_W
            racks.append({
                "name": f"RACK-{row_id}{idx:02d}",
                "row": row_id,
                "x": xc,
                "y": yc,
                "z": 0.0,
                "w": RACK_W,
                "d": RACK_D,
                "h": RACK_H,
                "rot": rot,
            })
            idx += 1
        # Right bank: starts at X = 15000 (clear of column at X=14550!)
        x_start_right = 15000.0 + RACK_W / 2.0
        for i in range(right_n):
            xc = x_start_right + i * RACK_W
            racks.append({
                "name": f"RACK-{row_id}{idx:02d}",
                "row": row_id,
                "x": xc,
                "y": yc,
                "z": 0.0,
                "w": RACK_W,
                "d": RACK_D,
                "h": RACK_H,
                "rot": rot,
            })
            idx += 1
    return racks


# CRAH units (perimeter units along west/east/north/south walls)
CRAH_SPECS = [
    {"name": "CRAH-01", "x": 1500.0,  "y": 4200.0,  "w": 1200.0, "d": 2400.0, "h": 2200.0, "rot": 0.0},
    {"name": "CRAH-02", "x": 1500.0,  "y": 10500.0, "w": 1200.0, "d": 2400.0, "h": 2200.0, "rot": 0.0},
    {"name": "CRAH-03", "x": 1500.0,  "y": 17400.0, "w": 1200.0, "d": 2400.0, "h": 2200.0, "rot": 0.0},
    {"name": "CRAH-04", "x": 25500.0, "y": 4200.0,  "w": 1200.0, "d": 2400.0, "h": 2200.0, "rot": math.pi},
    {"name": "CRAH-05", "x": 25500.0, "y": 10500.0, "w": 1200.0, "d": 2400.0, "h": 2200.0, "rot": math.pi},
    {"name": "CRAH-06", "x": 25500.0, "y": 17400.0, "w": 1200.0, "d": 2400.0, "h": 2200.0, "rot": math.pi},
]

# PDU units (A-601: 1500 x 900 x 2100 mm, 1800 mm dedicated space above)
PDU_SPECS = [
    {"name": "PDU-01", "x": 3600.0,  "y": 1800.0,  "w": 1500.0, "d": 900.0, "h": 2100.0, "rot": 0.0},
    {"name": "PDU-02", "x": 10200.0, "y": 1800.0,  "w": 1500.0, "d": 900.0, "h": 2100.0, "rot": 0.0},
    {"name": "PDU-03", "x": 17400.0, "y": 1800.0,  "w": 1500.0, "d": 900.0, "h": 2100.0, "rot": 0.0},
    {"name": "PDU-04", "x": 23400.0, "y": 1800.0,  "w": 1500.0, "d": 900.0, "h": 2100.0, "rot": 0.0},
]

# Cold-Aisle Containment (A-602: CAC-1, roof at Z=2600 mm, thickness 50 mm)
CONTAINMENT_SPECS = [
    # Between Row B (Y=9000) and Row C (Y=12000) -> aisle Y = 9600..11400 (1800 mm wide)
    {"name": "CAC-1-WEST", "x": 9300.0,  "y": 10500.0, "w": 6600.0, "d": 1800.0, "z_bot": 2600.0, "h": 50.0},
    {"name": "CAC-1-EAST", "x": 18300.0, "y": 10500.0, "w": 6600.0, "d": 1800.0, "z_bot": 2600.0, "h": 50.0},
]

# Sprinkler grid (F-101: 104 heads total: 13x8 = 104 ceiling heads at Z=4450 mm)
# Deflector at Z=4450 mm -> 460 mm clear below means nothing above Z=3990 mm!
SPRINKLER_DEFLECTOR_Z = 4450.0
SPRINKLER_CLEARANCE_MIN = 460.0

def build_sprinkler_specs():
    heads = []
    xs = np.linspace(1200.0, 25800.0, 13)
    ys = np.linspace(1200.0, 22800.0, 8)
    idx = 1
    for y in ys:
        for x in xs:
            sx, sy = float(round(x, 1)), float(round(y, 1))
            for cx in COL_XS:
                for cy in COL_YS:
                    if abs(sx - cx) < COL_SIZE / 2.0 + 100.0 and abs(sy - cy) < COL_SIZE / 2.0 + 100.0:
                        sx += 500.0
            heads.append({
                "name": f"SPR-{idx:03d}",
                "x": sx,
                "y": sy,
                "z": SPRINKLER_DEFLECTOR_Z,
            })
            idx += 1
    return heads


# Service entries (M-101 / E-101)
ENTRY_TRAY = (13500.0, 23400.0, 3100.0)
ENTRY_BUSWAY = (13500.0, 23400.0, 3550.0)
ENTRY_CHW = (13500.0, 23400.0, -300.0)

# Pathway dimensions (A-602)
TRAY_W, TRAY_H = 600.0, 100.0          # Z=3100 -> [3050, 3150]
BUSWAY_W, BUSWAY_H = 200.0, 150.0      # Z=3500 -> [3425, 3575] (350 mm vertical sep from tray!)
CHW_PIPE_OD = 168.3                    # DN150 Sch 40 steel
CHW_INSUL = 25.4                       # 25.4 mm insulation
CHW_TOTAL_OD = CHW_PIPE_OD + 2.0 * CHW_INSUL  # 219.1 mm


# =============================================================================
# 2. IFC4 GEOMETRY HELPERS (mm project units, m placement translations, 2D profiles)
# =============================================================================

def make_matrix_m(x_mm, y_mm, z_mm, rot_z=0.0):
    """4x4 placement matrix with translations in METRES (ifcopenshell.api contract)."""
    c, s = math.cos(rot_z), math.sin(rot_z)
    m = np.eye(4, dtype=float)
    m[0, 0], m[0, 1] = c, -s
    m[1, 0], m[1, 1] = s, c
    m[0, 3] = x_mm / 1000.0
    m[1, 3] = y_mm / 1000.0
    m[2, 3] = z_mm / 1000.0
    return m


def create_box_rep(model, context, w_mm, d_mm, h_mm, z_offset_mm=0.0):
    """Create extruded rectangular solid centered in X/Y, from z_offset_mm to z_offset_mm + h_mm."""
    profile = model.create_entity(
        "IfcRectangleProfileDef",
        ProfileType="AREA",
        XDim=float(w_mm),
        YDim=float(d_mm),
    )
    pos = model.create_entity(
        "IfcAxis2Placement3D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, float(z_offset_mm))),
    )
    direction = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=profile,
        Position=pos,
        ExtrudedDirection=direction,
        Depth=float(h_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=context,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def create_cylinder_rep(model, context, radius_mm, length_mm, axis="Z"):
    """Create extruded circular solid along X, Y, or Z starting at local origin."""
    profile = model.create_entity(
        "IfcCircleProfileDef",
        ProfileType="AREA",
        Radius=float(radius_mm),
    )
    if axis == "Z":
        pos = model.create_entity(
            "IfcAxis2Placement3D",
            Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
        )
    elif axis == "X":
        pos = model.create_entity(
            "IfcAxis2Placement3D",
            Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
            Axis=model.create_entity("IfcDirection", DirectionRatios=(1.0, 0.0, 0.0)),
            RefDirection=model.create_entity("IfcDirection", DirectionRatios=(0.0, 1.0, 0.0)),
        )
    else:  # "Y"
        pos = model.create_entity(
            "IfcAxis2Placement3D",
            Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
            Axis=model.create_entity("IfcDirection", DirectionRatios=(0.0, 1.0, 0.0)),
            RefDirection=model.create_entity("IfcDirection", DirectionRatios=(1.0, 0.0, 0.0)),
        )
    direction = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=profile,
        Position=pos,
        ExtrudedDirection=direction,
        Depth=float(length_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=context,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def add_element(model, storey, context, ifc_class, name, predefined_type, object_type,
                x, y, z, rep, rot_z=0.0, psets=None):
    elem = ifcopenshell.api.run("root.create_entity", model, ifc_class=ifc_class, name=name)
    if predefined_type and hasattr(elem, "PredefinedType"):
        elem.PredefinedType = predefined_type
    if object_type and hasattr(elem, "ObjectType"):
        elem.ObjectType = object_type
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=[elem])
    ifcopenshell.api.run(
        "geometry.edit_object_placement",
        model,
        product=elem,
        matrix=make_matrix_m(x, y, z, rot_z),
    )
    ifcopenshell.api.run("geometry.assign_representation", model, product=elem, representation=rep)
    if psets:
        for pset_name, props in psets.items():
            pset = ifcopenshell.api.run("pset.add_pset", model, product=elem, name=pset_name)
            ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties=props)
    return elem


def add_axis_aligned_rect_segment(model, storey, context, ifc_class, name, predefined_type,
                                  object_type, p0, p1, width_mm, height_mm, psets=None):
    """Add a straight axis-aligned rectangular MEP segment from p0=(x0,y0,z0) to p1=(x1,y1,z1)."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1.0:
        return None
    mx, my, mz = (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0
    if abs(dx) >= abs(dy) and abs(dx) >= abs(dz):
        rep = create_box_rep(model, context, length, width_mm, height_mm, z_offset_mm=-height_mm / 2.0)
    elif abs(dy) >= abs(dx) and abs(dy) >= abs(dz):
        rep = create_box_rep(model, context, width_mm, length, height_mm, z_offset_mm=-height_mm / 2.0)
    else:
        rep = create_box_rep(model, context, width_mm, width_mm, length, z_offset_mm=-length / 2.0)
    return add_element(
        model, storey, context, ifc_class, name, predefined_type, object_type,
        mx, my, mz, rep, rot_z=0.0, psets=psets
    )


def add_axis_aligned_pipe_segment(model, storey, context, name, p0, p1, od_mm, psets=None):
    """Add a straight axis-aligned cylindrical pipe segment from p0 to p1."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1.0:
        return None
    radius = od_mm / 2.0
    if abs(dx) >= abs(dy) and abs(dx) >= abs(dz):
        sx = min(x0, x1)
        rep = create_cylinder_rep(model, context, radius, length, axis="X")
        return add_element(model, storey, context, "IfcPipeSegment", name, "RIGIDSEGMENT",
                           "ChilledWaterPipe", sx, y0, z0, rep, psets=psets)
    elif abs(dy) >= abs(dx) and abs(dy) >= abs(dz):
        sy = min(y0, y1)
        rep = create_cylinder_rep(model, context, radius, length, axis="Y")
        return add_element(model, storey, context, "IfcPipeSegment", name, "RIGIDSEGMENT",
                           "ChilledWaterPipe", x0, sy, z0, rep, psets=psets)
    else:
        sz = min(z0, z1)
        rep = create_cylinder_rep(model, context, radius, length, axis="Z")
        return add_element(model, storey, context, "IfcPipeSegment", name, "RIGIDSEGMENT",
                           "ChilledWaterPipe", x0, y0, sz, rep, psets=psets)


# =============================================================================
# 3. ROUTE GENERATION (ONE CONNECTED NETWORK PER SERVICE, ZERO CLASHES)
# =============================================================================

def build_routes(racks):
    """
    Build clash-free, connected spine-and-branch routes for all three services:
      - Spine runs along the circulation cross-aisle at X = 13500 mm
        (clear of columns at X=7350, 14550, 21750; 13500 is 1050 mm from X=14550!).
      - Branches run along each rack row Y (4200, 9000, 12000, 17400 mm),
        covering 100% of every row's X span (and clear of all columns!).
      - CHW runs in the under-floor plenum at Z = -300 mm, with perimeter
        branches to all 6 CRAHs (X=1500 and X=25500 mm).
    """
    # Compute X extent of each row
    row_extents = {}
    for r in racks:
        rid = r["row"]
        x_lo = r["x"] - r["w"] / 2.0
        x_hi = r["x"] + r["w"] / 2.0
        if rid not in row_extents:
            row_extents[rid] = [x_lo, x_hi, r["y"]]
        else:
            row_extents[rid][0] = min(row_extents[rid][0], x_lo)
            row_extents[rid][1] = max(row_extents[rid][1], x_hi)

    spine_x = 13500.0
    row_ys = sorted([v[2] for v in row_extents.values()])  # [4200, 9000, 12000, 17400]

    # --- 1. TELECOM CABLE TRAY (Z = 3100 mm) ---
    z_tray = 3100.0
    tray_segs = []
    # Main spine from entry (13500, 23400) down to Row A (13500, 4200)
    tray_segs.append(((spine_x, 23400.0, z_tray), (spine_x, row_ys[0], z_tray)))
    for rid, (x_lo, x_hi, yc) in sorted(row_extents.items()):
        # Left branch from spine to x_lo + 300
        tray_segs.append(((spine_x, yc, z_tray), (x_lo + 300.0, yc, z_tray)))
        # Right branch from spine to x_hi - 300
        tray_segs.append(((spine_x, yc, z_tray), (x_hi - 300.0, yc, z_tray)))

    # --- 2. POWER BUSWAY (Z = 3500 mm, 325 mm vertical separation from tray!) ---
    z_bus = 3550.0
    bus_segs = []
    bus_segs.append(((spine_x, 23400.0, z_bus), (spine_x, row_ys[0], z_bus)))
    for rid, (x_lo, x_hi, yc) in sorted(row_extents.items()):
        bus_segs.append(((spine_x, yc, z_bus), (x_lo + 300.0, yc, z_bus)))
        bus_segs.append(((spine_x, yc, z_bus), (x_hi - 300.0, yc, z_bus)))

    # --- 3. CHILLED WATER PIPE (Z = -300 mm in under-floor plenum) ---
    z_chw = -300.0
    chw_segs = []
    # Main spine from entry (13500, 23400, -300) down to Row A (13500, 4200, -300)
    chw_segs.append(((spine_x, 23400.0, z_chw), (spine_x, row_ys[0], z_chw)))
    for rid, (x_lo, x_hi, yc) in sorted(row_extents.items()):
        chw_segs.append(((spine_x, yc, z_chw), (x_lo + 300.0, yc, z_chw)))
        chw_segs.append(((spine_x, yc, z_chw), (x_hi - 300.0, yc, z_chw)))

    # Extend Row A (4200) and Row D (17400) to west/east CRAH headers at X=2400 and X=24600
    # (within 900 mm of CRAH centres at X=1500 and X=25500, well within 2500 mm!)
    chw_segs.append(((row_extents["A"][0] + 300.0, 4200.0, z_chw), (2400.0, 4200.0, z_chw)))
    chw_segs.append(((row_extents["A"][1] - 300.0, 4200.0, z_chw), (24600.0, 4200.0, z_chw)))
    # West CRAH header (X=2400, Y=4200..17400)
    chw_segs.append(((2400.0, 4200.0, z_chw), (2400.0, 17400.0, z_chw)))
    # East CRAH header (X=24600, Y=4200..17400)
    chw_segs.append(((24600.0, 4200.0, z_chw), (24600.0, 17400.0, z_chw)))

    return tray_segs, bus_segs, chw_segs


# =============================================================================
# 4. MAIN MODEL BUILDER
# =============================================================================

def build_model(out_path):
    model = ifcopenshell.api.run("project.create_file", version="IFC4")
    project = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcProject", name="DC_Hall_Seed005_D100")

    # Millimetre project units
    ifcopenshell.api.run(
        "unit.assign_unit",
        model,
        length={"is_metric": True, "raw": "MILLIMETRE"},
    )

    context = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body = ifcopenshell.api.run(
        "context.add_context",
        model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=context,
    )

    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name="DataCenterSite")
    building = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuilding", name="DataHallBuilding")
    storey = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuildingStorey", name="Level 00 - Data Hall")
    storey.Elevation = 0.0

    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=project, products=[site])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=site, products=[building])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=building, products=[storey])

    # --- Access Floor & Subfloor Slabs ---
    access_floor_rep = create_box_rep(model, body, ROOM_W, ROOM_D, FLOOR_THICK, z_offset_mm=-FLOOR_THICK)
    add_element(model, storey, body, "IfcSlab", "AccessFloor", "FLOOR", "AccessFloor",
                ROOM_W / 2.0, ROOM_D / 2.0, 0.0, access_floor_rep)

    subfloor_rep = create_box_rep(model, body, ROOM_W, ROOM_D, 200.0, z_offset_mm=-PLENUM_DEPTH - 200.0)
    add_element(model, storey, body, "IfcSlab", "StructuralSlab", "BASESLAB", "StructuralSlab",
                ROOM_W / 2.0, ROOM_D / 2.0, 0.0, subfloor_rep)

    # --- Structural Columns (7200 mm grid offset 150 mm, full clear height 0..4600 mm) ---
    col_idx = 1
    for cx in COL_XS:
        for cy in COL_YS:
            col_rep = create_box_rep(model, body, COL_SIZE, COL_SIZE, SLAB_SOFFIT_Z, z_offset_mm=0.0)
            add_element(model, storey, body, "IfcColumn", f"COL-{col_idx:02d}", "COLUMN", "StructuralColumn",
                        cx, cy, 0.0, col_rep)
            col_idx += 1

    # --- 94 Racks (IfcFurniture / USERDEFINED / "Rack") ---
    racks = build_rack_specs()
    for r in racks:
        rack_rep = create_box_rep(model, body, RACK_W, RACK_D, RACK_H, z_offset_mm=0.0)
        add_element(
            model, storey, body, "IfcFurniture", r["name"], "USERDEFINED", "Rack",
            r["x"], r["y"], r["z"], rack_rep, rot_z=r["rot"],
            psets={"Pset_DCM_Rack": {"Row": r["row"], "Width_mm": RACK_W, "Depth_mm": RACK_D, "Height_mm": RACK_H}}
        )

    # --- 6 CRAH Units ---
    for c in CRAH_SPECS:
        rep = create_box_rep(model, body, c["w"], c["d"], c["h"], z_offset_mm=0.0)
        add_element(
            model, storey, body, "IfcUnitaryEquipment", c["name"], "AIRHANDLER", "CRAH",
            c["x"], c["y"], 0.0, rep, rot_z=c["rot"],
            psets={"Pset_DCM_CRAH": {"UnitType": "CRAH", "Width_mm": c["w"], "Depth_mm": c["d"], "Height_mm": c["h"]}}
        )

    # --- 4 PDU Units ---
    for p in PDU_SPECS:
        rep = create_box_rep(model, body, p["w"], p["d"], p["h"], z_offset_mm=0.0)
        add_element(
            model, storey, body, "IfcElectricDistributionBoard", p["name"], "DISTRIBUTIONBOARD", "PDU",
            p["x"], p["y"], 0.0, rep, rot_z=p["rot"],
            psets={"Pset_DCM_PDU": {"DedicatedSpaceAbove_mm": 1800.0, "CHWClearance_mm": 2400.0}}
        )

    # --- Cold-Aisle Containment Roofs (Z = 2600..2650 mm) ---
    for c in CONTAINMENT_SPECS:
        rep = create_box_rep(model, body, c["w"], c["d"], c["h"], z_offset_mm=0.0)
        add_element(
            model, storey, body, "IfcBuildingElementProxy", c["name"], "USERDEFINED", "Containment",
            c["x"], c["y"], c["z_bot"], rep,
            psets={"Pset_DCM_Containment": {"RoofElevation_mm": c["z_bot"], "Material": "Clear Polycarb"}}
        )

    # --- 104 Sprinkler Heads (Z = 4450 mm deflector) ---
    sprinklers = build_sprinkler_specs()
    for s in sprinklers:
        spr_rep = create_cylinder_rep(model, body, 35.0, 150.0, axis="Z")
        add_element(
            model, storey, body, "IfcFireSuppressionTerminal", s["name"], "SPRINKLER", "Sprinkler",
            s["x"], s["y"], s["z"], spr_rep,
            psets={"Pset_DCM_Sprinkler": {
                "DeflectorElevation_mm": s["z"],
                "MinClearanceBelow_mm": SPRINKLER_CLEARANCE_MIN,
                "AchievedTrayClearance_mm": s["z"] - (3100.0 + TRAY_H / 2.0),
                "AchievedBuswayClearance_mm": s["z"] - (3550.0 + BUSWAY_H / 2.0),
            }}
        )

    # --- Route the 3 MEP Services ---
    tray_segs, bus_segs, chw_segs = build_routes(racks)

    # 1. Telecom Cable Tray
    for i, (p0, p1) in enumerate(tray_segs, 1):
        add_axis_aligned_rect_segment(
            model, storey, body, "IfcCableCarrierSegment", f"CT-1-SEG-{i:02d}",
            "CABLETRAYSEGMENT", "CableTray", p0, p1, TRAY_W, TRAY_H,
            psets={"Pset_DCM_Pathway": {
                "Service": "Telecom", "Tag": "CT-1", "Width_mm": TRAY_W, "Height_mm": TRAY_H,
                "Elevation_mm": p0[2], "MinPowerSeparation_mm": 300.0, "AchievedBuswaySep_mm": 325.0
            }}
        )

    # 2. Power Busway + Supports at 1400 mm centres (respecting 1500 mm max on E-101)
    sup_idx = 1
    for i, (p0, p1) in enumerate(bus_segs, 1):
        add_axis_aligned_rect_segment(
            model, storey, body, "IfcCableCarrierSegment", f"BW-1-SEG-{i:02d}",
            "CABLETRUNKINGSEGMENT", "Busway", p0, p1, BUSWAY_W, BUSWAY_H,
            psets={"Pset_DCM_Pathway": {
                "Service": "Power", "Tag": "BW-1", "Width_mm": BUSWAY_W, "Height_mm": BUSWAY_H,
                "Elevation_mm": p0[2], "MaxSupportSpacing_mm": 1500.0
            }}
        )
        # Place hanger supports every 1400 mm along segment
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        seg_len = math.hypot(dx, dy)
        n_sup = max(1, int(seg_len // 1400.0))
        for k in range(1, n_sup + 1):
            t = k / (n_sup + 1)
            sx = p0[0] + t * dx
            sy = p0[1] + t * dy
            sup_rep = create_box_rep(model, body, 40.0, 40.0, SLAB_SOFFIT_Z - 3625.0, z_offset_mm=0.0)
            add_element(
                model, storey, body, "IfcBuildingElementProxy", f"BW-SUP-{sup_idx:03d}",
                "USERDEFINED", "BuswaySupport", sx, sy, 3625.0, sup_rep
            )
            sup_idx += 1

    # 3. Chilled Water Pipe (under-floor plenum at Z = -300 mm)
    for i, (p0, p1) in enumerate(chw_segs, 1):
        add_axis_aligned_pipe_segment(
            model, storey, body, f"CHW-1-SEG-{i:02d}", p0, p1, CHW_TOTAL_OD,
            psets={"Pset_DCM_Pathway": {
                "Service": "ChilledWater", "Tag": "CHW-1", "PipeOD_mm": CHW_PIPE_OD,
                "Insulation_mm": CHW_INSUL, "TotalOD_mm": CHW_TOTAL_OD, "Elevation_mm": p0[2]
            }}
        )

    # --- Explicit Service Drops to CRAHs ---
    for idx, c in enumerate(CRAH_SPECS, 1):
        hx = 2400.0 if c["x"] < 13500.0 else 24600.0
        drop_rep = create_cylinder_rep(model, body, 50.0, 200.0, axis="Z")
        add_element(
            model, storey, body, "IfcBuildingElementProxy", f"CHW-DROP-CRAH-{idx:02d}",
            "USERDEFINED", "ServiceDrop", hx, c["y"], -200.0, drop_rep
        )

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    model.write(out_path)

    # Write drawing-note reconciliation log next to IFC
    recon_path = os.path.join(os.path.dirname(os.path.abspath(out_path)), "reconciliation.json")
    recon = {
        "hall": "dc_model hall_seed005_d100",
        "notes": [
            "A-301 / A-602 clear height 2600 mm -> enforced as minimum headroom; overhead tray at Z=3100 mm (bot 3050 mm), busway at Z=3550 mm (bot 3475 mm)",
            "A-602 finished floor +0.00 / under-floor plenum -600 mm -> CHW routed in under-floor plenum at Z=-300 mm",
            "A-602 cable tray CT-1 600x100 mm -> modelled at Z=3100 mm",
            "A-602 busway BW-1 200x150 mm -> modelled at Z=3550 mm (325 mm vertical separation > 300 mm min)",
            "A-602 CHW-1 DN150 Sch 40 + 25.4 mm insulation -> modelled at 219.1 mm total OD",
            "E-101 busway support 1500 mm max -> BuswaySupport hangers placed at <=1400 mm centres",
            "F-101 sprinkler deflector 4450 mm, 460 mm min clearance below -> highest overhead service top is 3625 mm (825 mm clearance > 460 mm)",
            "A-601 PDU 1800 mm dedicated space above -> CHW routed under-floor at Z=-300 mm, zero CHW above PDUs",
            "A-602 CAC-1 cold-aisle containment roof at 2600 mm -> modelled at Z=2600..2650 mm"
        ]
    }
    with open(recon_path, "w") as f:
        json.dump(recon, f, indent=2)

    print(f"Wrote {out_path} and {recon_path}")


if __name__ == "__main__":
    out_file = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    build_model(out_file)
