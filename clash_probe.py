"""Runs inside the task container: overlaps between the solids of one IFC file.

usage: python clash_probe.py model.ifc
Prints one JSON object. Needs only ifcopenshell and numpy.
"""

import json
import sys

import ifcopenshell
import ifcopenshell.geom
import numpy as np

LIMIT = 2.0  # mm of overlap that count as a clash
NEAR = 25.4  # mm, reported apart for pipes
NOT_SOLID = ("IfcSpace", "IfcOpeningElement", "IfcVirtualElement", "IfcAnnotation",
             "IfcGrid", "IfcSpatialZone")


def parts(verts, faces):
  """The separate bodies of one mesh, as (vertices, faces)."""
  # corners are repeated per face, so they are joined by position first
  _, back = np.unique(np.round(verts, 2), axis=0, return_inverse=True)
  back = back.reshape(-1)
  n = back.max() + 1
  pts = np.zeros((n, 3))
  pts[back] = verts
  f = back[faces]
  root = np.arange(n)
  while True:
    low = root[f].min(axis=1)
    new = root.copy()
    np.minimum.at(new, f.ravel(), np.repeat(low, 3))
    new = new[new]
    if (new == root).all():
      break
    root = new
  for r in np.unique(root[f[:, 0]]):
    mine = f[root[f[:, 0]] == r]
    used = np.unique(mine)
    yield pts[used], np.searchsorted(used, mine)


def unique_dirs(v):
  length = np.linalg.norm(v, axis=1)
  v = v[length > 1e-9] / length[length > 1e-9][:, None]
  if not len(v):
    return v
  lead = np.take_along_axis(v, np.abs(v).argmax(axis=1)[:, None], 1)
  return np.unique(np.round(v * np.sign(lead), 4), axis=0)


class Body:
  """One solid of one element."""

  def __init__(self, owner, v, f):
    self.owner, self.v = owner, v
    self.lo, self.hi = v.min(axis=0), v.max(axis=0)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    nrm = np.cross(b - a, c - a)
    size = np.linalg.norm(nrm, axis=1)
    ok = size > 1e-6
    unit = nrm[ok] / size[ok][:, None]
    self.normals = unique_dirs(nrm)
    self.edges = unique_dirs(np.concatenate([b - a, c - b, a - c]))
    # convex when no corner lies outside the plane of any face
    side = (v @ unit.T) - (a[ok] * unit).sum(axis=1)
    self.convex = bool((side.max(axis=0) < 0.5).all() or (side.min(axis=0) > -0.5).all())
    self.box = self.convex and len(self.normals) == 3 and bool(
        (np.abs(self.normals).max(axis=1) > 0.99999).all())
    self.tri = np.stack([a, b, c], axis=1)


def depth(a, b):
  """How far two convex bodies overlap in mm; negative is the gap."""
  gap = np.minimum(a.hi, b.hi) - np.maximum(a.lo, b.lo)
  if (a.box and b.box) or gap.min() < -NEAR - LIMIT:
    return float(gap.min())
  cross = np.cross(a.edges[:, None, :], b.edges[None, :, :]).reshape(-1, 3)
  axes = np.concatenate([a.normals, b.normals, unique_dirs(cross)])
  pa, pb = a.v @ axes.T, b.v @ axes.T
  return float((np.minimum(pa.max(0), pb.max(0)) - np.maximum(pa.min(0), pb.min(0))).min())


def inside(points, tri):
  """Which points lie in a closed mesh (rays in a skew direction)."""
  d = np.array([0.5377, 0.2113, 0.8162])
  e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
  h = np.cross(d, e2)
  det = (e1 * h).sum(1)
  ok = np.abs(det) > 1e-12
  tri, e1, e2, h, det = tri[ok], e1[ok], e2[ok], h[ok], det[ok]
  s = points[:, None, :] - tri[None, :, 0, :]
  u = (s * h).sum(2) / det
  q = np.cross(s, e1[None])
  v = (q @ d) / det
  t = (q * e2[None]).sum(2) / det
  return ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)).sum(1) % 2 == 1


def rough(a, b):
  """Overlap when one body is not convex: sampled in the shared box."""
  lo, hi = np.maximum(a.lo, b.lo), np.minimum(a.hi, b.hi)
  if (hi - lo).min() <= LIMIT:
    return float((hi - lo).min()), lo, hi
  axis = [np.linspace(lo[i] + LIMIT / 2, hi[i] - LIMIT / 2, 12) for i in range(3)]
  grid = np.stack(np.meshgrid(*axis, indexing="ij"), -1).reshape(-1, 3)
  hit = grid[inside(grid, a.tri) & inside(grid, b.tri)]
  if not len(hit):
    return 0.0, lo, hi
  low, high = hit.min(0), hit.max(0)
  return float(max((high - low).min(), LIMIT + 0.1)), low, high


def main(path):
  model = ifcopenshell.open(path)
  settings = ifcopenshell.geom.settings()
  settings.set("use-world-coords", True)
  settings.set("mesher-linear-deflection", 0.0005)
  bodies, elements, failed = [], [], []
  for e in model.by_type("IfcProduct"):
    if not e.Representation or any(e.is_a(k) for k in NOT_SOLID):
      continue
    try:
      shape = ifcopenshell.geom.create_shape(settings, e)  # owns the arrays
      g = shape.geometry
    except RuntimeError:
      failed.append(f"{e.is_a()} {e.Name}")
      continue
    v = np.array(g.verts, float).reshape(-1, 3) * 1000.0  # metres to mm
    f = np.array(g.faces, int).reshape(-1, 3)
    if not len(f):
      continue
    n = len(elements)
    elements.append({"id": e.GlobalId, "name": e.Name or "", "class": e.is_a(),
                     "type": getattr(e, "ObjectType", None) or "",
                     "service": e.is_a("IfcDistributionFlowElement")
                                and (e.is_a("IfcFlowSegment") or e.is_a("IfcFlowFitting")),
                     "kind": e.is_a().replace("Segment", "").replace("Fitting", ""),
                     "lo": [round(float(x)) for x in v.min(0)],
                     "hi": [round(float(x)) for x in v.max(0)]})
    bodies += [Body(n, *p) for p in parts(v, f)]
  if not bodies:
    print(json.dumps({"elements": 0, "clashes": [], "own": [], "near": [], "failed": failed}))
    return
  lo, hi = np.array([b.lo for b in bodies]), np.array([b.hi for b in bodies])
  worst = {}
  for i, a in enumerate(bodies):
    room = (np.minimum(a.hi, hi[i + 1:]) - np.maximum(a.lo, lo[i + 1:])).min(axis=1)
    for j in np.nonzero(room > -NEAR)[0] + i + 1:
      b = bodies[j]
      if a.owner == b.owner:
        continue
      if a.convex and b.convex:
        d, l, h = depth(a, b), np.maximum(a.lo, b.lo), np.minimum(a.hi, b.hi)
      else:
        d, l, h = rough(a, b)
      key = (a.owner, b.owner)
      if key not in worst or d > worst[key][0]:
        worst[key] = (d, l, h)
  out = {"clashes": [], "own": [], "near": []}
  for (i, j), (d, l, h) in sorted(worst.items(), key=lambda x: -x[1][0]):
    a, b = elements[i], elements[j]
    item = {"a": i, "b": j, "mm": round(d, 1), "at": [round(float(x)) for x in l],
            "to": [round(float(x)) for x in h]}
    same = a["service"] and b["service"] and a["kind"] == b["kind"]
    if d > LIMIT:
      out["own" if same else "clashes"].append(item)
    elif d > LIMIT - NEAR and not same and ("IfcPipeSegment" in (a["class"], b["class"])):
      out["near"].append(item)
  used = {x[k] for v in out.values() for x in v for k in "ab"}
  print(json.dumps({"elements": len(elements), "failed": failed, **out,
                    "who": {str(n): elements[n] for n in used}}))


if __name__ == "__main__":
  main(sys.argv[1])
