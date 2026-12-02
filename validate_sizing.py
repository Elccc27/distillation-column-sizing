"""Independent Python cross-check of distillation_column_sizing.xlsx.

Reads the inputs straight from the workbook's Inputs sheet, recomputes the
full sieve-tray sizing for both columns (LPC and HPC, top and bottom
sections) from first principles in Python, recalculates the workbook with
LibreOffice, and compares:
  (a) each Excel value against the Python reference (tolerance 2% relative,
      0.5 percentage points absolute on flooding %);
  (b) each Excel PASS/FAIL flag against the Python verdict;
  (c) the Results sheet headline values against the Python reference.
The report comparisons (condenser duty vs report Table 5, report diameters)
are printed as information: the condenser check is a genuine validation of
the flow basis (5% tolerance), the reboiler and report-diameter comparisons
are documented disagreements, not failures (see README).

Report source: CENG 124B final report, Group B07, SPR 2026 — Table 4 (Zone 4
mass balance, p.11), Table 5 (Unit Operations Summary, p.12), Sizing and
Materials (p.18).

Usage:  python3 validate_sizing.py [path/to/distillation_column_sizing.xlsx]
"""
import math
import os
import subprocess
import sys
import tempfile

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    HERE, "distillation_column_sizing.xlsx")

# ------------------------------------------------------------------ inputs
wb_in = openpyxl.load_workbook(XLSX, data_only=True)
inp = wb_in["Inputs"]
B = lambda row: inp.cell(row=row, column=2).value

# LPC column data
N_L, FS_L, P_L, RR_L, FL_L, TS_L = B(4), B(5), B(6), B(7), B(8), B(9)
F_H2O, F_IPA, F_C3H6, F_C3H8 = B(11), B(12), B(13), B(14)
TF_L, TFS_L, CP_L, LAMF_L = B(16), B(17), B(18), B(19)
B_H2O, B_IPA_L = B(21), B(22)
TB_L = B(24)
# HPC column data
N_H, FS_H, P_H, RR_H, FL_H, TS_H = B(32), B(33), B(34), B(35), B(36), B(37)
TF_H, TFS_H, CP_H, LAMF_H = B(40), B(41), B(42), B(43)
PB_IPA, PB_H2O, PB_C3H6, PB_C3H8 = B(45), B(46), B(47), B(48)
TB_H = B(50)
# properties: (T, MW, rho_L, sigma, lambda) per section
PROP = {
    "LPC_T": (B(58), B(59), B(60), B(61), B(62)),
    "LPC_B": (B(63), B(64), B(65), B(66), B(67)),
    "HPC_T": (B(68), B(69), B(70), B(71), B(72)),
    "HPC_B": (B(73), B(74), B(75), B(76), B(77)),
}
# tray design
HW, DH, AHFR, CO, FDC = B(79), B(80), B(81), B(82), B(83)
PASS_L, PASS_H = B(84), B(85)
HAP, TOPD, SUMP, TD, G = B(86), B(87), B(88), B(89), B(90)
# report values
REP_D_L, REP_H_L, REP_D_H, REP_H_H = B(92), B(93), B(94), B(95)
REP_QC_L, REP_QR_L = B(96), B(97)
REP_QC_H, REP_QR_H = B(98), B(99)
BR_QR_L, BR_QR_H = B(103), B(104)

# ------------------------------------------------------- Python reference
# flows (kmol/h), recomputed from the component inputs
F_L = F_H2O + F_IPA + F_C3H6 + F_C3H8
B_L = B_H2O + B_IPA_L
D_L = F_L - B_L
D_H2O, D_IPA = F_H2O - B_H2O, F_IPA - B_IPA_L
D_C3H6, D_C3H8 = F_C3H6, F_C3H8
F_H = D_L
B_H = PB_IPA + PB_H2O + PB_C3H6 + PB_C3H8
D_H = F_H - B_H


def size_column(name, N, FS, P, RR, FL, TS, F, D, Btm, TF, TFS, CP, LAMF,
                prop_T, prop_B, passes):
    """Size one column; returns dict of top/bottom section values."""
    q = 1 + CP * (TFS - TF) / LAMF
    out = {"q": q, "F": F, "D": D, "B": Btm}
    V_top = D * (RR + 1)
    L_top = RR * D
    V_bot = V_top + (q - 1) * F
    L_bot = L_top + q * F
    res = {}
    for sec, (V, L, prop) in (("T", (V_top, L_top, prop_T)),
                              ("B", (V_bot, L_bot, prop_B))):
        T, MW, rho_L, sig, lam = prop
        Vmass = V * MW / 3600
        Lmass = L * MW / 3600
        rho_V = P * 1e5 * MW / (8314 * (T + 273.15))
        Vvol = Vmass / rho_V
        Lvol = Lmass / rho_L
        FLV = (Lmass / passes) / Vmass * math.sqrt(rho_V / rho_L)
        CSBf = 0.0105 + 8.127e-4 * (TS * 1000) ** 0.755 * math.exp(-1.463 * FLV ** 0.842)
        Unf = CSBf * (sig / 20) ** 0.2 * math.sqrt((rho_L - rho_V) / rho_V)
        Udes = FL / 100 * Unf
        An = Vvol / Udes
        At = An / (1 - passes * FDC)
        Dreq = math.sqrt(4 * At / math.pi)
        res[sec] = dict(V=V, L=L, T=T, MW=MW, Vmass=Vmass, Lmass=Lmass,
                        Vvol=Vvol, Lvol=Lvol, rho_L=rho_L, rho_V=rho_V,
                        sig=sig, lam=lam, FLV=FLV, CSBf=CSBf, Unf=Unf,
                        Udes=Udes, An=An, At=At, Dreq=Dreq)
    Dch = math.ceil(max(res["T"]["Dreq"], res["B"]["Dreq"]) * 10) / 10
    AtD = math.pi * Dch ** 2 / 4
    AnD = AtD * (1 - passes * FDC)
    AaD = AtD * (1 - (passes + 1) * FDC)
    lw = 0.77 * Dch
    Ah = AHFR * AaD
    Nh = Ah / (math.pi * (DH / 1000) ** 2 / 4)
    Ada = lw * (HAP / 1000)
    hblim = 0.5 * (TS * 1000 + HW)
    for sec in ("T", "B"):
        r = res[sec]
        r["Dch"] = Dch
        r["AtD"] = AtD
        r["AnD"] = AnD
        r["AaD"] = AaD
        r["u"] = r["Vvol"] / AnD
        r["flood"] = r["u"] / r["Unf"] * 100
        r["lw"] = lw
        r["Ah"] = Ah
        r["Nh"] = Nh
        r["uh"] = r["Vvol"] / Ah
        r["how"] = 750 * ((r["Lmass"] / passes) / (r["rho_L"] * lw)) ** (2 / 3)
        r["hclear"] = HW + r["how"]
        r["K2"] = 30 + 0.8 * max(0, min(1, (r["hclear"] - 49) / 38.25))
        r["Umin"] = (r["K2"] - 0.9 * (25.4 - DH)) / math.sqrt(r["rho_V"])
        r["uh_td"] = TD * r["uh"]
        r["weep"] = "PASS" if r["uh_td"] > r["Umin"] else "FAIL"
        phi = r["flood"] / 100
        r["psi"] = math.exp(-3.2108 - 8.9049 * phi + 11.6291 * phi ** 2)
        r["entr"] = "PASS" if r["psi"] <= 0.1 else "FAIL"
        r["hd"] = 51 * (r["uh"] / CO) ** 2 * (r["rho_V"] / r["rho_L"])
        r["hr"] = 12500 / r["rho_L"]
        r["ht"] = r["hd"] + r["hclear"] + r["hr"]
        r["dpt"] = r["ht"] / 1000 * r["rho_L"] * G / 1000
        r["Nt"] = FS - 1 if sec == "T" else N - FS + 1
        r["dps"] = r["dpt"] * r["Nt"]
        r["Ada"] = Ada
        r["huw"] = 166 * ((r["Lmass"] / passes) / (r["rho_L"] * Ada)) ** 2
        r["hb"] = HW + r["how"] + r["ht"] + r["huw"]
        r["hblim"] = hblim
        r["dc"] = "PASS" if r["hb"] < hblim else "FAIL"
        r["tres"] = (passes * FDC * AtD) * (r["hb"] / 1000) / r["Lvol"]
        r["res"] = "PASS" if r["tres"] >= 3 else "FAIL"
    out["sec"] = res
    out["Dch"] = Dch
    out["stack"] = (N - 1) * TS
    out["totalH"] = out["stack"] + TOPD + SUMP
    out["Qcond"] = V_top * prop_T[4] / 3.6
    out["Qreb"] = V_bot * prop_B[4] / 3.6
    out["dPtot"] = res["T"]["dps"] + res["B"]["dps"]
    out["Pbot"] = P + out["dPtot"] / 100
    out["rep_flood_T"] = (res["T"]["Vvol"] /
                          (math.pi * (REP_D_L if name == "LPC" else REP_D_H) ** 2 / 4 *
                           (1 - passes * FDC))) / res["T"]["Unf"] * 100
    out["rep_flood_B"] = (res["B"]["Vvol"] /
                          (math.pi * (REP_D_L if name == "LPC" else REP_D_H) ** 2 / 4 *
                           (1 - passes * FDC))) / res["B"]["Unf"] * 100
    return out


PY = {
    "LPC": size_column("LPC", N_L, FS_L, P_L, RR_L, FL_L, TS_L, F_L, D_L, B_L,
                       TF_L, TFS_L, CP_L, LAMF_L, PROP["LPC_T"], PROP["LPC_B"], PASS_L),
    "HPC": size_column("HPC", N_H, FS_H, P_H, RR_H, FL_H, TS_H, F_H, D_H, B_H,
                       TF_H, TFS_H, CP_H, LAMF_H, PROP["HPC_T"], PROP["HPC_B"], PASS_H),
}

# ------------------------------------------- recalculate workbook (LibreOffice)
tmpdir = tempfile.mkdtemp(prefix="sizing_recalc_")
profile = os.path.join(tmpdir, "lo_profile")
cmd = ["soffice", "--headless", "--norestore",
       "-env:UserInstallation=file://" + profile,
       "--convert-to", "xlsx", "--outdir", tmpdir, XLSX]
r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
recalc = os.path.join(tmpdir, os.path.basename(XLSX))
if r.returncode != 0 or not os.path.exists(recalc):
    print("ERROR: LibreOffice recalculation failed")
    print(r.stdout)
    print(r.stderr)
    sys.exit(1)

wb_xl = openpyxl.load_workbook(recalc, data_only=True)
calc = wb_xl["Calculations"]
res = wb_xl["Results"]
inp_xl = wb_xl["Inputs"]

# ------------------------------------------------------------------- compare
REL = 0.02        # 2% relative
ABS_FLOOD = 0.5   # 0.5 percentage points on flooding %
npass = nfail = 0


def check(label, xl, py, tol=REL, abs_tol=None):
    global npass, nfail
    if xl is None:
        print(f"{label:52s} {'MISSING':>14s} {py:14.6g} {'':>9s}  FAIL (not found)")
        nfail += 1
        return
    if isinstance(xl, str):
        print(f"{label:52s} {xl:>14s} {py:14.6g} {'':>9s}  FAIL (formula error)")
        nfail += 1
        return
    if abs_tol is not None:
        diff = xl - py
        ok = abs(diff) <= abs_tol
        diff_s = f"{diff:+.3f} pp"
    elif py == 0:
        diff = xl - py
        ok = abs(diff) <= 1e-9
        diff_s = f"{diff:.2g}"
    else:
        diff = (xl - py) / py
        ok = abs(diff) <= tol
        diff_s = f"{diff * 100:+.3f}%"
    print(f"{label:52s} {xl:14.6g} {py:14.6g} {diff_s:>9s}  {'PASS' if ok else 'FAIL'}")
    if ok:
        npass += 1
    else:
        nfail += 1


def check_flag(label, xl, py):
    global npass, nfail
    ok = xl == py
    print(f"{label:52s} {str(xl):>14s} {str(py):>14s} {'':>9s}  {'PASS' if ok else 'FAIL'}")
    if ok:
        npass += 1
    else:
        nfail += 1


def info(label, xl, py):
    if xl is None or isinstance(xl, str) or py == 0:
        print(f"{label:52s} {str(xl):>14s} {py:14.6g} {'':>9s}  (info)")
        return
    print(f"{label:52s} {xl:14.6g} {py:14.6g} {(xl - py) / py * 100:+9.1f}%  (info)")


# offsets inside a Calculations block (see build script)
OFF = {"V": 0, "L": 1, "F": 2, "q": 3, "D": 4, "B": 5, "T": 6, "MW": 7,
       "Vmass": 8, "Lmass": 9, "Vvol": 10, "Lvol": 11, "rho_L": 12, "rho_V": 13,
       "sig": 14, "lam": 15, "FLV": 16, "CSBf": 17, "Unf": 18, "Udes": 19,
       "An": 20, "At": 21, "Dreq": 22, "Dch": 23, "AtD": 24, "AnD": 25,
       "AaD": 26, "u": 27, "flood": 28, "lw": 29, "Ah": 30, "Nh": 31,
       "uh": 32, "how": 33, "hclear": 34, "K2": 35, "Umin": 36, "uh_td": 37,
       "weep": 38, "psi": 39, "entr": 40, "hd": 41, "hr": 42, "ht": 43,
       "dpt": 44, "Nt": 45, "dps": 46, "Ada": 47, "huw": 48, "hb": 49,
       "hblim": 50, "dc": 51, "tres": 52, "res": 53, "stack": 54, "totalH": 55,
       "Qcond": 56, "QcondRep": 57, "Qreb": 58, "QrebRep": 59, "QrebBrief": 60,
       "dPtot": 61, "Pbot": 62}
START = {"LPC": 5, "HPC": 71}
COL = {"T": 3, "B": 4}


def cell(col_name, sec, key):
    return calc.cell(row=START[col_name] + OFF[key], column=COL[sec]).value


print("=== Inputs: live totals vs Python (from component inputs) ===")
print(f"{'Quantity':52s} {'Excel':>14s} {'Python':>14s} {'diff':>9s}  result")
check("LPC feed total F", inp_xl["B15"].value, F_L)
check("LPC bottoms total B", inp_xl["B23"].value, B_L)
check("LPC distillate total D", inp_xl["B26"].value, D_L)
check("LPC distillate water", inp_xl["B27"].value, D_H2O)
check("LPC distillate IPA", inp_xl["B28"].value, D_IPA)
check("HPC feed total F", inp_xl["B39"].value, F_H)
check("HPC bottoms total B", inp_xl["B49"].value, B_H)
check("HPC distillate total D", inp_xl["B52"].value, D_H)
check("HPC distillate IPA (report imbalance)", inp_xl["B53"].value, D_IPA - PB_IPA)
check("HPC distillate propylene", inp_xl["B55"].value, D_C3H6 - PB_C3H6)

for name in ("LPC", "HPC"):
    py = PY[name]
    print(f"=== {name}: section values, Excel vs Python ===")
    for sec in ("T", "B"):
        s = py["sec"][sec]
        tag = "top" if sec == "T" else "bottom"
        check(f"{name} {tag} vapor flow V", cell(name, sec, "V"), s["V"])
        check(f"{name} {tag} liquid flow L", cell(name, sec, "L"), s["L"])
        check(f"{name} {tag} vapor mass flow", cell(name, sec, "Vmass"), s["Vmass"])
        check(f"{name} {tag} liquid mass flow", cell(name, sec, "Lmass"), s["Lmass"])
        check(f"{name} {tag} vapor volume flow", cell(name, sec, "Vvol"), s["Vvol"])
        check(f"{name} {tag} liquid volume flow", cell(name, sec, "Lvol"), s["Lvol"])
        check(f"{name} {tag} vapor density", cell(name, sec, "rho_V"), s["rho_V"])
        check(f"{name} {tag} flow parameter F_LV", cell(name, sec, "FLV"), s["FLV"])
        check(f"{name} {tag} capacity factor C_SBf", cell(name, sec, "CSBf"), s["CSBf"])
        check(f"{name} {tag} flooding velocity", cell(name, sec, "Unf"), s["Unf"])
        check(f"{name} {tag} design velocity", cell(name, sec, "Udes"), s["Udes"])
        check(f"{name} {tag} required net area", cell(name, sec, "An"), s["An"])
        check(f"{name} {tag} required total area", cell(name, sec, "At"), s["At"])
        check(f"{name} {tag} required diameter", cell(name, sec, "Dreq"), s["Dreq"])
        check(f"{name} {tag} velocity at chosen D", cell(name, sec, "u"), s["u"])
        check(f"{name} {tag} % of flood", cell(name, sec, "flood"), s["flood"],
              abs_tol=ABS_FLOOD)
        check(f"{name} {tag} hole velocity", cell(name, sec, "uh"), s["uh"])
        check(f"{name} {tag} crest h_ow", cell(name, sec, "how"), s["how"])
        check(f"{name} {tag} clear liquid depth", cell(name, sec, "hclear"), s["hclear"])
        check(f"{name} {tag} weep constant K2", cell(name, sec, "K2"), s["K2"])
        check(f"{name} {tag} weep velocity", cell(name, sec, "Umin"), s["Umin"])
        check(f"{name} {tag} hole velocity at turndown", cell(name, sec, "uh_td"), s["uh_td"])
        check(f"{name} {tag} entrainment psi", cell(name, sec, "psi"), s["psi"])
        check(f"{name} {tag} dry tray drop h_d", cell(name, sec, "hd"), s["hd"])
        check(f"{name} {tag} residual head h_r", cell(name, sec, "hr"), s["hr"])
        check(f"{name} {tag} total tray drop h_t", cell(name, sec, "ht"), s["ht"])
        check(f"{name} {tag} tray drop per tray", cell(name, sec, "dpt"), s["dpt"])
        check(f"{name} {tag} trays in section", cell(name, sec, "Nt"), s["Nt"])
        check(f"{name} {tag} section pressure drop", cell(name, sec, "dps"), s["dps"])
        check(f"{name} {tag} head loss under apron", cell(name, sec, "huw"), s["huw"])
        check(f"{name} {tag} downcomer backup h_b", cell(name, sec, "hb"), s["hb"])
        check(f"{name} {tag} downcomer residence time", cell(name, sec, "tres"), s["tres"])
        check_flag(f"{name} {tag} weeping check", cell(name, sec, "weep"), s["weep"])
        check_flag(f"{name} {tag} entrainment check", cell(name, sec, "entr"), s["entr"])
        check_flag(f"{name} {tag} downcomer check", cell(name, sec, "dc"), s["dc"])
        check_flag(f"{name} {tag} residence check", cell(name, sec, "res"), s["res"])
    print(f"=== {name}: column-level values ===")
    st = START[name]
    check(f"{name} feed thermal condition q", cell(name, "T", "q"), py["q"])
    check(f"{name} chosen diameter", calc.cell(row=st + OFF["Dch"], column=3).value, py["Dch"])
    check(f"{name} total area at chosen D", cell(name, "T", "AtD"), py["sec"]["T"]["AtD"])
    check(f"{name} net area at chosen D", cell(name, "T", "AnD"), py["sec"]["T"]["AnD"])
    check(f"{name} active area at chosen D", cell(name, "T", "AaD"), py["sec"]["T"]["AaD"])
    check(f"{name} weir length per pass", cell(name, "T", "lw"), py["sec"]["T"]["lw"])
    check(f"{name} hole area", cell(name, "T", "Ah"), py["sec"]["T"]["Ah"])
    check(f"{name} number of holes", cell(name, "T", "Nh"), py["sec"]["T"]["Nh"])
    check(f"{name} downcomer clearance area", cell(name, "T", "Ada"), py["sec"]["T"]["Ada"])
    check(f"{name} backup limit", cell(name, "T", "hblim"), py["sec"]["T"]["hblim"])
    check(f"{name} tray-stack height", calc.cell(row=st + OFF["stack"], column=3).value,
          py["stack"])
    check(f"{name} total column height", calc.cell(row=st + OFF["totalH"], column=3).value,
          py["totalH"])
    check(f"{name} condenser duty", calc.cell(row=st + OFF["Qcond"], column=3).value,
          py["Qcond"])
    check(f"{name} reboiler duty", calc.cell(row=st + OFF["Qreb"], column=3).value,
          py["Qreb"])
    check(f"{name} total pressure drop", calc.cell(row=st + OFF["dPtot"], column=3).value,
          py["dPtot"])
    check(f"{name} bottom pressure", calc.cell(row=st + OFF["Pbot"], column=3).value,
          py["Pbot"])

print("=== Results sheet vs Python ===")
RES_ROW = {"D": 4, "GOV": 5, "DREQ_T": 6, "DREQ_B": 7, "FL_T": 8, "FL_B": 9,
           "N": 10, "TS": 11, "STACK": 12, "H": 13, "H_REP": 14, "WEEP_T": 15,
           "WEEP_B": 16, "PSI_T": 17, "PSI_B": 18, "HT_T": 19, "HT_B": 20,
           "DP": 21, "PB": 22, "HB_T": 23, "HB_B": 24, "DC_T": 25, "DC_B": 26,
           "TR_T": 27, "TR_B": 28, "QC": 29, "QC_REP": 30, "QR": 31,
           "QR_REP": 32, "QR_BR": 33, "D_REP": 35, "REP_FL_B": 36, "REP_FL_T": 37}
for name, col in (("LPC", 2), ("HPC", 3)):
    py = PY[name]
    sT, sB = py["sec"]["T"], py["sec"]["B"]
    check(f"Results {name} diameter", res.cell(row=RES_ROW["D"], column=col).value, py["Dch"])
    check(f"Results {name} required diameter top",
          res.cell(row=RES_ROW["DREQ_T"], column=col).value, sT["Dreq"])
    check(f"Results {name} required diameter bottom",
          res.cell(row=RES_ROW["DREQ_B"], column=col).value, sB["Dreq"])
    check(f"Results {name} % flood top",
          res.cell(row=RES_ROW["FL_T"], column=col).value, sT["flood"], abs_tol=ABS_FLOOD)
    check(f"Results {name} % flood bottom",
          res.cell(row=RES_ROW["FL_B"], column=col).value, sB["flood"], abs_tol=ABS_FLOOD)
    check(f"Results {name} total height",
          res.cell(row=RES_ROW["H"], column=col).value, py["totalH"])
    check_flag(f"Results {name} weeping top",
               res.cell(row=RES_ROW["WEEP_T"], column=col).value, sT["weep"])
    check_flag(f"Results {name} weeping bottom",
               res.cell(row=RES_ROW["WEEP_B"], column=col).value, sB["weep"])
    check(f"Results {name} entrainment top",
          res.cell(row=RES_ROW["PSI_T"], column=col).value, sT["psi"])
    check(f"Results {name} entrainment bottom",
          res.cell(row=RES_ROW["PSI_B"], column=col).value, sB["psi"])
    check(f"Results {name} downcomer backup bottom",
          res.cell(row=RES_ROW["HB_B"], column=col).value, sB["hb"])
    check_flag(f"Results {name} downcomer bottom",
               res.cell(row=RES_ROW["DC_B"], column=col).value, sB["dc"])
    check(f"Results {name} residence bottom",
          res.cell(row=RES_ROW["TR_B"], column=col).value, sB["tres"])
    check(f"Results {name} condenser duty",
          res.cell(row=RES_ROW["QC"], column=col).value, py["Qcond"])
    check(f"Results {name} reboiler duty",
          res.cell(row=RES_ROW["QR"], column=col).value, py["Qreb"])
    check(f"Results {name} report diameter implied flood bottom",
          res.cell(row=RES_ROW["REP_FL_B"], column=col).value, py["rep_flood_B"],
          abs_tol=ABS_FLOOD)
    check(f"Results {name} report diameter implied flood top",
          res.cell(row=RES_ROW["REP_FL_T"], column=col).value, py["rep_flood_T"],
          abs_tol=ABS_FLOOD)

print("=== Report comparisons (information: condenser is a check, the rest are")
print("    documented disagreements, see README) ===")
check("LPC condenser duty vs report Table 5",
      calc.cell(row=START["LPC"] + OFF["Qcond"], column=3).value,
      abs(REP_QC_L), tol=0.05)
check("HPC condenser duty vs report Table 5",
      calc.cell(row=START["HPC"] + OFF["Qcond"], column=3).value,
      abs(REP_QC_H), tol=0.05)
info("LPC reboiler duty vs report Table 5",
     calc.cell(row=START["LPC"] + OFF["Qreb"], column=3).value, REP_QR_L)
info("LPC reboiler duty vs brief/resume",
     calc.cell(row=START["LPC"] + OFF["Qreb"], column=3).value, BR_QR_L)
info("HPC reboiler duty vs report Table 5",
     calc.cell(row=START["HPC"] + OFF["Qreb"], column=3).value, REP_QR_H)
info("HPC reboiler duty vs brief/resume",
     calc.cell(row=START["HPC"] + OFF["Qreb"], column=3).value, BR_QR_H)
info("LPC report diameter implied flood, bottom",
     res.cell(row=RES_ROW["REP_FL_B"], column=2).value, PY["LPC"]["rep_flood_B"])
info("HPC report diameter implied flood, bottom",
     res.cell(row=RES_ROW["REP_FL_B"], column=3).value, PY["HPC"]["rep_flood_B"])

print("-" * 100)
for name in ("LPC", "HPC"):
    py = PY[name]
    sT, sB = py["sec"]["T"], py["sec"]["B"]
    print(f"{name}: D = {py['Dch']:.1f} m (req {sT['Dreq']:.2f} / {sB['Dreq']:.2f} m), "
          f"flood {sT['flood']:.1f}% / {sB['flood']:.1f}%, height {py['totalH']:.1f} m, "
          f"Qcond {py['Qcond']:.0f} kW, Qreb {py['Qreb']:.0f} kW, "
          f"weep {sT['weep']}/{sB['weep']}, downcomer {sT['dc']}/{sB['dc']}, "
          f"residence {sT['res']}/{sB['res']}")
print(f"{npass} passed, {nfail} failed")
if nfail == 0:
    print("ALL CHECKS PASSED — Excel and Python agree.")
    sys.exit(0)
sys.exit(1)
