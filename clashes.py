"""CLASH_CHECK: tests the solids of an IFC deliverable against each other.

When the task asks for an IFC file, or for a script that writes one, the file
is built the way the task says it is run, loaded, and every pair of solids is
tested for overlap (clash_probe.py, inside the task container). The model gets
the pairs with ids and coordinates. Overlaps between two pieces of one service
are listed apart: they are usually a junction drawn with overlapping ends.
"""

import json
import os
import re
import shlex

ROUNDS = 2  # times the model is sent back
SHOWN = 40  # pairs in one message, per category
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = "/tmp/.clash"


def who(e):
  name = f"{e['name']!r} " if e["name"] else ""
  return (f"{name}({e['class']}{' ' + e['type'] if e['type'] else ''}, id {e['id']},"
          f" box {e['lo']} to {e['hi']})")


class Clashes:
  """The IFC checks of one session and the rounds spent on them."""

  def __init__(self, session, roots):
    del roots  # same call as the other checks
    self.session = session
    self.rounds = 0
    self.counts = []  # (clashes, own-service overlaps) of each look
    self.on = bool(re.search(r"\bifc", session.instruction or "", re.I))

  async def start(self):
    if self.on:
      await self.session.exec(f"mkdir -p {WORK}")
      with open(os.path.join(HERE, "clash_probe.py"), encoding="utf-8") as f:
        await self.session.write_file(WORK + "/probe.py", f.read())

  def targets(self, made):
    """Files to test: scripts named in the task text first, else .ifc files."""
    text = self.session.instruction or ""
    mine = [p for p in made or [] if not p.startswith("/tmp/")]
    named = [p for p in mine if "/".join(p.split("/")[-2:]) in text]
    py = [p for p in named if p.endswith(".py")]
    if py and "argv" in text:
      return py
    return [p for p in named or mine if p.lower().endswith(".ifc")]

  async def probe(self, path):
    """The probe's report on one target, or a string saying why there is none."""
    model, run = path, ""
    if path.endswith(".py"):
      model = WORK + "/model.ifc"
      folder = os.path.dirname(os.path.dirname(path)) or "/"
      run = (f"rm -f {model}; cd {shlex.quote(folder)} && timeout 280 python3"
             f" {shlex.quote(path)} {model} >{WORK}/run.log 2>&1 ||"
             f" {{ echo RUNFAIL; tail -c 1500 {WORK}/run.log; exit 0; }}; ")
    got = await self.session.exec(
        run + f"timeout 120 python3 {WORK}/probe.py {shlex.quote(model)}"
        f" >{WORK}/out.json 2>{WORK}/err.log || {{ echo PROBEFAIL;"
        f" tail -c 600 {WORK}/err.log; }}", timeout_sec=420)
    said = got.get("output", "").strip()
    if said.startswith("RUNFAIL"):
      return "the script stopped with an error:\n" + said[7:].strip()
    if said.startswith("PROBEFAIL"):
      await self.session.log("clash check: probe failed: " + said[9:].strip()[-400:])
      return None
    return json.loads(await self.session.read_file(WORK + "/out.json"))

  async def look(self, made):
    if not self.on:
      return []
    out = []
    for path in self.targets(made)[:2]:
      got = await self.probe(path)
      if got is None:
        continue
      name = os.path.basename(path)
      if isinstance(got, str):
        await self.session.log(f"clash check {len(self.counts) + 1}: {name}: {got[:200]}")
        out.append(f"{name}: {got}")
        continue
      hard, own, near = got["clashes"], got["own"], got["near"]
      self.counts.append((len(hard), len(own)))
      await self.session.log(
          f"clash check {len(self.counts)}: {name}: {got['elements']} solids,"
          f" {len(hard)} clashes, {len(own)} own-service overlaps,"
          f" {len(near)} pipes closer than insulation")
      if hard or own or got["failed"]:
        out.append(self.describe(name, got))
    return out

  def describe(self, name, got):
    people = got.get("who", {})
    line = lambda c: (f"- {c['mm']} mm: {who(people[str(c['a'])])} with"
                      f" {who(people[str(c['b'])])}; they share {c['at']} to {c['to']}")

    def block(title, items):
      if not items:
        return []
      more = len(items) - SHOWN
      return [title] + [line(c) for c in items[:SHOWN]] + (
          [f"- and {more} more of this kind"] if more > 0 else [])
    text = [f"{name}: {len(got['clashes'])} clashes between different things and"
            f" {len(got['own'])} overlaps inside one service, among"
            f" {got['elements']} solids. Millimetres, world coordinates [x, y, z]."]
    text += block("CLASHES BETWEEN DIFFERENT THINGS (move or resize one; if a drawn"
                  " item is hit by another drawn item, one of them was read wrongly"
                  " from the drawings: look at the sheet again):", got["clashes"])
    text += block("ONE SERVICE OVERLAPPING ITSELF, mostly at junctions (end each"
                  " piece at the face of the piece it meets, so that they touch and"
                  " stay connected but do not share volume):", got["own"])
    text += block("NOT COUNTED, pipes with less than 25.4 mm free around them (a clash"
                  " only if insulation is required and the solid leaves it out):",
                  got["near"][:10])
    if got["failed"]:
      text.append("Could not be turned into solids: " + ", ".join(got["failed"][:10]))
    return "\n".join(text)


def message(lines):
  """What the model is told."""
  return ("You are not finished. The IFC model was built from your files and every"
          " pair of solids was tested for overlap of more than 2 mm.\n\n"
          + "\n\n".join(lines)
          + "\n\nFix the cause in the source, for all pairs of a kind and not only the"
          " ones listed. Do not delete required elements, shrink real sizes or break"
          " a service into unconnected pieces to get rid of a clash. Build it again,"
          " then reply with your summary.")
