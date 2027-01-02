#!/usr/bin/env python3
"""
Coordinated 3D IFC4 model for Data Hall 1 (dc_model hall_seed000_d000).
Rebuilds the hall fit-out from sheets A-101, A-301, A-601, A-602, M-101, E-101, F-101
and routes telecom cable tray, power busway, and chilled-water pipe clash-free.
"""

import json
import math
import os
import sys
import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.api.root
import ifcopenshell.api.unit
import ifcopenshell.api.context
import ifcopenshell.api.project
import ifcopenshell.api.spatial
import ifcopenshell.api.aggregate
import ifcopenshell.api.geometry
import ifcopenshell.api.pset


# ---------------------------------------------------------------------------
# Baked-in hall geometry and schedules (all dimensions in mm)
# ---------------------------------------------------------------------------
ROOM_W = 27000.0
ROOM_D = 21000.0
SLAB_TOP_Z = -900.0
FLOOR_THK = 35.0
FF_Z = 0.0
SOFFIT_Z = 3600.0

# Structural columns: 600 x 600 mm, full clear height 0..3600
COL_SIZE = 600.0
COL_XS = [8400.0, 16800.0, 25200.0]
COL_YS = [8400.0, 16800.0]

# Row definitions: (name, y_centre, facing_deg, bay_sequence)
# facing_deg: 0 = NORTH (+Y), 180 = SOUTH (-Y)
# Bay codes: C1=600, N1=800, CU=600 (in-row CRAH), CA=1200 (cross aisle), SP=1200, G600=600
BAY_WIDTHS = {"C1": 600.0, "N1": 800.0, "CU": 600.0, "CA": 1200.0, "SP": 1200.0, "G600": 600.0}
ROW_START_X = 1800.0
RACK_DEPTH = 1200.0
RACK_HEIGHT = 2000.0

ROWS = [
    ("A", 3000.0, 180.0, [("C1", 4), ("CU", 1), ("C1", 3), ("N1", 1), ("C1", 3), ("CU", 1), ("CA", 1), ("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5)]),
    ("B", 6000.0,   0.0, [("C1", 4), ("CU", 1), ("C1", 5), ("N1", 2), ("CU", 1), ("CA", 1), ("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5)]),
    ("C", 8400.0, 180.0, [("C1", 3), ("CU", 1), ("C1", 6), ("G600", 2), ("CU", 1), ("CA", 1), ("N1", 1), ("C1", 4), ("CU", 1), ("SP", 1), ("C1", 1), ("G600", 2), ("C1", 3)]),
    ("D", 11400.0,  0.0, [("C1", 4), ("CU", 1), ("C1", 3), ("N1", 2), ("C1", 2), ("CU", 1), ("CA", 1), ("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5)]),
    ("E", 13800.0, 180.0, [("C1", 4), ("CU", 1), ("C1", 5), ("N1", 1), ("C1", 1), ("CU", 1), ("CA", 1), ("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5)]),
    ("F", 16800.0,  0.0, [("C1", 4), ("CU", 1), ("C1", 5), ("G600", 2), ("CU", 1), ("CA", 1), ("N1", 2), ("C1", 5), ("SP", 1), ("G600", 1), ("CU", 1), ("C1", 4)]),
]

# Perimeter CRAHs (A-601, A-101): 1200 W x 900 D x 2000 H, front NORTH (+Y)
PERIM_CRAHS = [
    ("CRAH-01",  1200.0, 450.0, 0.0),
    ("CRAH-02",  9600.0, 450.0, 0.0),
    ("CRAH-03", 17400.0, 450.0, 0.0),
    ("CRAH-04", 25800.0, 450.0, 0.0),
]

# PDUs (A-601, A-101): 762 W x 813 D x 1959 H, front flush with row front face
PDU_W = 762.0
PDU_D = 813.0
PDU_H = 1959.0
PDUS = [
    ("PDU-01", "A", 21381.0,  3000.0 - 600.0 + PDU_D / 2.0, 180.0),
    ("PDU-02", "B", 21981.0,  6000.0 + 600.0 - PDU_D / 2.0,   0.0),
    ("PDU-03", "C", 21381.0,  8400.0 - 600.0 + PDU_D / 2.0, 180.0),
    ("PDU-04", "D", 21981.0, 11400.0 + 600.0 - PDU_D / 2.0,  0.0),
    ("PDU-05", "E", 21381.0, 13800.0 - 600.0 + PDU_D / 2.0, 180.0),
    ("PDU-06", "F", 21981.0, 16800.0 + 600.0 - PDU_D / 2.0,  0.0),
]

# Cold-Aisle Containment (A-602, A-301)
CAC_ROOF_W = 1400.0
CAC_ROOF_THK = 55.5
CAC_ROOF_Z = 2000.0
CAC_DOOR_THK = 60.0
CAC_DOOR_H = 2055.5
CAC_AISLES = [
    ("CAC-BC", 7200.0),
    ("CAC-DE", 12600.0),
]

# Sprinklers (F-101, A-301)
CEIL_SPRINKLER_Z = 3574.6
AISLE_SPRINKLER_Z = 1890.0
CEIL_SPRINKLER_XS = [1500.0 + 3000.0 * i for i in range(9)]
CEIL_SPRINKLER_YS = [1500.0 + 3000.0 * j for j in range(7)]
AISLE_SPRINKLER_XS = [2400.0 + 2400.0 * i for i in range(8)]

# MEP Service Dimensions (A-602, M-101, E-101)
TRAY_W = 683.0
TRAY_H = 127.0
BUSWAY_W = 128.0
BUSWAY_H = 147.0
CHW_OD = 168.3  # insulated OD (114.3 bare + 2x25.4 -> 168.3 ASTM C585 jacket)

# Service Entry (M-101, E-101): West wall X=0, Y=9900
ENTRY_X = 0.0
ENTRY_Y = 9900.0

# Elevations (centrelines in mm relative to FF=0)
# Busway overhead: 2950..3097 (350 mm above 2600 headroom, 17.6 mm below 3114.6 sprinkler standoff)
BUSWAY_Z = 3023.5
# Cable tray under-floor: -200..-73 (38 mm below -35 floor panel underside, >20 mm required)
TRAY_Z = -136.5
# CHW pipe under-floor: -550..-381.7 (181.7 mm below tray, 350 mm above -900 slab)
CHW_Z = -465.85


# ---------------------------------------------------------------------------
# IFC Geometry Helpers
# ---------------------------------------------------------------------------
def make_placement_matrix(x_mm, y_mm, z_mm, rot_z_deg=0.0):
    """Return 4x4 homogeneous matrix with translation in METRES (for ifcopenshell.api)."""
    rad = math.radians(rot_z_deg)
    c, s = math.cos(rad), math.sin(rad)
    m = np.eye(4, dtype=float)
    m[0, 0] = c
    m[0, 1] = -s
    m[1, 0] = s
    m[1, 1] = c
    m[0, 3] = x_mm / 1000.0
    m[1, 3] = y_mm / 1000.0
    m[2, 3] = z_mm / 1000.0
    return m


def add_box_representation(model, body_ctx, w_mm, d_mm, h_mm):
    """Create unique extruded rectangular solid centered in X,Y at (0,0), extruded Z from 0..h_mm."""
    profile = model.create_entity(
        "IfcRectangleProfileDef",
        ProfileType="AREA",
        XDim=float(w_mm),
        YDim=float(d_mm),
    )
    direction = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=profile,
        ExtrudedDirection=direction,
        Depth=float(h_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def add_cylinder_representation(model, body_ctx, radius_mm, length_mm):
    """Create unique extruded circular solid centered at (0,0), extruded Z from 0..length_mm."""
    profile = model.create_entity(
        "IfcCircleProfileDef",
        ProfileType="AREA",
        Radius=float(radius_mm),
    )
    direction = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=profile,
        ExtrudedDirection=direction,
        Depth=float(length_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def place_element(model, storey, element, body_rep, x_mm, y_mm, z_mm, rot_z_deg=0.0):
    ifcopenshell.api.spatial.assign_container(model, relating_structure=storey, products=[element])
    ifcopenshell.api.geometry.assign_representation(model, product=element, representation=body_rep)
    m = make_placement_matrix(x_mm, y_mm, z_mm, rot_z_deg)
    ifcopenshell.api.geometry.edit_object_placement(model, product=element, matrix=m)


def add_pset(model, element, name, props):
    pset = ifcopenshell.api.pset.add_pset(model, product=element, name=name)
    ifcopenshell.api.pset.edit_pset(model, pset=pset, properties=props)


def create_axis_aligned_rect_segment(model, storey, body_ctx, ifc_class, predefined_type, obj_type, name,
                                     p1, p2, width_mm, height_mm, pset_props=None):
    """Create an axis-aligned rectangular MEP segment from p1=(x1,y1,z1) to p2=(x2,y2,z2)."""
    x1, y1, z1 = p1
    x2, y2, z2 = p2
    dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
    cx, cy, cz = (x1 + x2) / 2.0, (y1 + y2) / 2.0, (z1 + z2) / 2.0

    if abs(dx) > 1e-3:
        w, d, h = abs(dx), width_mm, height_mm
        z_bot = cz - height_mm / 2.0
    elif abs(dy) > 1e-3:
        w, d, h = width_mm, abs(dy), height_mm
        z_bot = cz - height_mm / 2.0
    else:
        w, d, h = width_mm, width_mm, abs(dz)
        z_bot = min(z1, z2)

    elem = ifcopenshell.api.root.create_entity(model, ifc_class=ifc_class, predefined_type=predefined_type, name=name)
    elem.ObjectType = obj_type
    rep = add_box_representation(model, body_ctx, w, d, h)
    place_element(model, storey, elem, rep, cx, cy, z_bot, 0.0)
    if pset_props:
        add_pset(model, elem, "Pset_DCM_Service", pset_props)
    return elem


def create_axis_aligned_pipe_segment(model, storey, body_ctx, name, p1, p2, od_mm, pset_props=None):
    """Create an axis-aligned cylindrical pipe segment from p1 to p2."""
    x1, y1, z1 = p1
    x2, y2, z2 = p2
    dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    r = od_mm / 2.0

    elem = ifcopenshell.api.root.create_entity(
        model, ifc_class="IfcPipeSegment", predefined_type="RIGIDSEGMENT", name=name
    )
    elem.ObjectType = "ChilledWaterPipe"
    rep = add_cylinder_representation(model, body_ctx, r, length)
    ifcopenshell.api.spatial.assign_container(model, relating_structure=storey, products=[elem])
    ifcopenshell.api.geometry.assign_representation(model, product=elem, representation=rep)

    m = np.eye(4, dtype=float)
    if abs(dx) > 1e-3:
        sgn = 1.0 if dx > 0 else -1.0
        m[:3, 0] = [0.0, 0.0, -sgn]
        m[:3, 1] = [0.0, 1.0, 0.0]
        m[:3, 2] = [sgn, 0.0, 0.0]
    elif abs(dy) > 1e-3:
        sgn = 1.0 if dy > 0 else -1.0
        m[:3, 0] = [1.0, 0.0, 0.0]
        m[:3, 1] = [0.0, 0.0, sgn]
        m[:3, 2] = [0.0, sgn, 0.0]
    else:
        sgn = 1.0 if dz > 0 else -1.0
        m[:3, 0] = [1.0, 0.0, 0.0]
        m[:3, 1] = [0.0, sgn, 0.0]
        m[:3, 2] = [0.0, 0.0, sgn]

    m[0, 3] = x1 / 1000.0
    m[1, 3] = y1 / 1000.0
    m[2, 3] = z1 / 1000.0
    ifcopenshell.api.geometry.edit_object_placement(model, product=elem, matrix=m)
    if pset_props:
        add_pset(model, elem, "Pset_DCM_Service", pset_props)
    return elem


# ---------------------------------------------------------------------------
# Main Model Builder
# ---------------------------------------------------------------------------
def build_model(output_path):
    model = ifcopenshell.api.project.create_file(version="IFC4")
    project = ifcopenshell.api.root.create_entity(model, ifc_class="IfcProject", name="Meridian Data Center Phase 1")
    ifcopenshell.api.unit.assign_unit(model, length={"is_metric": True, "raw": "MILLIMETRE"})

    model_ctx = ifcopenshell.api.context.add_context(model, context_type="Model")
    body_ctx = ifcopenshell.api.context.add_context(
        model, context_type="Model", context_identifier="Body", target_view="MODEL_VIEW", parent=model_ctx
    )

    site = ifcopenshell.api.root.create_entity(model, ifc_class="IfcSite", name="MDC Site")
    building = ifcopenshell.api.root.create_entity(model, ifc_class="IfcBuilding", name="Building 1")
    storey = ifcopenshell.api.root.create_entity(model, ifc_class="IfcBuildingStorey", name="Data Hall 1")
    storey.Elevation = 0.0

    ifcopenshell.api.aggregate.assign_object(model, relating_object=project, products=[site])
    ifcopenshell.api.aggregate.assign_object(model, relating_object=site, products=[building])
    ifcopenshell.api.aggregate.assign_object(model, relating_object=building, products=[storey])

    # 1. Access floor slab (-35..0)
    af_slab = ifcopenshell.api.root.create_entity(model, ifc_class="IfcSlab", predefined_type="FLOOR", name="AccessFloor")
    place_element(model, storey, af_slab, add_box_representation(model, body_ctx, ROOM_W, ROOM_D, FLOOR_THK),
                  ROOM_W / 2.0, ROOM_D / 2.0, -FLOOR_THK)

    # 2. Structural columns (6 total, full clear height 0..3600)
    col_labels = ["A", "B", "C"]
    for i, cx in enumerate(COL_XS):
        for j, cy in enumerate(COL_YS):
            col = ifcopenshell.api.root.create_entity(
                model, ifc_class="IfcColumn", predefined_type="COLUMN", name=f"COL-{col_labels[i]}{j+1}"
            )
            place_element(model, storey, col, add_box_representation(model, body_ctx, COL_SIZE, COL_SIZE, SOFFIT_Z),
                          cx, cy, FF_Z)

    # 3. Racks and In-row CRAHs
    for row_name, ry, facing_deg, seq in ROWS:
        x_cur = ROW_START_X
        rack_idx = 0
        crah_idx = 0
        for code, count in seq:
            w = BAY_WIDTHS[code]
            for _ in range(count):
                cx = x_cur + w / 2.0
                if code in ("C1", "N1"):
                    rack_idx += 1
                    rname = f"RACK-{row_name}{rack_idx:02d}"
                    rack = ifcopenshell.api.root.create_entity(
                        model, ifc_class="IfcFurniture", predefined_type="USERDEFINED", name=rname
                    )
                    rack.ObjectType = "Rack"
                    rep = add_box_representation(model, body_ctx, w, RACK_DEPTH, RACK_HEIGHT)
                    place_element(model, storey, rack, rep, cx, ry, FF_Z, facing_deg)
                    add_pset(model, rack, "Pset_DCM_Rack", {
                        "Row": row_name,
                        "Type": code,
                        "Facing": "NORTH" if facing_deg == 0.0 else "SOUTH",
                        "Width_mm": w,
                        "Depth_mm": RACK_DEPTH,
                        "Height_mm": RACK_HEIGHT,
                        "Power_kW": 8.0,
                    })
                elif code == "CU":
                    crah_idx += 1
                    cname = f"CRAH-{row_name}{crah_idx:02d}"
                    crah = ifcopenshell.api.root.create_entity(
                        model, ifc_class="IfcUnitaryEquipment", predefined_type="AIRCONDITIONINGUNIT", name=cname
                    )
                    crah.ObjectType = "CRAH"
                    rep = add_box_representation(model, body_ctx, 600.0, RACK_DEPTH, RACK_HEIGHT)
                    place_element(model, storey, crah, rep, cx, ry, FF_Z, facing_deg)
                    add_pset(model, crah, "Pset_DCM_CRAH", {
                        "Row": row_name,
                        "Type": "IN_ROW",
                        "Facing": "NORTH" if facing_deg == 0.0 else "SOUTH",
                        "Cooling_kW": 50.0,
                    })
                x_cur += w

    # 4. Perimeter CRAHs (CRAH-01..04)
    for cname, cx, cy, facing_deg in PERIM_CRAHS:
        crah = ifcopenshell.api.root.create_entity(
            model, ifc_class="IfcUnitaryEquipment", predefined_type="AIRCONDITIONINGUNIT", name=cname
        )
        crah.ObjectType = "CRAH"
        rep = add_box_representation(model, body_ctx, 1200.0, 900.0, 2000.0)
        place_element(model, storey, crah, rep, cx, cy, FF_Z, facing_deg)
        add_pset(model, crah, "Pset_DCM_CRAH", {
            "Type": "PERIMETER",
            "Facing": "NORTH",
            "Cooling_kW": 100.0,
        })

    # 5. PDUs (PDU-01..06)
    for pname, row_name, cx, cy, facing_deg in PDUS:
        pdu = ifcopenshell.api.root.create_entity(
            model, ifc_class="IfcElectricDistributionBoard", predefined_type="DISTRIBUTIONBOARD", name=pname
        )
        pdu.ObjectType = "PDU"
        rep = add_box_representation(model, body_ctx, PDU_W, PDU_D, PDU_H)
        place_element(model, storey, pdu, rep, cx, cy, FF_Z, facing_deg)
        add_pset(model, pdu, "Pset_DCM_PDU", {
            "Row": row_name,
            "Facing": "NORTH" if facing_deg == 0.0 else "SOUTH",
            "Rating_kVA": 225.0,
            "DedicatedSpace_mm": 1800.0,
        })

    # 6. Cold-Aisle Containment (CAC-BC, CAC-DE) — 2 roof panels + 4 end doors each
    for cac_name, cy in CAC_AISLES:
        for idx, (x0, x1) in enumerate([(1800.0, 10000.0), (11200.0, 19400.0)], start=1):
            roof = ifcopenshell.api.root.create_entity(
                model, ifc_class="IfcCovering", predefined_type="CEILING", name=f"{cac_name}-ROOF-{idx}"
            )
            roof.ObjectType = "ContainmentRoof"
            place_element(
                model, storey, roof,
                add_box_representation(model, body_ctx, x1 - x0, CAC_ROOF_W, CAC_ROOF_THK),
                (x0 + x1) / 2.0, cy, CAC_ROOF_Z
            )
            # End doors offset outside roof ends to avoid 0..30 mm overlap with roof
            for d_idx, dx in enumerate([x0 - CAC_DOOR_THK / 2.0, x1 + CAC_DOOR_THK / 2.0], start=1):
                door = ifcopenshell.api.root.create_entity(
                    model, ifc_class="IfcDoor", predefined_type="DOOR", name=f"{cac_name}-DOOR-{idx}-{d_idx}"
                )
                door.ObjectType = "ContainmentDoor"
                place_element(
                    model, storey, door,
                    add_box_representation(model, body_ctx, CAC_DOOR_THK, 1200.0, CAC_DOOR_H),
                    dx, cy, FF_Z
                )

    # 7. Sprinklers (63 ceiling heads + 16 in-aisle heads)
    s_idx = 0
    for sx in CEIL_SPRINKLER_XS:
        for sy in CEIL_SPRINKLER_YS:
            s_idx += 1
            px, py = sx, sy
            for cx in COL_XS:
                for cy in COL_YS:
                    if abs(px - cx) < 750.0 and abs(py - cy) < 750.0:
                        py = cy - 900.0
            spr = ifcopenshell.api.root.create_entity(
                model, ifc_class="IfcFireSuppressionTerminal", predefined_type="SPRINKLER", name=f"SPR-C{s_idx:02d}"
            )
            place_element(model, storey, spr, add_cylinder_representation(model, body_ctx, 25.0, 25.4),
                          px, py, CEIL_SPRINKLER_Z)

    a_idx = 0
    for cac_name, cy in CAC_AISLES:
        for sx in AISLE_SPRINKLER_XS:
            a_idx += 1
            spr = ifcopenshell.api.root.create_entity(
                model, ifc_class="IfcFireSuppressionTerminal", predefined_type="SPRINKLER", name=f"SPR-A{a_idx:02d}"
            )
            place_element(model, storey, spr, add_cylinder_representation(model, body_ctx, 25.0, 25.4),
                          sx, cy, AISLE_SPRINKLER_Z)

    # -----------------------------------------------------------------------
    # 8. MEP Routing (Axis-aligned, connected, 0-overlap T-junctions, clash-free)
    # -----------------------------------------------------------------------
    BRANCH_YS = {
        "A": 3000.0,
        "B": 6000.0,
        "C": 7600.0,
        "D": 11400.0,
        "E": 13800.0,
        "F": 16000.0,
    }
    SPINE_X = 1000.0
    BRANCH_END_X = 19800.0

    # --- 8A. Power Busway (OVERHEAD, Z = 3023.5 mm) ---
    bw_props = {"Service": "PowerBusway", "Tier": "Overhead", "Elevation_mm": BUSWAY_Z, "Width_mm": BUSWAY_W, "Height_mm": BUSWAY_H}
    bw_half = BUSWAY_W / 2.0
    create_axis_aligned_rect_segment(
        model, storey, body_ctx, "IfcCableSegment", "BUSBARSEGMENT", "Busway", "BW-ENTRY",
        (ENTRY_X, ENTRY_Y, BUSWAY_Z), (SPINE_X - bw_half, ENTRY_Y, BUSWAY_Z), BUSWAY_W, BUSWAY_H, bw_props
    )
    create_axis_aligned_rect_segment(
        model, storey, body_ctx, "IfcCableSegment", "BUSBARSEGMENT", "Busway", "BW-SPINE",
        (SPINE_X, BRANCH_YS["A"] - bw_half, BUSWAY_Z), (SPINE_X, BRANCH_YS["F"] + bw_half, BUSWAY_Z), BUSWAY_W, BUSWAY_H, bw_props
    )
    for rname, by in BRANCH_YS.items():
        create_axis_aligned_rect_segment(
            model, storey, body_ctx, "IfcCableSegment", "BUSBARSEGMENT", "Busway", f"BW-ROW-{rname}",
            (SPINE_X + bw_half, by, BUSWAY_Z), (BRANCH_END_X, by, BUSWAY_Z), BUSWAY_W, BUSWAY_H, bw_props
        )

    # --- 8B. Telecom Cable Tray (UNDER-FLOOR PLENUM, Z = -136.5 mm) ---
    ct_props = {"Service": "TelecomTray", "Tier": "UnderFloor", "Elevation_mm": TRAY_Z, "Width_mm": TRAY_W, "Height_mm": TRAY_H}
    ct_half = TRAY_W / 2.0
    create_axis_aligned_rect_segment(
        model, storey, body_ctx, "IfcCableCarrierSegment", "CABLELADDERSEGMENT", "CableTray", "CT-ENTRY",
        (ENTRY_X, ENTRY_Y, TRAY_Z), (SPINE_X - ct_half, ENTRY_Y, TRAY_Z), TRAY_W, TRAY_H, ct_props
    )
    create_axis_aligned_rect_segment(
        model, storey, body_ctx, "IfcCableCarrierSegment", "CABLELADDERSEGMENT", "CableTray", "CT-SPINE",
        (SPINE_X, BRANCH_YS["A"] - ct_half, TRAY_Z), (SPINE_X, BRANCH_YS["F"] + ct_half, TRAY_Z), TRAY_W, TRAY_H, ct_props
    )
    for rname, by in BRANCH_YS.items():
        create_axis_aligned_rect_segment(
            model, storey, body_ctx, "IfcCableCarrierSegment", "CABLELADDERSEGMENT", "CableTray", f"CT-ROW-{rname}",
            (SPINE_X + ct_half, by, TRAY_Z), (BRANCH_END_X, by, TRAY_Z), TRAY_W, TRAY_H, ct_props
        )

    # --- 8C. Chilled Water Pipe (UNDER-FLOOR PLENUM, Z = -465.85 mm) ---
    chw_props = {"Service": "ChilledWater", "Tier": "UnderFloor", "Elevation_mm": CHW_Z, "InsulatedOD_mm": CHW_OD}
    chw_half = CHW_OD / 2.0
    create_axis_aligned_pipe_segment(
        model, storey, body_ctx, "CHW-ENTRY",
        (ENTRY_X, ENTRY_Y, CHW_Z), (SPINE_X - chw_half, ENTRY_Y, CHW_Z), CHW_OD, chw_props
    )
    create_axis_aligned_pipe_segment(
        model, storey, body_ctx, "CHW-SPINE",
        (SPINE_X, 1200.0 - chw_half, CHW_Z), (SPINE_X, BRANCH_YS["F"] + chw_half, CHW_Z), CHW_OD, chw_props
    )
    for rname, by in BRANCH_YS.items():
        create_axis_aligned_pipe_segment(
            model, storey, body_ctx, f"CHW-ROW-{rname}",
            (SPINE_X + chw_half, by, CHW_Z), (BRANCH_END_X, by, CHW_Z), CHW_OD, chw_props
        )
    create_axis_aligned_pipe_segment(
        model, storey, body_ctx, "CHW-PERIM-CRAH",
        (SPINE_X + chw_half, 1200.0, CHW_Z), (25800.0, 1200.0, CHW_Z), CHW_OD, chw_props
    )

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    model.write(output_path)

    # Optional diagnostic reconciliation log
    rec_path = os.path.join(os.path.dirname(os.path.abspath(output_path)), "reconciliation.json")
    reconciliation = {
        "room_mm": {"width": ROOM_W, "depth": ROOM_D, "soffit_z": SOFFIT_Z, "slab_top_z": SLAB_TOP_Z},
        "clearances_mm": {
            "min_headroom": 2600.0,
            "achieved_busway_bottom": BUSWAY_Z - BUSWAY_H / 2.0,
            "sprinkler_deflector_z": CEIL_SPRINKLER_Z,
            "sprinkler_standoff_required": 460.0,
            "achieved_sprinkler_clearance": CEIL_SPRINKLER_Z - (BUSWAY_Z + BUSWAY_H / 2.0),
            "tray_busway_sep_required": 300.0,
            "achieved_tray_busway_sep_z": (BUSWAY_Z - BUSWAY_H / 2.0) - (TRAY_Z + TRAY_H / 2.0),
            "chw_above_pdu_dedicated_space": "None (CHW routed under-floor at Z=-465.85 mm)",
            "chw_insulated_od": CHW_OD,
        },
        "tiers": {
            "PowerBusway": {"zone": "Overhead", "centreline_z_mm": BUSWAY_Z},
            "TelecomTray": {"zone": "UnderFloor", "centreline_z_mm": TRAY_Z},
            "ChilledWater": {"zone": "UnderFloor", "centreline_z_mm": CHW_Z},
        },
    }
    with open(rec_path, "w", encoding="utf-8") as f:
        json.dump(reconciliation, f, indent=2)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    build_model(out)
