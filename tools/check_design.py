#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Sanity checks for Rev 1.0 tables, pin connections and both standalone viewers."""
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def table(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def data_from_page(filename, marker):
    page = (ROOT / "tools" / filename).read_text(encoding="utf-8")
    return json.JSONDecoder().raw_decode(page.split(marker, 1)[1])[0]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    nets, order, fitted = defaultdict(dict), {}, set()
    for pin in table("hardware/nets.csv"):
        r = pin["Reference"]
        check(pin["Pin"] not in nets[r], "Duplicate pin on " + r)
        nets[r][pin["Pin"]] = pin["Net"]
        if pin["Fitted"] == "yes":
            fitted.add(r)
            order[r] = pin["OrderCode"]
    check((len(nets), len(fitted)) == (238, 194), "Designator count")
    check({f"K{i}" for i in range(1, 38)} | {f"TP{i}" for i in range(1, 8)}
          == set(nets) - fitted, "Do not populate exposed copper pads")
    all_nets = Counter(n for pins in nets.values() for n in pins.values())
    check(all_nets.pop("NC") == 6 and len(all_nets) == 141 and sum(all_nets.values()) == 588,
          "Net and pin counts")
    bom = table("bom/parts.csv")
    check(len(bom) == 58 and Counter(order.values()) == {r["LCSC"]: int(r["Qty"]) for r in bom},
          "BOM does not match the design")
    check(nets["J2"] == {"1": "PEN", "2": "GND"} and set(nets["R8"].values()) == {"VP", "PEN"},
          "Stylus connection")
    check(nets["J3"] == {"1": "OUT", "2": "GND"} and
          nets["J4"] == {"1": "VP", "2": "GND", "3": "VN"}, "Load/supply connectors")
    check(nets["C13"] == {"1": "MID", "2": "PWR"} and
          nets["C14"] == {"1": "MID", "2": "OUT"}, "Output electrolytic polarity")
    smd = [r["Designator"] for r in table("fabrication/placement-smd.csv")]
    other = set("M1 RV1 RV2 C13 C14 J1 J2 J3 J4 J5".split())
    check(len(smd) == 184 and set(smd) == fitted - other, "SMD placement list")

    chart = data_from_page("assembly.html", "const d=")
    chooser = data_from_page("matching.html", "const info=")
    check(set(nets) == set(chart["p"]) and len(chart["k"]) == 37, "Assembly viewer")
    for ref, actual in nets.items():
        rec = chart["p"][ref]
        check(order.get(ref, "") == rec["code"], "Wrong SKU for " + ref)
        check(actual == {p: n or "NC" for p, n in rec["n"].items()}, "Pin mismatch for " + ref)
    component_values = {r: q["v"] * (1000 if q["n"] else 1)
                        for q in chooser["tools"] for r in q["rows"]}
    check(len(component_values) == 63 and len(chooser["tools"]) == 29, "Timing component inventory")

    def switches(ref, control):
        # CD4066B control, and the two analog terminals on the same switch.
        pins = nets[ref]
        check(pins["7"] == "VN" and pins["14"] == "VP", f"Power for {ref}")
        pairs = [frozenset((pins[q], pins[r])) for p, q, r in
                 [("13", "1", "2"), ("5", "3", "4"), ("6", "8", "9"), ("12", "10", "11")]
                 if pins[p] == control]
        check(len(pairs) == 2, f"{ref} does not select a pair via {control}")
        return set(pairs)

    keys = table("hardware/keys.csv")
    check(len(keys) == 37, "Key count")
    for i, (item, card) in enumerate(zip(keys, chart["k"]), 1):
        key, diode, pitch, octave = (item[k] for k in ("Pad", "Diode", "Pitch", "Octave"))
        r_part, c_part = item["R_switch"], item["C_switch"]
        check(key == f"K{i}" and item["Note"] == card["label"] and i == card["i"] and
              abs(float(item["Target_Hz"]) - card["f"]) < 1e-6, "Pitch record for " + key)
        check((diode, r_part, c_part) == (card["gate"], card["ip"], card["ic"]), "Viewer switch " + key)
        check(nets[diode] == {"1": pitch, "2": octave, "3": nets[key]["1"]}, "Diode routing " + key)
        rs, rp, cs, cp = [item[k + "_refs"].split("+") for k in ("Rs", "Rp", "Cs", "Cp")]
        check(card["r"] == rs + rp and card["cs"] == cs and card["cp"] == cp, "Displayed path " + key)
        for parts, field in ((rs, "Rs_ohm"), (rp, "Rp_ohm"), (cs, "Cs_pF"), (cp, "Cp_pF")):
            check(math.isclose(sum(component_values[p] for p in parts), float(item[field])),
                  f"Wrong total for {key} {field}")
        check(nets[rs[0]]["1"] == "X" and nets[rs[0]]["2"] == nets[rs[1]]["1"] and
              nets[rp[0]]["2"] == nets[rp[1]]["1"] and nets[rp[1]]["2"] == "GND",
              "Resistor chain " + key)
        check(switches(r_part, pitch) == {frozenset(("BR", nets[rs[1]]["2"])),
                                          frozenset(("BR", nets[rp[0]]["1"]))}, "R switch " + key)
        sa, sb = nets[cs[0]]["2"], nets[cp[0]]["1"]
        check(all(nets[q] == {"1": "OSC", "2": sa} for q in cs) and
              all(nets[q] == {"1": sb, "2": "GND"} for q in cp), "Capacitor bank " + key)
        check(switches(c_part, octave) == {frozenset(("X", sa)), frozenset(("BR", sb))},
              "C switch " + key)
    for filename in ("hardware/WienKey-37.epro2", "fabrication/WienKey-37-Gerber.zip", "bom/WienKey-37.xlsx"):
        with ZipFile(ROOT / filename) as z:
            check(z.testzip() is None, "Damaged file " + filename)
    print("PASS: 37 key paths, 141 nets, 238 designators, 194 fitted parts, 63 timing components.")
    print("Scope: exported tables and viewers. Run native EDA checks after any board change.")


if __name__ == "__main__":
    main()
