#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Generate a single-contact bench test. No vendor device models are distributed."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "hardware" / "spice" / "matrix.cir.in"


def generate(key: int, repeat: bool = False) -> str:
    if not 1 <= key <= 37:
        raise ValueError("The selected pad must be between K1 and K37.")
    if repeat and key not in (1, 22, 37):
        raise ValueError("Repeat tests were recorded for K1, K22 and K37 only.")
    case = json.loads((HERE / "cases.json").read_text(encoding="ascii"))[key - 1]
    if case["key"] != key:
        raise ValueError("The ordering of cases.json is inconsistent.")
    net = TEMPLATE.read_text(encoding="ascii").strip()
    if repeat:
        net = net.replace("C7 vp 0 47u", "C7 ps 0 47u").replace("C8 vn 0 47u", "C8 ns 0 47u")
        width, period, stop = 0.4, 0.52, 1.059
    else:
        width, period, stop = case["off"] - 0.03, 5.0, case["t"]
    trigger = f"VKEY ctl 0 PULSE(0 5 .03 8u 8u {width:.12g} {period:g})"
    net = net.replace("@@VKEY@@", trigger).replace("@@CONTACT@@", f"SK pen k{key:03d} ctl 0 BUTTON")
    dt = case["dtp"]
    return (
        f"* K{key:02d} {case['label']} | {case['target']:.6f} Hz | WienKey 37\n"
        f"{net}\n"
        "* Required: TL071 (+ - V+ V- OUT), 1N4148_2, 2N3904, 2N3906.\n"
        ".include models.lib\n"
        f".options RELTOL={case['rt']} ABSTOL={case['at']} VNTOL={case['vt']} ITL4=350 TRTOL=7 RSHUNT=1E12\n"
        ".temp 27\n"
        f".tran {dt:.8g} {stop:.8g} 0 {dt:.8g}\n"
        ".end\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", type=int, choices=range(1, 38), metavar="KEY", help="1 ... 37")
    parser.add_argument("--repeat", action="store_true", help="two 400 ms contacts on the same pad")
    parser.add_argument("-o", "--output", type=Path, help="new .cir file (default: stdout)")
    args = parser.parse_args()
    try:
        deck = generate(args.key, args.repeat)
    except ValueError as exc:
        parser.error(str(exc))
    if args.output:
        if args.output.suffix.lower() != ".cir":
            parser.error("Use a file ending in .cir")
        try:
            with args.output.open("x", encoding="ascii", newline="\n") as stream:
                stream.write(deck)
        except FileExistsError:
            parser.error(f"{args.output} already exists")
    else:
        print(deck, end="")
