"""Offline linter for the numbers in an engineering deliverable. No model calls, not wired into serve.py.

Source of every check (none comes from an evaluator or grader):
  arithmetic    general fact: a stated A x B = C, or a Total row, must be true to the precision printed.
  cross_file    general fact: one quantity has one value, so the files of one package must agree on it.
  no_unit       task statements ask for it ("Put units on every value", "SI, units on every value").
  mixed_units   general practice: one quantity is reported in one unit system, or with the conversion shown.
  dimensions    dimensional analysis: both sides of an equation have the same dimensions.
  bounds        general engineering fact; the basis of each bound is the last item of its BOUNDS row.

usage: unitlint.py FILE_OR_DIR [...]   prints one violation per line, exit 1 if there are any.
"""
import csv, io, json, math, os, re, sys

# ---------------------------------------------------------------- units
# name: (dimensions as exponents of force, length, time, temperature, current, money), SI factor, system)
def _u():
  F, L, T, K, A, D = [tuple(int(i == j) for j in range(6)) for i in range(6)]
  add = lambda *v: tuple(sum(x) for x in zip(*v))
  mul = lambda v, n: tuple(x * n for x in v)
  P, V, W = add(F, mul(L, -2)), mul(L, 3), add(F, L, mul(T, -1))
  E, Q, LF = add(F, L), add(V, mul(T, -1)), add(F, mul(L, -1))
  ft, inch, lbf, g = .3048, .0254, 4.4482216, 9.80665
  t = {}
  def d(names, dim, f, s):
    for n in names.split(","): t[n] = (dim, f, s)
  d("ft,feet,foot,LF,lf,lin ft,linear feet,′", L, ft, "US"); d("in,in.,inch,inches,″", L, inch, "US"); d("mi,mile,miles", L, 1609.344, "US"); d("yd", L, .9144, "US")
  d("mm", L, .001, "SI"); d("cm", L, .01, "SI"); d("m,meters,metres", L, 1, "SI"); d("km", L, 1000, "SI")
  d("sq ft,sf,SF,sq. ft.,square feet,ft²,ft2", mul(L, 2), ft**2, "US"); d("sq in,in²,in2,sq. in.", mul(L, 2), inch**2, "US"); d("ac,acre,acres", mul(L, 2), 4046.856, "US"); d("SY,sq yd", mul(L, 2), .836127, "US")
  d("m²,m2", mul(L, 2), 1, "SI"); d("mm²,mm2", mul(L, 2), 1e-6, "SI")
  d("cu ft,cf,CF,ft³,ft3", V, ft**3, "US"); d("cu yd,CY,cy,yd³", V, .764555, "US"); d("gal,gallons", V, .003785412, "US"); d("ac-ft,acre-feet,acre-ft", V, 1233.48, "US"); d("in³,in3", V, inch**3, "US")
  d("m³,m3", V, 1, "SI"); d("L,liters,litres", V, .001, "SI")
  d("lb,lbs,lbf,pounds", F, lbf, "US"); d("kip,kips,k", F, 1000 * lbf, "US"); d("N", F, 1, "SI"); d("kN", F, 1000, "SI"); d("kg", F, g, "SI")
  d("plf,lb/ft,lbs/ft", LF, lbf / ft, "US"); d("klf,kips/ft,k/ft", LF, 1000 * lbf / ft, "US"); d("kN/m", LF, 1000, "SI"); d("N/m", LF, 1, "SI")
  d("psf,lb/ft²,lb/ft2", P, lbf / ft**2, "US"); d("ksf", P, 1000 * lbf / ft**2, "US"); d("psi,psig", P, lbf / inch**2, "US"); d("ksi", P, 1000 * lbf / inch**2, "US")
  d("Pa", P, 1, "SI"); d("kPa", P, 1e3, "SI"); d("MPa", P, 1e6, "SI")
  d("pcf,lb/ft³,lb/ft3", add(F, mul(L, -3)), lbf / ft**3, "US"); d("pci", add(F, mul(L, -3)), lbf / inch**3, "US"); d("kN/m³,kN/m3", add(F, mul(L, -3)), 1000, "SI"); d("kg/m³,kg/m3", add(F, mul(L, -3)), g, "SI")
  d("kip-ft,k-ft,ft-kips,ft-k,kip·ft", E, 1000 * lbf * ft, "US"); d("lb-ft,ft-lb,ft-lbs", E, lbf * ft, "US"); d("kip-in,k-in", E, 1000 * lbf * inch, "US"); d("kN-m,kN·m", E, 1000, "SI")
  d("cfs,ft³/s,ft3/s", Q, ft**3, "US"); d("gpm,GPM,gal/min", Q, .003785412 / 60, "US"); d("mgd,MGD", Q, 3785.412 / 86400, "US"); d("L/s", Q, .001, "SI"); d("m³/s,m3/s", Q, 1, "SI"); d("cfm,CFM", Q, ft**3 / 60, "US"); d("ac-ft/yr,AFY", Q, 1233.48 / 31536000, "US")
  Vv = add(L, mul(T, -1)); d("ft/s,fps,ft/sec", Vv, ft, "US"); d("mph", Vv, .44704, "US"); d("m/s", Vv, 1, "SI"); d("ft/min,fpm", Vv, ft / 60, "US")
  for n, f in (("s,sec,seconds", 1), ("min,minutes", 60), ("h,hr,hrs,hours", 3600), ("days,day", 86400), ("yr,years,year", 31536000), ("ms", .001)): d(n, T, f, "any")
  d("W", W, 1, "any"); d("kW,kVA,kVAR,kvar", W, 1e3, "any"); d("MW,MVA", W, 1e6, "any"); d("VA", W, 1, "any"); d("hp,HP,bhp", W, 745.7, "US"); d("Btu/h,Btu/hr,BTU/h,BTU/hr,Btuh", W, .293071, "US"); d("MBH", W, 293.071, "US")
  d("kWh", E, 3.6e6, "any"); d("MWh", E, 3.6e9, "any"); d("Btu,BTU", E, 1055.06, "US"); d("kJ", E, 1e3, "SI"); d("MJ", E, 1e6, "SI")
  d("A,amps,amp", A, 1, "any"); d("kA", A, 1000, "any"); U = add(W, mul(A, -1)); d("V,volts", U, 1, "any"); d("kV", U, 1000, "any"); d("mV", U, .001, "any"); d("ohm,ohms,Ω", add(U, mul(A, -1)), 1, "any")
  d("°F,degF,deg F", K, 5 / 9, "US"); d("°C,degC,deg C", K, 1, "SI"); d("K", K, 1, "SI")
  d("USD", D, 1, "any")
  return t
UNITS = _u(); ZERO = (0,) * 6
ABS_TEMP = {"°F": 459.67, "degF": 459.67, "deg F": 459.67, "°C": 273.15, "degC": 273.15, "deg C": 273.15, "K": 0}
UNIT_RE = "(?:" + "|".join(re.escape(u) for u in sorted(UNITS, key=len, reverse=True)) + r")(?![A-Za-z0-9²³/·^])(?!-[A-Za-z])"
NUM_RE = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\.\d+|\d+"
# header and key suffixes: "length_ft", "WEIGHT (kips)"
KEYS = {**{u.lower().replace("/", "_per_"): u for u in UNITS}, "ft2": "ft²", "sf": "sf", "lb": "lb", "a": "A", "v": "V", "kw": "kW", "kva": "kVA", "c": "°C", "f": "°F", "degc": "°C", "degf": "°F", "usd": "USD", "k": "kip", "m": "m", "mpa": "MPa", "kpa": "kPa", "kn": "kN"}
# unit ratios that explain a stated result with the conversion left out (12 in/ft, 1000 lb/kip, 7.48 gal/ft3 ...)
CONV = [1, 1000, 1e6, 100, 12, 144, 1728, 3, 9, 27, 43560, 7.4805, 60, 3600, 24, 1440, 86400, 365, 8760, 12000, 448.83, 2000, 62.4, 3.412, .7457, 3.2808, 25.4, 304.8, math.sqrt(3), 325851, 1.9835, 8.34, 10, 52, 1.8]

def V(kind, where, quote, why): return {"check": kind, "where": where, "quote": re.sub(r"\s+", " ", quote).strip()[:300], "why": why}
def half(s):  # half of the last printed digit
  s = s.replace(",", ""); return .5 * 10 ** -len(s.split(".")[1]) if "." in s else .5
val = lambda s: float(s.replace(",", ""))

# ---------------------------------------------------------------- reading files
def table_to_rows(rows): return [["" if c is None else (f"{c:.10g}" if isinstance(c, float) else str(c)).strip() for c in r] for r in rows]
def read(path):
  """-> (lines [(where, text)], tables [(where, rows)], keys [(path, key, value)])"""
  e = path.rsplit(".", 1)[-1].lower(); L, T, K = [], [], []
  if e == "docx":
    import docx
    d = docx.Document(path)
    L = [(f"para {i+1}", p.text) for i, p in enumerate(d.paragraphs) if p.text.strip()]
    for i, t in enumerate(d.tables):
      rows = []
      for r in t.rows:
        seen, row = set(), []
        for c in r.cells:
          row.append("" if c._tc in seen else c.text); seen.add(c._tc)
        rows.append(row)
      T.append((f"table {i+1}", table_to_rows(rows)))
  elif e == "xlsx":
    import openpyxl
    for s in openpyxl.load_workbook(path, data_only=True):
      T.append((f"sheet {s.title}", table_to_rows(r for r in s.iter_rows(values_only=True) if any(c is not None for c in r))))
  elif e == "csv":
    T.append(("csv", table_to_rows(csv.reader(io.StringIO(open(path, encoding="utf-8-sig", errors="replace").read())))))
  elif e == "json":
    def walk(o, p):
      if isinstance(o, dict):
        for k, v in o.items(): walk(v, p + [str(k)])
      elif isinstance(o, list):
        for i, v in enumerate(o): walk(v, p + [str(v.get("id") or v.get("name") or i) if isinstance(v, dict) else str(i)])
      elif isinstance(o, (int, float)) and not isinstance(o, bool): K.append((".".join(p), p[-1] if not p[-1].isdigit() or len(p) < 2 else p[-2], float(o)))
      elif isinstance(o, str): L.append((".".join(p), o))
    try: walk(json.load(open(path)), [])
    except ValueError: pass
  elif e == "dxf":
    import ezdxf
    for x in ezdxf.readfile(path).modelspace():
      if x.dxftype() == "TEXT": L.append(("text", x.dxf.text))
      elif x.dxftype() == "MTEXT": L += [("mtext", t) for t in x.plain_text().split("\n")]
  elif e == "pdf":
    import pymupdf
    L = [(f"p{i+1}", t) for i, p in enumerate(pymupdf.open(path)) for t in p.get_text().split("\n") if t.strip()]
  elif e in ("md", "txt"):
    buf, last = [], ""
    for i, t in enumerate(open(path, encoding="utf-8", errors="replace").read().split("\n") + [""]):
      if t.lstrip().startswith("|"):
        if not re.fullmatch(r"[|\s:\-]+", t): buf.append([c.strip(" *`") for c in t.strip().strip("|").split("|")])
        continue
      if buf: T.append((f"table before line {i+1} ({last[:50]})", buf)); buf = []
      if t.strip(): last = t.strip(" #*")
      if t.strip(): L.append((f"line {i+1}", t.replace("**", "").replace("`", "")))
  return L, T, K

# ---------------------------------------------------------------- 1 and 5: stated equations
TOK = re.compile(rf"""(?P<sci>(?:{NUM_RE})\s*(?:[x×·*]\s*10\s*\^?\s*[-−]?\d+|[eE][-+]?\d+))(?![\d.])|(?P<num>{NUM_RE})|(?P<pow>\^|\*\*)|(?P<sup>[²³])|(?P<op>[×*·/÷+−–-]|(?<=[\s\d)])x(?=[\s\d(]))|(?P<par>[()\[\]])|(?P<eq>[=≈])|(?P<pct>%)|(?P<cur>\$)|(?P<unit>{UNIT_RE})|(?P<word>[A-Za-zγφΔσηρΩ_'"′″°][\w'"′″°./]*)|(?P<sp>\s+)|(?P<other>.)""", re.X)
SKIP = re.compile(r"\d{1,4}[/-]\d{1,2}[/-]\d{2,4}|\d+['′]-?\s?\d*|\b[A-Za-z]+-?\d[\w.-]*|\d+:\d+|\d+\s*-\s*\d+/\d+|§+\s*[\d.]+|\d+\+\d\d")
class Bad(Exception): pass

def plain(s):
  """LaTeX to plain text (a tab or form feed is what is left of \\times or \\frac after a bad escape)"""
  if not re.search(r"\\[a-zA-Z]|[\t]imes|[\t]ext\{", s): return s
  s = re.sub(r"(?:\\|\t)times\b|\times\b|\\cdot\b", "×", s); s = re.sub(r"(?:\\|\t)(?:t?ext|mathrm|textbf)\{([^{}]*)\}", r"\1", s)
  s = re.sub(r"\\d?frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s); s = re.sub(r"\^\{([^{}]*)\}", r"^(\1)", s)
  return re.sub(r"\\left|\\right|\\,|\\ |\$", " ", s).replace("\\", "") if s.count("$") % 2 == 0 else re.sub(r"\\left|\\right|\\,|\\ ", " ", s)
MASK = lambda s: SKIP.sub(lambda m: "\x00" * len(m[0]), s)
def tokens(s):
  out = []
  for m in TOK.finditer(MASK(s)):
    k = m.lastgroup
    if k != "sp": out.append((k, m[0], m.start(), m.end()))
  return out

class Expr:
  """value with interval, dimensions (None when unknown) and whether every number had a unit"""
  def __init__(self, toks, s): self.t, self.s, self.i, self.plain, self.ops, self.nums = toks, s, 0, [], 0, 0
  def peek(self): return self.t[self.i] if self.i < len(self.t) else (None, "", 0, 0)
  def next(self): self.i += 1; return self.t[self.i - 1]
  def parse(self):
    r = self.sum()
    if self.i < len(self.t): raise Bad
    return r
  def sum(self):
    a = self.prod()
    while self.peek()[0] == "op" and self.peek()[1] in "+−–-":
      tk = self.next()
      # a hyphen or dash is a minus only with a space on both sides
      if tk[1] in "–-" and not (self.s[tk[2]-1:tk[2]].isspace() and self.s[tk[3]:tk[3]+1].isspace()): raise Bad
      b = self.prod(); self.ops += 1; sg = 1 if tk[1] == "+" else -1
      a = self.add(a, b, sg)
    return a
  def add(self, a, b, sg):
    if a["d"] is not None and b["d"] is not None and a["u"] and b["u"]:
      if a["d"] != b["d"]: self.dimbad = (a["d"], b["d"])
    lo, hi = (b["lo"], b["hi"]) if sg > 0 else (-b["hi"], -b["lo"])
    si = None if a["si"] is None or b["si"] is None or a["d"] != b["d"] or ABS_TEMP.get(a["one"]) is not None else a["si"] + sg * b["si"]
    return dict(v=a["v"] + sg * b["v"], lo=a["lo"] + lo, hi=a["hi"] + hi, d=a["d"] if a["d"] == b["d"] else None, u=a["u"] and b["u"], si=si, one=a["one"])
  dimbad = None
  def prod(self):
    a = self.power()
    while self.peek()[0] == "op" and self.peek()[1] in "×*·/÷x":
      o = self.next()[1]; b = self.power(); self.ops += 1
      if o in "/÷":
        if b["lo"] <= 0 <= b["hi"] or not b["v"]: raise Bad
        c = [a["lo"] / b["lo"], a["lo"] / b["hi"], a["hi"] / b["lo"], a["hi"] / b["hi"]]; v = a["v"] / b["v"]; sg = -1
      else: c = [a["lo"] * b["lo"], a["lo"] * b["hi"], a["hi"] * b["lo"], a["hi"] * b["hi"]]; v = a["v"] * b["v"]; sg = 1
      d = None if a["d"] is None or b["d"] is None else tuple(x + sg * y for x, y in zip(a["d"], b["d"]))
      si = None if a["si"] is None or b["si"] is None else a["si"] * b["si"] ** sg
      a = dict(v=v, lo=min(c), hi=max(c), d=d, u=True, si=si, one=None)
    return a
  def power(self):
    a = self.atom()
    k, x, *_ = self.peek()
    if k in ("sup", "pow"):
      self.next(); n = {"²": 2, "³": 3}.get(x)
      if n is None:
        b = self.atom(); n = b["v"]
      if a["v"] <= 0 or a["lo"] <= 0 or abs(n) > 20: raise Bad
      self.ops += 1; q = sorted((a["lo"] ** n, a["hi"] ** n))
      a = dict(v=a["v"] ** n, lo=q[0], hi=q[1], d=None if a["d"] is None or any(x * n % 1 for x in a["d"]) else tuple(x * n for x in a["d"]), u=a["u"], si=None if a["si"] is None else a["si"] ** n, one=None)
    return a
  def atom(self):
    k, x, *_ = self.next() if self.i < len(self.t) else (None, "")
    if k == "par" and x in "([":
      a = self.sum()
      if self.peek()[0] != "par" or self.peek()[1] not in ")]": raise Bad
      self.next(); dim = a
      if self.peek()[0] == "unit":  # "(a - b) ft"
        u = self.next()[1]; du, f, _ = UNITS[u]
        if a["d"] == ZERO or not a["u"]: a = {**a, "d": du, "u": True, "si": a["v"] * f, "one": u}
        elif a["d"] != du: raise Bad
      return a
    cur = False
    if k == "cur": cur = True; k, x, *_ = self.next() if self.i < len(self.t) else (None, "")
    if k == "sci":
      m = re.match(rf"({NUM_RE})\D*?(?:10\s*\^?\s*|[eE])([-−+]?\d+)", x); p = 10 ** int(m[2].replace("−", "-")); v = val(m[1]) * p; h = half(m[1]) * p
    elif k == "num": v = val(x); h = half(x) if "." in x else 0
    else: raise Bad
    self.nums += 1; d, f, one = ZERO, 1, None
    if cur: d, one = UNITS["USD"][0], "USD"
    if self.peek()[0] == "pct": self.next(); v, h, one = v / 100, h / 100, "%"
    elif self.peek()[0] == "unit":
      one = self.next()[1]; du, f, _ = UNITS[one]; d = tuple(a + b for a, b in zip(d, du))
      if self.peek()[0] in ("sup", "pow"):
        if self.next()[0] == "pow": self.atom()
        d, f = None, 1  # a unit with its own exponent: value only
    elif self.peek()[0] == "word":  # a counted noun ("4 trees"): the dimension is not known
      n = 0
      while self.peek()[0] in ("word", "unit") and n < 3:
        if not re.fullmatch(r"[A-Za-z]{3,}[.]?", self.peek()[1]): raise Bad
        self.next(); n += 1
      d, one = None, None
    if one is None and d is not None: self.plain.append(v)
    return dict(v=v, lo=v - h, hi=v + h, d=d, u=one is not None, si=None if d is None else v * f, one=one)

def equations(s):
  """yields (Expr result, parser, result token info, quoted text) of each 'expression = number' in s"""
  t = tokens(s); masked = MASK(s)
  for e, tk in enumerate(t):
    if tk[0] != "eq": continue
    r = e + 1; cur = False
    if r < len(t) and t[r][0] == "cur": cur = True; r += 1
    if r >= len(t) or t[r][0] not in ("num", "sci"): continue
    c = t[r][1]; unit = None; n = r + 1
    if n < len(t) and t[n][0] in ("unit", "pct"): unit = t[n][1]; n += 1
    nx = t[n] if n < len(t) else (None, "")
    if re.match(r"\s*(to|through|[-–—])\s*[\d$]", s[t[n-1][3]:]): continue  # a range, not a result
    if nx[0] in ("pow", "sup") or nx[0] == "op" and not (nx[1] in "–-" and s[nx[2]-1:nx[2]] == " " and not re.match(r"\s*[\d($]", s[nx[3]:])): continue
    # walk back over the left side
    b = e
    while b > 0 and t[b-1][0] in ("num", "sci", "op", "par", "pct", "cur", "unit", "word", "sup", "pow"): b -= 1
    for a in range(b, e):  # the longest tail that is a whole expression
      if t[a][0] not in ("num", "sci", "cur") and not (t[a][0] == "par" and t[a][1] in "(["): continue
      prev = t[a-1] if a > 0 else (None, "")
      if prev[0] in ("op", "pow", "pct", "num", "sci", "sup", "cur") or prev[0] == "par" and prev[1] in ")]" or re.search(r"[\x00\\{}_^]\s*$", masked[:t[a][2]]): continue
      if prev[0] in ("word", "unit") and (t[a][0] == "par" or not re.fullmatch(r"[A-Za-z]{3,}[.]?|is|of|to|at|or|by|in|as|so|×", prev[1])) and not (prev[1] in ("is", "of", "to", "at", "or", "by", "as", "so") or t[a][0] == "par" and s[t[a][2]-1:t[a][2]] == " " and re.fullmatch(r"[a-z]{3,}", prev[1]) and not re.search(r"(log|ln|sqrt|sin|cos|tan|exp|min|max)", prev[1])): continue  # f(...), or a symbol multiplied by what follows
      if prev[0] == "word" and a > 0 and re.search(r"(log|ln|sqrt|sin|cos|tan|exp|min|max|sum|avg)\w*$", prev[1], re.I): continue
      if re.search(r"[√Σ∑∛<>≤≥±]\s*$", s[:t[a][2]]) : continue
      p = Expr(t[a:e], s)
      try: x = p.parse()
      except (Bad, OverflowError, ZeroDivisionError): continue
      if p.ops: yield x, p, c, unit or ("USD" if cur else None), s[t[a][2]:(t[n-1][3])]
      break

def check_equations(where, s):
  out = []
  for x, p, c, unit, q in equations(s := plain(s)):
    m = re.match(rf"({NUM_RE})\D*?(?:10\s*\^?\s*|[eE])([-−+]?\d+)$", c)
    k = 10 ** int(m[2].replace("−", "-")) if m else 1
    r = val(m[1] if m else c) * k; h = half(m[1] if m else c) * k * 1.02
    if not m and "." not in c: h = .999  # a whole number may be rounded up or down
    def ok(f=1.0):
      a, b = sorted((x["lo"] * f, x["hi"] * f)); tol = max(h, .005 * abs(r))  # 0.5 % for intermediate rounding
      return a - tol <= r <= b + tol
    fs = CONV + [1 / f for f in CONV]
    good = ok() or any(ok(f) for f in fs) or abs(abs(x["v"]) - r) <= max(h, .005 * r)
    if not good and unit in UNITS and x["si"] is not None: good = abs(x["si"] / UNITS[unit][1] - r) <= max(h, .01 * r)
    if not good:
      shown = x["v"] * (100 if unit == "%" else 1)
      if r and .5 < shown / r < 2 or p.ops == 1 or unit: out.append(V("arithmetic", where, q, f"left side is {shown:.6g}, stated {r:g}"))
      continue
    # 5: dimensions, only when they are all known
    if p.dimbad: out.append(V("dimensions", where, q, "adds or subtracts unlike units")); continue
    if unit in UNITS and x["d"] is not None and any(x["d"]) and all(abs(v) <= 3 and v not in (1, 2, 3) for v in p.plain):
      if x["d"] != UNITS[unit][0]: out.append(V("dimensions", where, q, f"left side does not reduce to {unit}"))
  return out

# ---------------------------------------------------------------- tables
NUMCELL = re.compile(rf"^[~≈]?\s*(?P<s>[-−(]?)\s*(?P<c>\$?)\s*(?P<n>{NUM_RE})\)?\s*(?P<u>%|{UNIT_RE})?\s*$")
def cell(c):
  m = NUMCELL.match(c)
  if not m: return None
  return (-1 if m["s"] else 1) * val(m["n"]), m["u"] or ("USD" if m["c"] else None), m["n"]
def split_unit(h):
  """header -> (name, unit or None)"""
  m = re.search(rf"[(\[,]\s*(\$|%|{UNIT_RE})[^)\]]*[)\]]?\s*$", h)
  if m: return h[:m.start()].strip(), "USD" if m[1] == "$" else m[1]
  w = h.split("_")
  for n in (3, 2, 1):
    if len(w) > n and "_".join(w[-n:]).lower() in KEYS: return "_".join(w[:-n]), KEYS["_".join(w[-n:]).lower()]
  if len(w) > 1 and w[-1].lower() in ("pct", "percent"): return "_".join(w[:-1]), "%"
  m = re.search(rf"\s({UNIT_RE})$", h)
  if m and len(m[1]) > 1: return h[:m.start()], m[1]
  return h, None
norm = lambda s: " ".join(re.sub(r"[^a-z0-9.]+", " ", re.sub(r"\([^)]*\)", " ", s.lower())).split())
TOTAL = re.compile(r"^\W*(grand\s+|sub-?)?totals?\b|^\W*sum\b", re.I)
NOSUM = re.compile(r"rate|unit|/|per\b|ratio|factor|max|min|avg|average|price|no\.|#|elev|cumul|value|quantity|qty|dcr|year|date|sheet|ref|item|%|pct", re.I)
def adds_up(rows, c):
  """the whole column, or the column without one or two rows (an option or an intermediate total) gives c"""
  v = [y[0] for y in rows]; s = sum(v) - c[0]; tol = max(.001 * abs(c[0]), .51 * 10 ** -(len(c[2].split(".")[1]) if "." in c[2] else 0) + sum(half(y[2]) for y in rows))
  return abs(s) <= tol or any(abs(s - a) <= tol for a in v) or any(abs(s - a - b) <= tol for i, a in enumerate(v) for b in v[:i])
def check_rows(where, rows):
  """quantity x unit cost = total on each row, when the headers say so"""
  out = []; h = [norm(x.replace("_", " ")) for x in rows[0]] if rows else []
  f = lambda rx: [i for i, x in enumerate(h) if re.search(rx, x)]
  q, p, t = f(r"^(qty|quantity|estimated quantity|est qty)$"), f(r"^unit (cost|price|rate)( usd)?$"), f(r"^(total|amount|extension|extended cost|extended|total cost|line total)( usd)?$")
  if len(q) == len(p) == len(t) == 1:
    for i, r in enumerate(rows[1:], 2):
      a, b, c = (cell(r[k]) if k < len(r) else None for k in (q[0], p[0], t[0]))
      if a and b and c and abs(a[0] * b[0] - c[0]) > max(.005 * abs(c[0]), half(c[2]) + half(b[2]) * abs(a[0]), 1): out.append(V("arithmetic", f"{where} row {i}", f"{r[0]} | {r[q[0]]} x {r[p[0]]} = {r[t[0]]}", f"product is {a[0]*b[0]:,.6g}"))
  return out
def check_totals(where, rows):
  """A Total row must be the sum of the rows above it; subtotals may stand in for the rows they cover."""
  out = []
  if len(rows) < 4: return out
  w = max(map(len, rows)); hdr = rows[0]
  for j in range(1, w):
    h = hdr[j] if j < len(hdr) else ""
    if cell(h) or not h or NOSUM.search(h): continue
    st, every, seen_total = [], [], False  # rows not yet covered by a subtotal
    for i, r in enumerate(rows[1:], 2):
      lab = next((c for c in r if c), ""); c = cell(r[j]) if j < len(r) else None
      if not c:
        if j < len(r) and re.search(r"\d", r[j]) and not TOTAL.search(lab): break  # text mixed with numbers
        continue
      hit = None
      for k in range(2, len(st) + 1):
        x = st[-k:]; tol = .51 * 10 ** -(len(c[2].split(".")[1]) if "." in c[2] else 0) + sum(half(y[2]) for y in x)
        if abs(sum(y[0] for y in x) - c[0]) <= max(tol, .001 * abs(c[0])): hit = k
      if hit: st = st[:-hit]
      elif TOTAL.search(lab) and len(st) >= 2 and not re.search(r"incl|plus|\+|excl|net", lab, re.I) and not any(abs(c[0] - y[0]) < 1e-9 for y in st) and not seen_total and not adds_up(every, c):
        out.append(V("arithmetic", f"{where} row {i}", f"{lab} | {h} = {r[j]}", f"rows above add to {sum(y[0] for y in st):,.6g}"))
      if TOTAL.search(lab) or re.search(r"\btotal\b", lab, re.I): seen_total = True
      st.append(c); every.append(c)
  return out

# ---------------------------------------------------------------- labelled quantities
DIMWORD = re.compile(r"\b(length|width|depth|height|thickness|diameter|spacing|span|area|volume|force|load|shear|moment|pressure|stress|flow|velocity|speed|temperature|weight|current(?! \w)|ampacity|voltage|power|cost|elevation|settlement|deflection|drift|strength|capacity|demand|density|duration|head)\b", re.I)
NODIM = re.compile(r"ratio|factor|coefficient|count|number|\bno\b|qty|quantit|class|category|\bid\b|index|case|percent|%|pct|dcr|utili[sz]ation|type|zone|grade|level|edition|year|date|sheet|section|table|item|combination|phase|safety|per unit|p\.?u\.?|normali[sz]ed|sets|exponent|check|status|ok\b|method|group|row\b|margin|fraction|relative|step|priority|note|revision", re.I)
def quantities(name, L, T, K, given):
  """-> [(label, value, unit, decimals text, where, quote, explicit)] for labels that name one thing"""
  Q = []
  add = lambda lab, v, u, n, w, q, h="": Q.append((norm(lab), v, u, n, f"{name}: {w}", q, h))
  for w, s in L:
    for m in re.finditer(rf"(?:^|[;,.(•|]\s*|\s{{2,}})([A-Za-zγφΔσηρΩ][\w ,.'/&()ϕφΔγσ-]{{1,60}}?)\s*(?:=|:)\s*(\$?)\s*([-−]?)(?<![\d.])({NUM_RE})(?![\d:/-])(?![.,]\d)\s*(%|{UNIT_RE})?(?=[\s.,;)]|$)(?!\s*[×x*/+÷^²³])(?!\s*[-−–]\s*\d)", s):
      if m[1].count("(") > m[1].count(")"): continue  # "... a head of 1.295 ft (C = 3.00)": the label is not the phrase
      add(m[1], (-1 if m[3] else 1) * val(m[4]), m[5] or ("USD" if m[2] else None), m[4], w, m[0].strip(" ;,.(•|"), "text" + (s[m.end():m.end()+25]))
  for w, rows in T:
    if len(rows) < 2: continue
    hdr = rows[0]; low = [norm(h) for h in hdr]
    vi = next((i for i, h in enumerate(low) if h in ("value", "values", "design value", "result", "adopted value")), None)
    ui = next((i for i, h in enumerate(low) if h in ("unit", "units", "uom")), None)
    for i, r in enumerate(rows[1:], 2):
      if not r or not r[0]: continue
      for j in range(1, min(len(r), len(hdr))):
        c = cell(r[j])
        if not c or j == ui or not hdr[j]: continue
        if vi == j:
          ni = next((i for i, h in enumerate(low) if h in ("parameter", "quantity", "item", "name", "description", "design parameter", "variable", "property", "key", "symbol")), 0 if vi == 1 else None)
          if ni is None or ni >= len(r) or not re.search(r"[A-Za-z]{2}", r[ni]): continue
          lab, hu = split_unit(r[ni]); _, h2 = split_unit(hdr[j]); hu = hu or h2; full = lab
        else:
          lab, hu = split_unit(hdr[j]); _, h2 = split_unit(r[0]); hu = hu or h2; full = r[0] + " | " + lab
        u = c[1] or hu or (r[ui] if ui is not None and ui < len(r) and r[ui] not in ("", "-", "—") else None)
        if norm(hdr[j]) in given and not u: u = "given"
        if lab: add(full, c[0], u, c[2], f"{w} row {i}", f"{r[0]} | {hdr[j]} = {r[j]}", hdr[j] if vi != j else r[0])
  for p, k, v in K:
    lab, u = split_unit(k)
    if re.search("[A-Za-z]{2}", lab) and "." in p: add(lab, v, u or ("given" if norm(k) in given else None), f"{v:.10g}", p, f"{p} = {v:.10g}", k)
    par = p.split("."); add(" ".join(par[-2:-1] + [lab]) if len(par) > 1 else lab, v, u or ("given" if norm(k) in given else None), f"{v:.10g}", p, f"{p} = {v:.10g}", k)
  return Q

def check_units(Q, unitless_ok=()):
  out = []
  for lab, v, u, n, w, q, h in Q:
    name = lab if h.startswith("text") else norm(h)
    if u is None and v != 0 and DIMWORD.search(name.replace("_", " ")) and not NODIM.search(name + " " + lab) and not re.match(r"text\s*(?:[A-Za-z°$≈=]|to\b)", h) and not re.search("margin|ratio|fraction|%|percent", w, re.I) and not re.match(r"text\W*(tree|lot|unit|panel|each|space)", h, re.I): out.append(V("no_unit", w, q, "a dimensional quantity with no unit in the value, label, header or unit column"))
  return out

PROSE = re.compile(rf"\b((?:[a-z]+ )?(?:length|width|depth|height|thickness|diameter|spacing|area|volume|force|load|pressure|stress|flow|velocity|temperature|weight|voltage|freeboard|head))\s+(?:of|is|was|equals|=)\s+({NUM_RE})(?![\d.,]*\d)(?P<next>.{{0,14}})", re.I)
def check_prose_units(where, s):
  """'a head of 0.7 above the crest': a dimensional word, a number, and no unit after it"""
  out = []
  for m in PROSE.finditer(s):
    nx = m["next"]
    if NODIM.search(m[1]) or not re.match(r"\s*(?:[.;,)]\s|[.;,)]?$|(?:and|above|below|at|for|in the|from|over|with|is|which)\b)", nx) or re.match(rf"\s*(?:and|,)\s*{NUM_RE}", nx): continue
    out.append(V("no_unit", where, s[max(0, m.start()-20):m.end()], "a dimensional quantity in a sentence with no unit after the number"))
  return out
def check_bare(byfile):
  """a label that carries a unit in one place of the deliverable and none in another"""
  out, d = [], {}
  for Q in byfile.values():
    for q in Q:
      if q[2] in UNITS: d.setdefault(q[0], q)
  for Q in byfile.values():
    for q in Q:
      a = d.get(q[0])
      if a and q[2] is None and q[1] and not NODIM.search(q[0]) and len(q[0]) > 1 and not re.match(r"text\s*(?:[A-Za-z°$≈=]|to\b)", q[6]) and abs(q[1] - a[1]) <= .02 * abs(a[1]): out.append(V("no_unit", q[4], q[5], f"given with a unit elsewhere ({a[5]})"))
  return out
def same(a, b):
  """do two quantities agree, after conversion and allowing for rounding?"""
  f = lambda q: UNITS[q[2]][1] if q[2] in UNITS else .01 if q[2] == "%" else 1
  x, y = a[1] * f(a), b[1] * f(b)
  return abs(x - y) <= half(a[3]) * f(a) * 1.02 + half(b[3]) * f(b) * 1.02 + .01 * max(abs(x), abs(y))
def siblings(a, b):
  """CT_CALC_CUP.xlsx and CT_CALC_LAB.xlsx describe different things, not the same one twice"""
  x, y = (re.split(r"[\W_]+", n.lower()) for n in (a, b))
  return len(x) == len(y) > 2 and x[-1] == y[-1] and sum(p != q for p, q in zip(x, y)) == 1
def check_cross(byfile):
  out, seen = [], {}
  for name, Q in byfile.items():
    d = {}
    for q in Q:
      q = (*q[:2], None if q[2] == "given" else q[2], *q[3:])
      if len(q[0]) > 1: d.setdefault(q[0], []).append(q)
    for lab, qs in d.items():
      if all(same(qs[0], q) for q in qs[1:] if q[2] == qs[0][2]) and len({q[2] for q in qs}) == 1: seen.setdefault(lab, {})[name] = qs[0]  # one clear value in this file
  for lab, fs in seen.items():
    if len(fs) < 2 or not re.search(r"[a-z]{2}|[a-z]\d", lab.replace(" ", "")): continue
    (na, a), *rest = fs.items()
    for nb, b in rest:
      if siblings(na, nb): continue
      da, db = (UNITS.get(x[2], (None,))[0] for x in (a, b))
      if a[2] != b[2] and (da is None or da != db): continue  # not the same kind of quantity
      if "%" in (a[2], b[2]) and (same((0, a[1] * 100, *a[2:]), b) or same(a, (0, b[1] * 100, *b[2:]))): continue  # 9.5 % and 0.095
      if not same(a, b): out.append(V("cross_file", f"{a[4]} / {b[4]}", f"{a[5]}  <>  {b[5]}", "the two files give different values")); break
  return out
def check_mixed(byfile):
  out, d = [], {}
  for Q in byfile.values():
    for q in Q:
      if q[2] in UNITS and UNITS[q[2]][2] != "any" and q[2] not in ABS_TEMP: d.setdefault(q[0], []).append(q)
  for lab, qs in d.items():
    for b in qs[1:]:
      a = qs[0]
      if UNITS[a[2]][0] == UNITS[b[2]][0] and UNITS[a[2]][2] != UNITS[b[2]][2] and not same(a, b):
        out.append(V("mixed_units", f"{a[4]} / {b[4]}", f"{a[5]}  <>  {b[5]}", f"{a[2]} in one place, {b[2]} in another, and they do not convert")); break
  return out

# ---------------------------------------------------------------- 6: bounds
SIGNED = r"elev|chang|differ|offset|coord|station|deviat|error|margin|net|moment|shear|force|load|reaction|settle|deflect|drift|ecc|deliver|saving|delta|variance|cost|adjust|credit|below|above|grade|datum|depth to|location|\bx\b|\by\b|\bz\b|displacement|head|slack|lead|correction|shift|reserve|balance|remaining|surplus|shortfall|deficit|clear|uplift|pressure|stress|excess|gap"
L_, P_ = UNITS["ft"][0], UNITS["psi"][0]; VEL = UNITS["ft/s"][0]; GAM = UNITS["pcf"][0]
psi, pcf, fps = UNITS["psi"][1], UNITS["pcf"][1], UNITS["ft/s"][1]
BOUNDS = [  # label must match, label must not match, dimension, low, high (SI), basis
  (r"length|width|height|thickness|diameter|spacing|span|perimeter", SIGNED, L_, 0, None, "a length is not negative (geometry)"),
  (r"area", SIGNED, UNITS["sf"][0], 0, None, "an area is not negative (geometry)"),
  (r"volume|storage", SIGNED, UNITS["cf"][0], 0, None, "a volume is not negative (geometry)"),
  (r"f'?c\b|concrete (compressive )?strength|compressive strength of concrete", r"grout|mortar|masonry|ratio|allow|stress", P_, 2000 * psi, 20000 * psi, "structural concrete f'c: 2,500 psi is the ACI 318 minimum; above about 20,000 psi is ultra-high-performance concrete"),
  (r"\bfy\b|yield strength", r"ratio|allow|strand|tendon|prestress|bolt|anchor|rod", P_, 30000 * psi, 120000 * psi, "structural steel Fy 33-100 ksi and reinforcing bar 40-100 ksi (ASTM grades)"),
  (r"modulus of elasticity of steel|\bes\b|steel modulus", r"soil|secant", P_, 27e6 * psi, 31e6 * psi, "steel E is about 29,000 ksi (any steel handbook)"),
  (r"(pipe|water|flush\w*|line|main|header|lateral) velocity", r"wind|shear wave|spill|channel|sound|air|limit|max|erosion", VEL, .3 * fps, 25 * fps, "water in pipes runs at about 2-15 ft/s; 25 ft/s is beyond erosion limits (piping handbooks)"),
  (r"(unit weight|dry density|wet density|moist density|max\w* density)", r"buoyant|submerged|effective|water|gas|air|foam|light|steel", GAM, 50 * pcf, 175 * pcf, "soil, aggregate and concrete weigh about 70-165 pcf (soil mechanics handbooks)"),
  (r"wind speed", r"", VEL, 0, 300 * .44704, "design wind speeds are below 300 mph (ASCE 7 maps reach about 200)"),
]
PLAINB = [
  (r"^(.* )?(power factor|pf)$", 0, 1, "power factor lies between 0 and 1 (definition)"),
  (r"poisson", 0, .5, "Poisson's ratio of ordinary materials is 0 to 0.5 (elasticity)"),
  (r"porosity|degree of saturation", 0, 100, "a volume fraction (definition)"),
  (r"relative humidity", 0, 100, "relative humidity is 0-100 % (definition)"),
  (r"(motor|pump|fan|inverter|transformer) efficiency", 0, 100, "efficiency cannot exceed 100 % (energy conservation)"),
  (r"(percent|relative) compaction", 60, 115, "field compaction runs about 80-105 % of the laboratory maximum (soil testing practice)"),
  (r"friction angle", 0, 50, "soil friction angles are 0-50 degrees (soil mechanics handbooks)"),
]
def check_bounds(Q):
  out = []
  for lab, v, u, n, w, q, h in Q:
    if u in ABS_TEMP and not re.search(r"chang|differ|rise|drop|delta|approach|range|toler|margin", lab) and v < -ABS_TEMP[u]: out.append(V("bounds", w, q, "below absolute zero (thermodynamics)"))
    if u in UNITS:
      x = v * UNITS[u][1]
      for a, b, d, lo, hi, why in BOUNDS:
        if UNITS[u][0] == d and re.search(a, lab) and not (b and re.search(b, lab)) and (x < lo or hi is not None and x > hi): out.append(V("bounds", w, q, why)); break
    elif u in (None, "%", "given"):
      for a, lo, hi, why in PLAINB:
        if re.search(a, lab) and not lo <= v <= hi: out.append(V("bounds", w, q, why)); break
  return out

# ---------------------------------------------------------------- all together
def lint(files, given=()):
  """files: {name: path}; given: normalised headers and keys the task supplied -> (violations, counts)"""
  out, by, n_eq, n_num, bad = [], {}, 0, 0, []
  for name, p in files.items():
    try: L, T, K = read(p)
    except Exception as e: bad.append(f"{name}: {type(e).__name__}"); continue
    texts = L + [(f"{w} row {i+1}", c) for w, rows in T for i, r in enumerate(rows) for c in r if "=" in c or "≈" in c]
    for w, s in texts:
      n_eq += sum(1 for _ in equations(plain(s))); out += check_equations(f"{name}: {w}", s)
    for w, rows in T: out += check_totals(f"{name}: {w}", rows) + check_rows(f"{name}: {w}", rows)
    by[name] = quantities(name, L, T, K, given); n_num += len(by[name])
    out += check_units(by[name]) + check_bounds(by[name])
    for w, s in L + [(f"{w} row {i+1}", c) for w, rows in T for i, r in enumerate(rows) for c in r if len(c) > 25]: out += check_prose_units(f"{name}: {w}", s)
  out += check_cross(by) + check_mixed(by) + check_bare(by)
  seen, uniq = set(), []
  for v in out:
    k = (v["check"], v["quote"])
    if k not in seen: seen.add(k); uniq.append(v)
  return uniq, {"equations": n_eq, "quantities": n_num, "unread": bad}

if __name__ == "__main__":
  fs = {}
  for a in sys.argv[1:]:
    for d, _, ns in (os.walk(a) if os.path.isdir(a) else [(os.path.dirname(a), 0, [os.path.basename(a)])]):
      for n in ns: fs[os.path.relpath(os.path.join(d, n), a) if os.path.isdir(a) else n] = os.path.join(d, n)
  res, c = lint(fs)
  for v in res: print(f"[{v['check']}] {v['where']}: {v['quote']}  -- {v['why']}")
  print(f"{len(res)} violations; {c}"); sys.exit(bool(res))
