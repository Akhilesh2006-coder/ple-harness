"""CLASH_CHECK, offline. Needs ifcopenshell; the probe tests are skipped without."""
import asyncio, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
sys.path.insert(0, common.ROOT)
import clashes
try:
  import ifcopenshell
except ImportError:
  ifcopenshell = None

BUILD = '''
import sys, ifcopenshell, ifcopenshell.guid as g
m = ifcopenshell.file(schema="IFC4")
P = lambda *v: m.createIfcCartesianPoint([float(x) for x in v])
D = lambda *v: m.createIfcDirection([float(x) for x in v])
u = m.createIfcUnitAssignment([m.createIfcSIUnit(None, "LENGTHUNIT", "MILLI", "METRE")])
c = m.createIfcGeometricRepresentationContext(None, "Model", 3, 1e-5, m.createIfcAxis2Placement3D(P(0, 0, 0)))
m.createIfcProject(g.new(), None, "p", None, None, None, None, [c], u)
def add(kind, name, prof, at, axis, ref, long):
  pl = m.createIfcLocalPlacement(None, m.createIfcAxis2Placement3D(P(*at), D(*axis), D(*ref)))
  s = m.createIfcExtrudedAreaSolid(prof, m.createIfcAxis2Placement3D(P(0, 0, 0)), D(0, 0, 1), float(long))
  r = m.createIfcProductDefinitionShape(None, None, [m.createIfcShapeRepresentation(c, "Body", "SweptSolid", [s])])
  m.create_entity(kind, g.new(), Name=name, ObjectPlacement=pl, Representation=r)
R = lambda x, y: m.createIfcRectangleProfileDef("AREA", None, None, float(x), float(y))
C = lambda r: m.createIfcCircleProfileDef("AREA", None, None, float(r))
Z, X, Y = (0, 0, 1), (1, 0, 0), (0, 1, 0)
%s
m.write(sys.argv[1])
'''
CLEAN = '''
add("IfcColumn", "col", R(400, 400), (0, 0, 0), Z, X, 3000)
add("IfcFurniture", "rack", R(600, 600), (500, 0, 0), Z, X, 2000)
add("IfcPipeSegment", "far", C(50), (-1000, 1000, 2500), X, Y, 3000)
'''
BAD = CLEAN + '''
add("IfcFurniture", "hit", R(600, 600), (-450, 0, 0), Z, X, 2000)
add("IfcPipeSegment", "tee", C(50), (0, 960, 2500), Y, X, 1000)
add("IfcPipeSegment", "diag", C(50), (300, 300, 2500), Z, X, 100)
add("IfcCableCarrierSegment", "tray", R(100, 100), (2060, 1000, 2500), X, Y, 500)
'''
ROT = '''
# two bars turned 45 degrees: their boxes overlap, they do not
add("IfcBeam", "a", R(50, 50), (0, 0, 0), (1, 1, 0), Z, 1000)
add("IfcBeam", "b", R(50, 50), (200, 0, 0), (1, 1, 0), Z, 1000)
'''


def look(body, instruction="Write `out/solution.py`, which writes an IFC4 file to sys.argv[1]"):
  async def go():
    d = tempfile.mkdtemp(dir="/var/tmp")
    clashes.WORK = d + "/w"
    s = common.Session(d, instruction)
    real = s.exec
    async def mine(c, timeout_sec=120):
      return await real(c.replace("python3", sys.executable), timeout_sec)
    s.exec = mine
    c = clashes.Clashes(s, d); await c.start()
    await s.write_file(d + "/out/solution.py", BUILD % body if body else "raise SystemExit('boom')")
    return c, await c.look([d + "/out/solution.py"]), s.logs
  return asyncio.run(go())


class Clash(unittest.TestCase):
  def test_off_when_no_ifc_is_asked_for(self):
    self.assertEqual(look(CLEAN, "Write out/solution.py for sys.argv")[1], [])

  def test_a_script_that_stops_is_reported(self):
    out = look("")[1]
    self.assertIn("boom", clashes.message(out))

  @unittest.skipUnless(ifcopenshell, "no ifcopenshell")
  def test_clean(self):
    c, out, _ = look(CLEAN)
    self.assertEqual((out, c.counts), ([], [(0, 0)]))

  @unittest.skipUnless(ifcopenshell, "no ifcopenshell")
  def test_turned_bars(self):
    self.assertEqual(look(ROT)[0].counts, [(0, 0)])

  @unittest.skipUnless(ifcopenshell, "no ifcopenshell")
  def test_categories(self):
    c, out, logs = look(BAD)
    self.assertEqual(c.counts, [(1, 1)], out)
    self.assertIn("50.0 mm: 'col' (IfcColumn", out[0])
    self.assertIn("ONE SERVICE OVERLAPPING ITSELF", out[0])
    self.assertIn("[-200, -200, 0] to [-150, 200, 2000]", out[0])


if __name__ == "__main__":
  unittest.main()
