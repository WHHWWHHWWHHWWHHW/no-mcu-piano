#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Recompute the published metrics from transient voltages with Python and NumPy."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
# Allow for the Float32 conversion of time stamps and voltages in the archive.
TOLERANCE = {"f": 0.001, "pw": 0.001, "thdosc": 0.001, "thd": 0.001, "fall": 0.001}


def measure(samples, case):
    if samples.ndim != 2 or samples.shape[0] != 8 or not np.isfinite(samples).all():
        raise ValueError("Invalid trace matrix")
    t, _, _, osc, out, _, _, _ = samples.astype("float64")
    if not np.all(np.diff(t) >= 0):
        raise ValueError("Samples are out of time order")
    off, target, n = case["off"], case["target"], 24
    end = off - 30e-6
    window = (t < end) & (t > max(0.03003, end - (n + 3) / target))
    if not np.any(window) or t[-1] < off + 0.1:
        raise ValueError("Incomplete acquisition")
    query = np.linspace(t[window][0], t[window][-1], 12_288)
    dc = np.interp(query, t, out).mean()
    upward = np.flatnonzero((out[:-1] < dc) & (out[1:] >= dc) & window[1:])
    crossings = t[upward] + (dc - out[upward]) * np.diff(t)[upward] / np.diff(out)[upward]
    if len(crossings) < n + 1:
        raise ValueError("Fewer than 24 complete periods")
    start, stop = crossings[-n - 1], crossings[-1]
    ticks = np.linspace(start, stop, 400 * n, endpoint=False)

    def spectrum(v):
        y = np.interp(ticks, t, v)
        bins = np.abs(np.fft.rfft(y))
        if bins[n] <= 0:
            raise ValueError("No fundamental in acquisition window")
        distortion = np.linalg.norm(bins[2 * n : 11 * n : n]) / bins[n] * 100
        return np.mean(y * y), np.max(np.abs(y)), distortion

    mean_square, peak, thd = spectrum(out)
    past = np.flatnonzero((t >= off) & (np.abs(out) > peak * 0.01))
    if len(past) and past[-1] + 1 == t.size:
        raise ValueError("Release not observed")
    fall = (t[past[-1] + 1] - off) * 1000 if len(past) else 0
    return {"f": n / (stop - start), "pw": mean_square / 32 * 1000,
            "thdosc": spectrum(osc)[2], "thd": thd, "fall": fall}


def main():
    cases = json.loads((HERE / "cases.json").read_text(encoding="ascii"))
    with (HERE / "nominal.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))[1:]
    if len(rows) != 37 or [r["key"] for r in cases] != list(range(1, 38)):
        raise ValueError("Expected 37 pads")
    columns = {"f": 3, "pw": 6, "thdosc": 7, "thd": 8, "fall": 10}
    max_delta = {k: 0.0 for k in TOLERANCE}
    failed = []
    print("Pad   Note   Freq_Hz   Err_pct  Power_mW  TP1_THD_pct  TP3_THD_pct   Fall_ms")
    with np.load(HERE / "traces.npz", allow_pickle=False) as archive:
        if len(archive.files) != 37:
            raise ValueError("Unexpected number of traces")
        for case, row in zip(cases, rows):
            key = f"K{case['key']:02d}"
            if row[:2] != [key, case["label"]] or abs(float(row[2]) - case["target"]) > 1e-6:
                raise ValueError(f"CSV index mismatch at {key}")
            result = measure(archive[key], case)
            for field in columns:
                delta = max(abs(result[field] - ref) for ref in (float(row[columns[field]]), case[field]))
                max_delta[field] = max(max_delta[field], delta)
            err = 100.0 * (result["f"] / case["target"] - 1)
            print(f"{key:5} {case['label']:4} {result['f']:9.3f} {err:+9.3f} "
                  f"{result['pw']:9.3f} {result['thdosc']:12.4f} {result['thd']:12.4f} {result['fall']:9.3f}")
            if (abs(err) > 0.5 or result["pw"] < 100 or max(result["thdosc"], result["thd"]) >= 1
                    or result["fall"] > 100):
                failed.append(key)

    print("Largest absolute difference from the tables:", {k: round(float(v), 8) for k, v in max_delta.items()})
    if any(v > TOLERANCE[k] for k, v in max_delta.items()):
        raise SystemExit("Saved trace and reference table disagree")
    if failed:
        raise SystemExit("Outside nominal test limits: " + ", ".join(failed))
    print("PASS: 37/37 nominal simulations. No measurements of a physical prototype.")


if __name__ == "__main__":
    main()
