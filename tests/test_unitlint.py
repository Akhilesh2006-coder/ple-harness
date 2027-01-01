"""unitlint: each check catches a planted error and stays quiet on the correct version. Offline."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unitlint as u
def run(**f):
  d = tempfile.mkdtemp(); fs = {}
  for k, t in f.items():
    n = k.replace("_dot_", "."); p = os.path.join(d, n); open(p, "w").write(t); fs[n] = p
  return [v["check"] for v in u.lint(fs)[0]]
GOOD = ["0.95 × 128.4 pcf = 121.98 pcf", "H = 2,859.20 ft − 2,858.50 ft = 0.7000 ft", "Q = 2.65 × 20.0 × (0.7000)^1.5 = 31.04 cfs", "(88.4 / (2.65 × 20.0))^(2/3) = 1.4064 ft",
        "39,200 sq ft x 20 psf = 784 kips", "5 × 168 A × 1.25 = 1,050 A", "1,804.2 A / 0.0575 = 31.38 kA", "17.1607 ft x 100 psf = 1,716.07 plf", "2,560 LF / 30 LF = 86 trees (rounded up)",
        "dated 10/09/2026 = 3 sheets", "S = D + 0.10 × D = 118 min + 11.8 min = 129.8 min", "$2,270 × 81 panels = $183,870", "18.0 × 62.4 = 1,123.2 psf", "12 in × 18 in = 216 sq in", "3,000 psi at 28 days", "power factor = 0.95",
        r"$100 \\times 31 \\times (15.5/28) = 1716.07$ plf", r"$100\\text{ psf} \\times 3\\text{ ft} \\times 29.5 / 28 = 316.1\\text{ plf}$", "Sc = [0.28 × 216 / 1.92]·log10(2,750 / 1,850) = 5.42 in.", "9.2% - 1.0% to 9.2% + 2.0% = 8.2% to 11.2%",
        "Q = 2.63 × 20.00 ft × 0.58566203 ft^(3/2) = 30.8058 cfs".replace("30.8058", "23.5753"), "g = 0.13 p_g + 14 = 22.19", "Weir Crest Elevation = 2,858.50 ft",
        "capacity of 1.8 MW (3.0 MW − 1.2 MW = 1.8 MW).", "a ratio of 60 / 24 = 2.5", "gives [(2,851.00 - 2,850.75) / 0.0025 = 100.00 LF].",
        "There is a head of 0.7 ft above the crest.", "P total = 19,609 lb/ft; P total = 19,609 lb/ft.",
        "31^2 / (2 * 28) = 17.1607 ft", "1.204 × 10^2 × 2 = 240.8 kPa"]
BAD = [("There is a head of 0.7 above the crest.", "no_unit"), ("P total = 19,609 lb/ft; P total = 19,609.", "no_unit"), ("capacity (3.0 MW − 1.2 MW = 1.6 MW).", "arithmetic"), ("a ratio of 60 / 24 = 2.1", "arithmetic"), ("is [(2,851.00 - 2,850.75) / 0.0025 = 120.00 LF].", "arithmetic"), ("0.95 × 128.4 pcf = 131.98 pcf", "arithmetic"), ("2,859.20 ft − 2,858.50 ft = 0.80 ft", "arithmetic"), ("18.0 × 62.4 = 1,323.2 psf", "arithmetic"), ("10.0 ft × 5.0 ft = 50.0 ft", "dimensions"), ("10.5 kips + 2.0 ft = 12.5 kips", "dimensions"),
       ("Wall thickness = -8 in", "bounds"), ("Room temperature = -500 °F", "bounds"), ("Beam length = 24", "no_unit"), ("Power factor = 1.2", "bounds")]
for s in GOOD: assert run(a_dot_md=s) == [], (s, run(a_dot_md=s))
for s, k in BAD: assert k in run(a_dot_md=s), (s, run(a_dot_md=s))
t = "| Item | Weight (kips) |\n|---|---|\n| Roof | 784 |\n| Walls | 1441 |\n| RTU | 45 |\n| Total | %s |\n"
assert run(a_dot_md=t % "2270") == [] and run(a_dot_md=t % "2370") == ["arithmetic"]
t = "| Item | Weight (kips) |\n|---|---|\n| Roof | 784 |\n| RTU | 45 |\n| Roof total | 829 |\n| S | 411.9 |\n| N | 411.9 |\n| Total | 1652.8 |\n"
assert run(a_dot_md=t) == [], run(a_dot_md=t)
assert run(CT_CUP_X_dot_csv="parameter,value,unit\nDesign flow,300,gpm\n", CT_LAB_X_dot_csv="parameter,value,unit\nDesign flow,500,gpm\n") == []
assert run(a_dot_md="Design base shear = 312 kips", b_dot_csv="parameter,value,unit\nDesign base shear,340,kips\n") == ["cross_file"]
assert run(a_dot_md="Design base shear = 312 kips", b_dot_csv="parameter,value,unit\nDesign base shear,1388,kN\n") == []
assert "mixed_units" in run(a_dot_md="Design base shear = 312 kips", b_dot_csv="parameter,value,unit\nDesign base shear,312,kN\n")
c = "item,quantity,unit_cost_usd,total_usd\nDeck,3600,3.62,%s\nPlate,714,2.85,2034.9\nTie,17,2450,41650\nTotal,1,%s,%s\n"
assert run(a_dot_csv=c % ("13032", "56716.9", "56716.9")) == [], run(a_dot_csv=c % ("13032", "56716.9", "56716.9"))
assert run(a_dot_csv=c % ("15032", "58716.9", "58716.9")) == ["arithmetic"] and run(a_dot_csv=c % ("13032", "66716.9", "66716.9")) == ["arithmetic"]
assert run(a_dot_md="JOOH rate (JOOH): 9.5%", b_dot_csv="parameter,value\nJOOH rate,0.095\n") == []
assert run(a_dot_md=r"$39,200\\text{ sq ft} \\times 20\\text{ psf} = 784.0\\text{ kips}$") == []
print("OK unitlint")
