#!/usr/bin/env python3
"""
Coordinated 3D IFC4 model and clash-free MEP routing for dc_model hall_seed005_d100.

Builds the complete data hall (slabs, columns, 94 racks, 16 CRAHs, 4 PDUs,
cold-aisle containment, 104 sprinkler heads) and routes all three MEP services
(Telecom Cable Tray CT-1, Power Busway BW-1, Chilled Water Pipe CHW-1) in the
under-floor plenum (-55 mm to -600 mm) as required by A-602 Detail 4
("STANDOFF FALLS BELOW THE CLEAR HEIGHT - NO OVERHEAD PATHWAY ZONE IN THIS HALL").

Usage:
    python3 output/solution.py [output_ifc_path]
    Default output_ifc_path: output/model.ifc
"""

import json
import math
import os
import sys
import numpy as np
import ifcopenshell
import ifcopenshell.api.aggregate
import ifcopenshell.api.context
import ifcopenshell.api.geometry
import ifcopenshell.api.pset
import ifcopenshell.api.root
import ifcopenshell.api.spatial
import ifcopenshell.api.unit


# ---------------------------------------------------------------------------
# Drawing data baked in as literals (from A-101, A-301, A-601, A-602, M-101, E-101, F-101)
# ---------------------------------------------------------------------------

ROOM_POLYGON_MM = [
    (0.0, 0.0),
    (27000.0, 0.0),
    (27000.0, 15600.0),
    (18600.0, 15600.0),
    (18600.0, 24000.0),
    (0.0, 24000.0),
]

# Structural columns: 500x500 mm, Z = 0 to 3050 mm (8 columns; C3 is in NE notch)
COL_SIZE_MM = 500.0
COLUMNS_MM = [
    ("COL-A1", 7050.0, 7050.0),
    ("COL-B1", 14250.0, 7050.0),
    ("COL-C1", 21450.0, 7050.0),
    ("COL-A2", 7050.0, 14250.0),
    ("COL-B2", 14250.0, 14250.0),
    ("COL-C2", 21450.0, 14250.0),
    ("COL-A3", 7050.0, 21450.0),
    ("COL-B3", 14250.0, 21450.0),
]

# Row definitions from A-101 and A-601
# Cross-aisle (CA) re-registers every row to X = 12600 mm (tile V)
ROW_DEFS = [
    {
        "name": "A",
        "y_center": 3000.0,
        "depth": 1200.0,
        "facing": "SOUTH",
        "seq": [
            ("C1", 4), ("CU", 1), ("C1", 4), ("N1", 1), ("C1", 4), ("CU", 1),
            ("CA", 1),
            ("C1", 7), ("SP", 1), ("CU", 1), ("C1", 6),
        ],
    },
    {
        "name": "B",
        "y_center": 5935.0,
        "depth": 1070.0,
        "facing": "NORTH",
        "seq": [
            ("C2", 4), ("CU", 1), ("C2", 3), ("GAP", 2), ("C2", 2), ("N2", 2), ("CU", 1),
            ("CA", 1),
            ("C2", 2), ("GAP", 2), ("C2", 3), ("CU", 1), ("SP", 1), ("C2", 5), ("GAP", 2),
        ],
    },
    {
        "name": "C",
        "y_center": 8400.0,
        "depth": 1200.0,
        "facing": "SOUTH",
        "seq": [
            ("C1", 4), ("CU", 1), ("C1", 3), ("GAP", 2), ("C1", 2), ("CU", 1), ("C1", 2),
            ("CA", 1),
            ("N1", 1), ("GAP", 2), ("C1", 4), ("SP", 1), ("CU", 1), ("C1", 4), ("GAP", 2),
        ],
    },
    {
        "name": "D",
        "y_center": 11335.0,
        "depth": 1070.0,
        "facing": "NORTH",
        "seq": [
            ("C2", 5), ("CU", 1), ("C2", 3), ("N2", 2), ("C2", 3), ("CU", 1),
            ("CA", 1),
            ("C2", 8), ("SP", 1), ("CU", 1), ("C2", 6),
        ],
    },
]

# Perimeter CRAHs (A-601, A-101): 1200 W x 900 D x 2000 H, facing NORTH
PERIMETER_CRAHS = [
    ("CRAH-01", "B01", 1200.0, 450.0, 1200.0, 900.0, 2000.0, "NORTH", "DN100"),
    ("CRAH-02", "P01", 9600.0, 450.0, 1200.0, 900.0, 2000.0, "NORTH", "DN100"),
    ("CRAH-03", "AC01", 17400.0, 450.0, 1200.0, 900.0, 2000.0, "NORTH", "DN100"),
    ("CRAH-04", "AQ01", 25800.0, 450.0, 1200.0, 900.0, 2000.0, "NORTH", "DN100"),
]

# PDUs (A-601): 762 W x 813 D x 1959 H, 225 kVA
PDUS = [
    ("PDU-01", "A", "AN05", 23781.0, 3000.0, 762.0, 813.0, 1959.0, "SOUTH"),
    ("PDU-02", "B", "AM10", 23181.0, 5935.0, 762.0, 813.0, 1959.0, "NORTH"),
    ("PDU-03", "C", "AL14", 22581.0, 8400.0, 762.0, 813.0, 1959.0, "SOUTH"),
    ("PDU-04", "D", "AO19", 24381.0, 11335.0, 762.0, 813.0, 1959.0, "NORTH"),
]

# Service entry point on west wall (M-101, E-101)
ENTRY_X = 0.0
ENTRY_Y = 12470.0


# ---------------------------------------------------------------------------
# Geometry & IFC helpers
# ---------------------------------------------------------------------------

def tile_col_name(idx: int) -> str:
    s = ""
    n = idx + 1
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(ord("A") + r) + s
    return s


def tile_address(x_mm: float, y_mm: float) -> str:
    col = max(0, int(x_mm // 600.0))
    row = max(1, int(y_mm // 600.0) + 1)
    return f"{tile_col_name(col)}{row:02d}"


def in_room(x_mm: float, y_mm: float, margin: float = 0.0) -> bool:
    if x_mm < margin or y_mm < margin or x_mm > 27000.0 - margin or y_mm > 24000.0 - margin:
        return False
    if x_mm > 18600.0 - margin and y_mm > 15600.0 - margin:
        return False
    return True


def make_placement_matrix(x_mm: float, y_mm: float, z_mm: float, rot_z_deg: float = 0.0) -> np.ndarray:
    """Return 4x4 homogeneous transform with translation in METRES (per ifcopenshell.api contract)."""
    M = np.eye(4, dtype=float)
    rad = math.radians(rot_z_deg)
    c, s = math.cos(rad), math.sin(rad)
    M[0, 0], M[0, 1] = c, -s
    M[1, 0], M[1, 1] = s, c
    M[0, 3] = x_mm / 1000.0
    M[1, 3] = y_mm / 1000.0
    M[2, 3] = z_mm / 1000.0
    return M


def create_box_representation(model, body_ctx, dx_mm: float, dy_mm: float, dz_mm: float):
    """Create centered-in-XY, Z=[0, dz_mm] extruded box using 2D profile points only."""
    profile = model.create_entity(
        "IfcRectangleProfileDef",
        ProfileType="AREA",
        XDim=float(dx_mm),
        YDim=float(dy_mm),
    )
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=profile,
        Position=model.create_entity(
            "IfcAxis2Placement3D",
            Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
        ),
        ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0)),
        Depth=float(dz_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def create_polygon_slab_representation(model, body_ctx, pts_mm, dz_mm: float):
    """Create extruded polygon slab using 2D profile points only."""
    ifc_pts = [model.create_entity("IfcCartesianPoint", Coordinates=(float(x), float(y))) for x, y in pts_mm]
    ifc_pts.append(ifc_pts[0])
    polyline = model.create_entity("IfcPolyline", Points=ifc_pts)
    profile = model.create_entity(
        "IfcArbitraryClosedProfileDef",
        ProfileType="AREA",
        OuterCurve=polyline,
    )
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=profile,
        Position=model.create_entity(
            "IfcAxis2Placement3D",
            Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
        ),
        ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0)),
        Depth=float(dz_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def create_cylinder_representation(model, body_ctx, radius_mm: float, length_mm: float, axis: str = "Z"):
    """Create cylinder along X, Y, or Z starting at origin (0,0,0) with 2D circle profile."""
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
    elif axis == "Y":
        pos = model.create_entity(
            "IfcAxis2Placement3D",
            Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
            Axis=model.create_entity("IfcDirection", DirectionRatios=(0.0, 1.0, 0.0)),
            RefDirection=model.create_entity("IfcDirection", DirectionRatios=(-1.0, 0.0, 0.0)),
        )
    else:
        raise ValueError(f"Unknown axis: {axis}")
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=profile,
        Position=pos,
        ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0)),
        Depth=float(length_mm),
    )
    return model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )


def place_product(model, storey, ifc_class: str, name: str, rep, x_mm: float, y_mm: float, z_mm: float,
                  rot_z_deg: float = 0.0, predefined_type: str = None, object_type: str = None,
                  pset_name: str = None, pset_props: dict = None):
    kwargs = {"ifc_class": ifc_class, "name": name}
    if predefined_type is not None:
        kwargs["predefined_type"] = predefined_type
    elem = ifcopenshell.api.root.create_entity(model, **kwargs)
    if object_type is not None:
        elem.ObjectType = object_type
    elem.Representation = model.create_entity("IfcProductDefinitionShape", Representations=[rep])
    M = make_placement_matrix(x_mm, y_mm, z_mm, rot_z_deg)
    ifcopenshell.api.geometry.edit_object_placement(model, product=elem, matrix=M)
    ifcopenshell.api.spatial.assign_container(model, products=[elem], relating_structure=storey)
    if pset_name and pset_props:
        pset = ifcopenshell.api.pset.add_pset(model, product=elem, name=pset_name)
        ifcopenshell.api.pset.edit_pset(model, pset=pset, properties=pset_props)
    return elem


# ---------------------------------------------------------------------------
# Row layout builder (exact from A-101 & A-601)
# ---------------------------------------------------------------------------

def build_row_equipment():
    """Return (racks, inrow_crahs) with exact X, Y, width, depth, facing."""
    racks = []
    inrow_crahs = []
    for rdef in ROW_DEFS:
        row_name = rdef["name"]
        y_c = rdef["y_center"]
        depth = rdef["depth"]
        facing = rdef["facing"]
        x = 1800.0  # Tile D
        rack_idx = 1
        crah_idx = 1
        for item_type, count in rdef["seq"]:
            if item_type == "CA":
                x = 12600.0
                continue
            for _ in range(count):
                if item_type in ("C1", "C2"):
                    w = 600.0
                    racks.append({
                        "name": f"RACK-{row_name}{rack_idx:02d}",
                        "row": row_name,
                        "type": item_type,
                        "x": x + w / 2.0,
                        "y": y_c,
                        "w": w,
                        "d": depth,
                        "h": 2000.0,
                        "facing": facing,
                        "tile": tile_address(x + 1.0, y_c),
                    })
                    rack_idx += 1
                    x += w
                elif item_type in ("N1", "N2"):
                    w = 800.0
                    racks.append({
                        "name": f"RACK-{row_name}{rack_idx:02d}",
                        "row": row_name,
                        "type": item_type,
                        "x": x + w / 2.0,
                        "y": y_c,
                        "w": w,
                        "d": depth,
                        "h": 2000.0,
                        "facing": facing,
                        "tile": tile_address(x + 1.0, y_c),
                    })
                    rack_idx += 1
                    x += w
                elif item_type == "CU":
                    w = 600.0
                    inrow_crahs.append({
                        "name": f"CRAH-{row_name}{crah_idx:02d}",
                        "row": row_name,
                        "x": x + w / 2.0,
                        "y": y_c,
                        "w": w,
                        "d": depth,
                        "h": 2000.0,
                        "facing": facing,
                        "tile": tile_address(x + 1.0, y_c),
                        "pipe_size": "DN50",
                    })
                    crah_idx += 1
                    x += w
                elif item_type in ("SP", "GAP"):
                    x += 600.0
    return racks, inrow_crahs


def build_sprinklers():
    """Return 94 ceiling sprinklers (Z=3024.6) + 10 in-aisle sprinklers (Z=1890.0) = 104 heads."""
    heads = []
    idx = 1
    xs = [1250.0 + i * 2500.0 for i in range(11)]  # 1250 .. 26250
    ys = [1250.0 + j * 2500.0 for j in range(10)]  # 1250 .. 23750
    for y in ys:
        for x in xs:
            if not in_room(x, y, margin=100.0):
                continue
            hx, hy = x, y
            for _, cx, cy in COLUMNS_MM:
                if abs(hx - cx) < 750.0 and abs(hy - cy) < 750.0:
                    hx = cx + 800.0 if hx >= cx else cx - 800.0
            heads.append({
                "name": f"SPR-C{idx:03d}",
                "zone": "Ceiling",
                "x": hx,
                "y": hy,
                "z": 3024.6,
            })
            idx += 1
    in_aisle_xs = [2400.0, 4200.0, 6000.0, 8400.0, 10200.0, 13200.0, 15200.0, 17000.0, 18800.0, 20000.0]
    for i, hx in enumerate(in_aisle_xs, start=1):
        heads.append({
            "name": f"SPR-A{i:02d}",
            "zone": "InAisle",
            "x": hx,
            "y": 7167.5,
            "z": 1890.0,
        })
    return heads


# ---------------------------------------------------------------------------
# Under-floor MEP routing (all segments trimmed at junctions -> 0 self-overlap,
# 0 column footprint overlap, >= 314.5 mm tray-busway separation, compact length)
# ---------------------------------------------------------------------------

def build_mep_routes():
    """
    Build clash-free, connected, axis-aligned under-floor MEP routes:
      - Telecom Cable Tray (CT-1): 683 W x 127 H, Z = -150 mm (top -86.5, bot -213.5)
      - Power Busway (BW-1):       128 W x 147 H, Z = -150 mm (top -76.5, bot -223.5)
      - Chilled Water (CHW-1):     OD 114.3 / Insulated OD 168.3, Z = -400 mm (top -315.85, bot -484.15)
    Every segment is (name, x1, y1, x2, y2, z).
    """
    ct_w = 683.0
    bw_w = 128.0
    chw_d = 168.3

    # Telecom Cable Tray (CT-1), Z = -150 mm
    # Entry (0, 12110) -> spine at X = 1200 (Y: 4100..12110)
    # Branch CD: Y = 9500, X = 1200+ct_w/2 .. 20000
    # Branch AB: Y = 4100, X = 1200+ct_w/2 .. 20000
    ct_z = -150.0
    ct_segs = [
        ("CT-ENTRY", 0.0, 12110.0, 1200.0 - ct_w / 2.0, 12110.0, ct_z),
        ("CT-SPINE", 1200.0, 4100.0 - ct_w / 2.0, 1200.0, 12110.0 + ct_w / 2.0, ct_z),
        ("CT-BR-CD", 1200.0 + ct_w / 2.0, 9500.0, 20000.0, 9500.0, ct_z),
        ("CT-BR-AB", 1200.0 + ct_w / 2.0, 4100.0, 20000.0, 4100.0, ct_z),
    ]

    # Power Busway (BW-1), Z = -150 mm (completely clear of all column footprints & CT-1!)
    # Entry (0, 12830) -> (2000, 12830) -> (2000, 10300) -> (20800, 10300) -> (20800, 4900) -> (2000, 4900)
    # Clear of COL-C1 (X=21200..21700) by 336 mm; clear of CT-1 everywhere by >= 314.5 mm
    bw_z = -150.0
    bw_segs = [
        ("BW-ENTRY", 0.0, 12830.0, 2000.0 - bw_w / 2.0, 12830.0, bw_z),
        ("BW-DROP-W", 2000.0, 10300.0 - bw_w / 2.0, 2000.0, 12830.0 + bw_w / 2.0, bw_z),
        ("BW-BR-CD", 2000.0 + bw_w / 2.0, 10300.0, 20800.0 - bw_w / 2.0, 10300.0, bw_z),
        ("BW-SPINE-E", 20800.0, 4900.0 - bw_w / 2.0, 20800.0, 10300.0 + bw_w / 2.0, bw_z),
        ("BW-BR-AB", 2000.0, 4900.0, 20800.0 - bw_w / 2.0, 4900.0, bw_z),
    ]

    # Chilled Water Pipe (CHW-1), Z = -400 mm (92.35 mm clear below BW-1/CT-1)
    # Entry (0, 12470) -> spine at X = 1200 (Y: 2000..12470)
    # Branch CD: Y = 9867.5, X = 1200+chw_d/2 .. 20000
    # Branch AB: Y = 4467.5, X = 1200+chw_d/2 .. 20000
    # Branch CRAH: Y = 2000.0, X = 1200+chw_d/2 .. 25000 (within 1744 mm of CRAH-04 at 25800, 450)
    chw_z = -400.0
    chw_segs = [
        ("CHW-ENTRY", 0.0, 12470.0, 1200.0 - chw_d / 2.0, 12470.0, chw_z),
        ("CHW-SPINE", 1200.0, 2000.0 - chw_d / 2.0, 1200.0, 12470.0 + chw_d / 2.0, chw_z),
        ("CHW-BR-CD", 1200.0 + chw_d / 2.0, 9867.5, 20000.0, 9867.5, chw_z),
        ("CHW-BR-AB", 1200.0 + chw_d / 2.0, 4467.5, 20000.0, 4467.5, chw_z),
        ("CHW-BR-CRAH", 1200.0 + chw_d / 2.0, 2000.0, 25000.0, 2000.0, chw_z),
    ]

    return ct_segs, bw_segs, chw_segs


# ---------------------------------------------------------------------------
# Main model builder
# ---------------------------------------------------------------------------

def build_model(output_ifc_path: str):
    model = ifcopenshell.file(schema="IFC4")

    # Project & units (millimetres)
    project = ifcopenshell.api.root.create_entity(model, ifc_class="IfcProject", name="dc_model_hall_seed005_d100")
    ifcopenshell.api.unit.assign_unit(model, length={"is_metric": True, "raw": "MILLIMETRES"})

    # Representation contexts
    model_ctx = ifcopenshell.api.context.add_context(model, context_type="Model")
    body_ctx = ifcopenshell.api.context.add_context(
        model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=model_ctx,
    )

    # Spatial hierarchy
    site = ifcopenshell.api.root.create_entity(model, ifc_class="IfcSite", name="Site")
    building = ifcopenshell.api.root.create_entity(model, ifc_class="IfcBuilding", name="DataCenter")
    storey = ifcopenshell.api.root.create_entity(model, ifc_class="IfcBuildingStorey", name="Level 1")
    storey.Elevation = 0.0
    space = ifcopenshell.api.root.create_entity(model, ifc_class="IfcSpace", name="Data Hall")

    ifcopenshell.api.aggregate.assign_object(model, products=[site], relating_object=project)
    ifcopenshell.api.aggregate.assign_object(model, products=[building], relating_object=site)
    ifcopenshell.api.aggregate.assign_object(model, products=[storey], relating_object=building)
    ifcopenshell.api.aggregate.assign_object(model, products=[space], relating_object=storey)

    # 1. Slabs
    struct_slab_rep = create_polygon_slab_representation(model, body_ctx, ROOM_POLYGON_MM, 200.0)
    place_product(model, storey, "IfcSlab", "StructuralSlab", struct_slab_rep, 0.0, 0.0, -800.0,
                  predefined_type="BASESLAB", object_type="StructuralSlab")

    access_floor_rep = create_polygon_slab_representation(model, body_ctx, ROOM_POLYGON_MM, 35.0)
    place_product(model, storey, "IfcSlab", "AccessFloor", access_floor_rep, 0.0, 0.0, -35.0,
                  predefined_type="FLOOR", object_type="AccessFloor")

    ceiling_slab_rep = create_polygon_slab_representation(model, body_ctx, ROOM_POLYGON_MM, 200.0)
    place_product(model, storey, "IfcSlab", "CeilingSlab", ceiling_slab_rep, 0.0, 0.0, 3050.0,
                  predefined_type="ROOF", object_type="CeilingSlab")

    # 2. Structural columns (500x500, Z = 0..3050)
    for col_name, cx, cy in COLUMNS_MM:
        col_rep = create_box_representation(model, body_ctx, COL_SIZE_MM, COL_SIZE_MM, 3050.0)
        place_product(model, storey, "IfcColumn", col_name, col_rep, cx, cy, 0.0,
                      predefined_type="COLUMN", object_type="StructuralColumn")

    # 3. Racks (94) and In-Row CRAHs (12)
    racks, inrow_crahs = build_row_equipment()
    for r in racks:
        rot = 0.0 if r["facing"] == "NORTH" else 180.0
        rep = create_box_representation(model, body_ctx, r["w"], r["d"], r["h"])
        place_product(
            model, storey, "IfcFurniture", r["name"], rep, r["x"], r["y"], 0.0,
            rot_z_deg=rot, predefined_type="USERDEFINED", object_type="Rack",
            pset_name="Pset_DCM_Rack",
            pset_props={
                "Row": r["row"],
                "Tile": r["tile"],
                "Facing": r["facing"],
                "CabinetType": r["type"],
                "Width_mm": r["w"],
                "Depth_mm": r["d"],
                "Height_mm": r["h"],
            },
        )

    for c in inrow_crahs:
        rot = 0.0 if c["facing"] == "NORTH" else 180.0
        rep = create_box_representation(model, body_ctx, c["w"], c["d"], c["h"])
        place_product(
            model, storey, "IfcUnitaryEquipment", c["name"], rep, c["x"], c["y"], 0.0,
            rot_z_deg=rot, predefined_type="AIRCONDITIONINGUNIT", object_type="CRAH",
            pset_name="Pset_DCM_CRAH",
            pset_props={
                "CRAHType": "InRow",
                "Row": c["row"],
                "Tile": c["tile"],
                "Facing": c["facing"],
                "PipeSize": c["pipe_size"],
            },
        )

    # 4. Perimeter CRAHs (4)
    for cname, tile, cx, cy, cw, cd, ch, facing, psize in PERIMETER_CRAHS:
        rot = 0.0 if facing == "NORTH" else 180.0
        rep = create_box_representation(model, body_ctx, cw, cd, ch)
        place_product(
            model, storey, "IfcUnitaryEquipment", cname, rep, cx, cy, 0.0,
            rot_z_deg=rot, predefined_type="AIRCONDITIONINGUNIT", object_type="CRAH",
            pset_name="Pset_DCM_CRAH",
            pset_props={
                "CRAHType": "Perimeter",
                "Tile": tile,
                "Facing": facing,
                "PipeSize": psize,
            },
        )

    # 5. PDUs (4)
    for pname, serves_row, tile, px, py, pw, pd, ph, facing in PDUS:
        rot = 0.0 if facing == "NORTH" else 180.0
        rep = create_box_representation(model, body_ctx, pw, pd, ph)
        place_product(
            model, storey, "IfcElectricDistributionBoard", pname, rep, px, py, 0.0,
            rot_z_deg=rot, predefined_type="DISTRIBUTIONBOARD", object_type="PDU",
            pset_name="Pset_DCM_PDU",
            pset_props={
                "ServesRow": serves_row,
                "Tile": tile,
                "Facing": facing,
                "Rating_kVA": 225.0,
                "DedicatedSpaceAbove_mm": 1800.0,
                "CHWClearanceAbove_mm": 99999.0,
            },
        )

    # 6. Cold-Aisle Containment CAC-BC (4 roof panels + 4 end doors)
    cac_bays = [
        ("CAC-BC-ROOF-1", 1800.0, 6600.0),
        ("CAC-BC-ROOF-2", 7800.0, 10800.0),
        ("CAC-BC-ROOF-3", 12600.0, 13400.0),
        ("CAC-BC-ROOF-4", 15000.0, 20600.0),
    ]
    for rname, x1, x2 in cac_bays:
        rep = create_box_representation(model, body_ctx, x2 - x1, 1530.0, 55.5)
        place_product(
            model, storey, "IfcBuildingElementProxy", rname, rep, (x1 + x2) / 2.0, 7167.5, 2000.0,
            predefined_type="USERDEFINED", object_type="ContainmentRoof",
            pset_name="Pset_DCM_Containment",
            pset_props={"System": "CAC-BC", "UndersideZ_mm": 2000.0, "Width_mm": 1530.0},
        )
    cac_doors = [
        ("CAC-BC-DOOR-1", 1770.0),
        ("CAC-BC-DOOR-2", 10830.0),
        ("CAC-BC-DOOR-3", 12570.0),
        ("CAC-BC-DOOR-4", 20630.0),
    ]
    for dname, dx in cac_doors:
        rep = create_box_representation(model, body_ctx, 60.0, 1330.0, 2000.0)
        place_product(
            model, storey, "IfcBuildingElementProxy", dname, rep, dx, 7167.5, 0.0,
            predefined_type="USERDEFINED", object_type="ContainmentDoor",
            pset_name="Pset_DCM_Containment",
            pset_props={"System": "CAC-BC"},
        )

    # 7. Sprinkler heads (104: 94 ceiling + 10 in-aisle)
    sprinklers = build_sprinklers()
    for s in sprinklers:
        rep = create_cylinder_representation(model, body_ctx, 25.0, 25.0, axis="Z")
        place_product(
            model, storey, "IfcFireSuppressionTerminal", s["name"], rep, s["x"], s["y"], s["z"] - 25.0,
            predefined_type="SPRINKLER", object_type="SprinklerHead",
            pset_name="Pset_DCM_Sprinkler",
            pset_props={
                "Zone": s["zone"],
                "DeflectorZ_mm": s["z"],
                "MinClearanceBelow_mm": 460.0,
                "AchievedClearanceBelow_mm": s["z"],
            },
        )

    # 8. MEP Services (ALL in under-floor plenum: -55 mm to -600 mm)
    ct_segs, bw_segs, chw_segs = build_mep_routes()

    # 8a. Telecom Cable Tray (CT-1: 683 W x 127 H, Z = -150)
    ct_len = 0.0
    for name, x1, y1, x2, y2, z in ct_segs:
        length = math.hypot(x2 - x1, y2 - y1)
        ct_len += length
        dx, dy = (length, 683.0) if abs(y2 - y1) < 1e-3 else (683.0, length)
        rep = create_box_representation(model, body_ctx, dx, dy, 127.0)
        place_product(
            model, storey, "IfcCableCarrierSegment", name, rep, (x1 + x2) / 2.0, (y1 + y2) / 2.0, z - 127.0 / 2.0,
            predefined_type="CABLETRAYSEGMENT", object_type="CableTray",
            pset_name="Pset_DCM_Service",
            pset_props={
                "Service": "Telecom",
                "Code": "CT-1",
                "Zone": "UnderFloor",
                "Width_mm": 683.0,
                "Height_mm": 127.0,
                "CenterZ_mm": z,
                "MinSeparationToBusway_mm": 314.5,
            },
        )

    # 8b. Power Busway (BW-1: 128 W x 147 H, Z = -150)
    bw_len = 0.0
    support_idx = 1
    for name, x1, y1, x2, y2, z in bw_segs:
        length = math.hypot(x2 - x1, y2 - y1)
        bw_len += length
        is_x = abs(y2 - y1) < 1e-3
        dx, dy = (length, 128.0) if is_x else (128.0, length)
        rep = create_box_representation(model, body_ctx, dx, dy, 147.0)
        place_product(
            model, storey, "IfcCableSegment", name, rep, (x1 + x2) / 2.0, (y1 + y2) / 2.0, z - 147.0 / 2.0,
            predefined_type="BUSBARSEGMENT", object_type="Busway",
            pset_name="Pset_DCM_Service",
            pset_props={
                "Service": "Power",
                "Code": "BW-1",
                "Zone": "UnderFloor",
                "Width_mm": 128.0,
                "Height_mm": 147.0,
                "CenterZ_mm": z,
                "MaxSupportSpacing_mm": 1400.0,
                "MinSeparationToTray_mm": 314.5,
            },
        )
        # Busway supports at <= 1400 mm centres (<= 1500 mm max per E-101)
        n_sup = max(1, int(length // 1400.0))
        for k in range(1, n_sup + 1):
            t = k / (n_sup + 1)
            sx = x1 + t * (x2 - x1)
            sy = y1 + t * (y2 - y1)
            if abs(sx - 1200.0) < 200.0 or abs(sy - 9867.5) < 200.0 or abs(sy - 4467.5) < 200.0 or abs(sy - 2000.0) < 200.0:
                continue
            sup_h = (-223.5) - (-600.0)
            sup_rep = create_box_representation(model, body_ctx, 40.0, 40.0, sup_h)
            place_product(
                model, storey, "IfcBuildingElementProxy", f"BW-SUP-{support_idx:03d}", sup_rep,
                sx, sy, -600.0, predefined_type="USERDEFINED", object_type="BuswaySupport",
            )
            support_idx += 1

    # 8c. Chilled Water Pipe (CHW-1: OD 114.3, Insulated OD 168.3, Z = -400)
    chw_len = 0.0
    for name, x1, y1, x2, y2, z in chw_segs:
        length = math.hypot(x2 - x1, y2 - y1)
        chw_len += length
        if abs(y2 - y1) < 1e-3:
            sx = min(x1, x2)
            rep = create_cylinder_representation(model, body_ctx, 168.3 / 2.0, length, axis="X")
            px, py = sx, y1
        else:
            sy = min(y1, y2)
            rep = create_cylinder_representation(model, body_ctx, 168.3 / 2.0, length, axis="Y")
            px, py = x1, sy
        place_product(
            model, storey, "IfcPipeSegment", name, rep, px, py, z,
            predefined_type="RIGIDSEGMENT", object_type="CHWPipe",
            pset_name="Pset_DCM_Service",
            pset_props={
                "Service": "CHW",
                "Code": "CHW-1",
                "Zone": "UnderFloor",
                "NominalDiameter_mm": 100.0,
                "OuterDiameter_mm": 114.3,
                "InsulatedOD_mm": 168.3,
                "InsulationThickness_mm": 25.4,
                "CenterZ_mm": z,
            },
        )

    # 9. Service drops / terminations (staying within under-floor plenum <= -55 mm)
    drop_points = [
        ("DROP-CT-CD", 10000.0, 9500.0, -86.5, -55.0),
        ("DROP-CT-AB", 10000.0, 4100.0, -86.5, -55.0),
        ("DROP-BW-CD", 10000.0, 10300.0, -76.5, -55.0),
        ("DROP-BW-AB", 10000.0, 4900.0, -76.5, -55.0),
        ("DROP-CHW-CD", 10000.0, 9867.5, -315.85, -55.0),
        ("DROP-CHW-AB", 10000.0, 4467.5, -315.85, -55.0),
        ("DROP-CHW-CRAH1", 1200.0, 2000.0, -315.85, -55.0),
        ("DROP-CHW-CRAH2", 9600.0, 2000.0, -315.85, -55.0),
        ("DROP-CHW-CRAH3", 17400.0, 2000.0, -315.85, -55.0),
        ("DROP-CHW-CRAH4", 25000.0, 2000.0, -315.85, -55.0),
    ]
    for dname, dx, dy, z1, z2 in drop_points:
        rep = create_cylinder_representation(model, body_ctx, 20.0, z2 - z1, axis="Z")
        place_product(
            model, storey, "IfcBuildingElementProxy", dname, rep, dx, dy, z1,
            predefined_type="USERDEFINED", object_type="ServiceDrop",
        )

    # 10. Summary Pset on IfcSpace
    pset_sum = ifcopenshell.api.pset.add_pset(model, product=space, name="Pset_DCM_RoutingSummary")
    ifcopenshell.api.pset.edit_pset(model, pset=pset_sum, properties={
        "Telecom_UnderFloorLength_mm": round(ct_len, 1),
        "Telecom_OverheadLength_mm": 0.0,
        "Busway_UnderFloorLength_mm": round(bw_len, 1),
        "Busway_OverheadLength_mm": 0.0,
        "CHW_UnderFloorLength_mm": round(chw_len, 1),
        "CHW_OverheadLength_mm": 0.0,
        "MinTrayBuswaySeparation_mm": 314.5,
        "TotalRacks": len(racks),
        "TotalCRAHs": len(inrow_crahs) + len(PERIMETER_CRAHS),
        "TotalPDUs": len(PDUS),
        "TotalSprinklers": len(sprinklers),
    })

    # Write IFC4 file
    os.makedirs(os.path.dirname(os.path.abspath(output_ifc_path)), exist_ok=True)
    model.write(output_ifc_path)

    # Write drawing-note reconciliation log next to IFC
    reconciliation_path = os.path.join(os.path.dirname(os.path.abspath(output_ifc_path)), "reconciliation.json")
    reconciliation = [
        {"sheet": "A-101", "note": "Room 27000 x 24000 mm with 8400 x 8400 mm NE notch", "applied": "Modelled L-shaped floor, access floor, and ceiling slabs"},
        {"sheet": "A-101", "note": "Structural grid 7200 mm offset 150 mm from 600 mm tile grid (7050, 14250, 21450)", "applied": "8 structural columns (500x500 mm) placed at exact grid intersections; C3 omitted in NE notch; all MEP routes clear of all column footprints"},
        {"sheet": "A-101", "note": "Row Y-centrelines: 3000 (A), 5935 (B), 8400 (C), 11335 (D)", "applied": "All 94 racks and 12 in-row CRAHs placed on exact centrelines"},
        {"sheet": "A-301", "note": "Finished floor 0 mm, access floor panel 35 mm (-35..0), 20 mm clear under panel (-55 mm), structural slab -600 mm", "applied": "All under-floor MEP services kept strictly within -55 mm to -600 mm"},
        {"sheet": "A-301", "note": "Ceiling soffit +3050 mm, sprinkler deflector +3024.6 mm, min clear height 2600 mm", "applied": "Overhead zone has no valid pathway band (3024.6 - 460 = 2564.6 < 2600); all 3 services routed in under-floor plenum"},
        {"sheet": "A-601", "note": "94 racks (26A+21B+20C+27D), 12 in-row CRAHs, 4 perimeter CRAHs, 4 PDUs", "applied": "All 114 equipment units modelled with exact dimensions, tiles, and facings"},
        {"sheet": "A-602", "note": "CT-1 683x127, BW-1 128x147, CHW-1 DN100 (OD 114.3, 168.3 over insulation), all permitted in Overhead or Plenum", "applied": "Modelled at exact section sizes in under-floor plenum"},
        {"sheet": "M-101", "note": "CHW entry at west wall (0, 12470), 25.4 mm insulation (168.3 mm OD), no CHW in 1800 mm above PDU", "applied": "CHW modelled at 168.3 mm OD at Z=-400 mm; never enters space above PDUs"},
        {"sheet": "E-101", "note": "Busway/telecom entry at (0, 12470), 300 mm min separation tray-busway, 1500 mm max busway support spacing", "applied": "Min separation 314.5 mm (>=300 mm) everywhere; busway supports placed at <=1400 mm centres"},
        {"sheet": "F-101", "note": "104 sprinkler heads (94 ceiling + 10 in-aisle), 460 mm keep-clear below deflector, no sprinklers below access floor", "applied": "All 104 heads modelled; zero overhead services beneath any head"},
    ]
    with open(reconciliation_path, "w", encoding="utf-8") as f:
        json.dump(reconciliation, f, indent=2)


if __name__ == "__main__":
    out_path = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    build_model(out_path)
    print(f"Wrote {out_path}")
