# WienKey 37 · Analog stylus piano without an MCU

[中文](README.md) · [Editable EDA project](hardware/WienKey-37) · [Schematic sheets](hardware/schematics) · [Build manual in Chinese](docs/WienKey-37.pdf)

A female-to-male jumper wire selects 37 pitches on a 98 × 98 mm PCB. The stylus routes a small control current through two diodes. One control selects a resistance pair and the other selects a capacitance pair. A Wien bridge generates the tone. A second op-amp and a complementary push-pull stage drive a 32 Ω speaker. No microcontroller or firmware is required.

![Board rendering with the USB-C input, 32 ohm speaker lead and stylus](docs/images/wiring.png)

**Rev 1.0 is a pre-prototype design.** The project passed schematic checks and PCB DRC in EasyEDA Pro 4.1.126. There are no unrouted connections. The published voltage traces are circuit simulations. An assembled board has yet to be evaluated.

## Build

1. Download the entire repository. Keep the contents of [hardware/WienKey-37](hardware/WienKey-37) together when opening the `.eprj3` file in EasyEDA Pro. A [single-file backup](hardware/WienKey-37.epro2) is included.
2. Check the [Gerbers](fabrication/WienKey-37-Gerber.zip) in a viewer. Use two-layer FR-4, 1.6 mm, 1 oz, with tented vias and exposed contact pads. ENIG is preferable for light stylus contact. Do not count on JLC's domestic monthly prototype coupons for open-source files.
3. Review the [board BOM](bom/parts.csv) and [off-board parts](bom/accessories.csv). The 194 fitted items include 184 SMD-only placements, nine through-hole parts and the mixed-mount USB-C connector. Never solder pins onto the 37 key pads or seven test points.
4. Fit the power section first. Leave R29 and R30 open. Power J1 from a current-limited 5 V supply. M1-2 is the USB-side return. Relative to the isolated analog ground M1-5, check M1-6 and M1-4 for approximately +12 V and −12 V, then U3-2 and U4-3 for approximately +6 V and −6 V.
5. Disconnect power before fitting the audio section and the two 0.1 Ω links. Preset pins 1–2 of RV1 and RV2 to about 180 Ω and 9.10 kΩ, respectively. Test with a 32 Ω, 1 W dummy load on J3. Use TP5 or J4-2 for the oscilloscope ground. Keep J4 unpowered during USB operation.
6. With USB-C at the top left, plug the female end of one 20–30 cm jumper onto **J2-1, the right-hand PEN pin**. Leave the G pin free. Touch the bare male tip to one metal contact. Test K1, K22 and K37, then all remaining pads. Switch power off before replacing the dummy load with a 32 Ω, 0.5 W speaker. J5 is a line output for a high-impedance input.

For assembly, open [assembly.html](tools/assembly.html) and [matching.html](tools/matching.html) in a local browser after downloading. The Chinese interfaces work offline. Pages 25 and 26 of the manual trace K22 and the amplifier.

## Tuning and verification

The layout provides 22 naturals and 15 accidentals, C3 to C6, one note at a time. The eight reference frequencies are 264, 297, 330, 352, 396, 440, 495 and 528 Hz. Accidentals use the geometric mean of adjacent natural frequencies. This differs from twelve-tone equal temperament. Check the [key map](hardware/keys.csv) before tuning.

The 37 nominal simulations use ideal ±6 V rails and a 32 Ω resistive load. The largest absolute pitch error is about 0.291%, the smallest load power is 106.69 mW, and the highest load THD is 0.628%. Switch resistance and stray capacitance can prevent the top C from sustaining oscillation. [Corner cases](simulation/sensitivity.csv) include failures.

Run the verification commands from the repository root with Python 3.10 or later. The first command checks the exported tables and interactive viewer data. The second check remeasures the saved traces with NumPy, without a simulator.

```bash
python tools/check_design.py
python -m pip install -r simulation/requirements.txt
python simulation/recalculate.py
```

For new SPICE runs use `python simulation/make_deck.py 22 -o K22.cir`. Supply a local `models.lib` containing TL071, 1N4148_2, 2N3904 and 2N3906 models. See the [simulation notes](simulation/README.md) for pin order and model assumptions.

## Licences

Hardware is [CERN-OHL-S-2.0](LICENSE). Tool code is [MIT](LICENSES/MIT.txt). Original explanatory text, illustrations and simulation data are [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See [NOTICE.md](NOTICE.md) for scope, source location and third-party information.
