# WienKey 37 · Source and licensing notices

Copyright © 2026 WHHWWHHWWHHWWHHW and WienKey 37 contributors.

**Source location**<br>
https://github.com/WHHWWHHWWHHWWHHW/no-mcu-piano

**Hardware revision**<br>
Rev 1.0, first public design. Prototype testing is pending.

## Hardware · CERN-OHL-S-2.0

SPDX-License-Identifier: CERN-OHL-S-2.0

The original hardware design is licensed under the CERN Open Hardware Licence Version 2 – Strongly Reciprocal. The complete licence text is in [LICENSE](LICENSE). This applies to the editable project, circuit and PCB artwork, schematic exports, SPICE circuit template, net tables, fabrication outputs, parts lists and assembly data. This also covers the hardware drawings and design data embedded in other files.

The preferred editable form is the full [EasyEDA Pro project folder](hardware/WienKey-37). The matching [single-file export](hardware/WienKey-37.epro2), [net table](hardware/nets.csv), [key map](hardware/keys.csv), [BOM](bom/parts.csv), [fabrication files](fabrication) and [build instructions](docs/build.md) accompany this release.

Retain applicable notices. When conveying modified covered source, include the date and a short description of your modifications and follow section 3 of the licence. When conveying products, provide the complete source or notify each recipient of its source location as specified in section 4. This notice adds no product-marking requirement.

## Software · MIT

SPDX-License-Identifier: MIT

The original Python code and the program logic, CSS and layout of the offline HTML tools are provided under the [MIT licence](LICENSES/MIT.txt). Embedded circuit data, illustrations and measurement records keep their respective licences. NumPy is a separate dependency.

## Documentation, illustrations and data · CC BY 4.0

SPDX-License-Identifier: CC-BY-4.0

Original guides, prose, explanatory illustrations, board renderings and simulation datasets use [Creative Commons Attribution 4.0 International](LICENSES/CC-BY-4.0.txt), to the extent these rights apply. Hardware drawings and tables within a guide retain the hardware licence.

Suggested attribution: [WienKey 37](https://github.com/WHHWWHHWWHHWWHHW/no-mcu-piano), WHHWWHHWWHHWWHHW and contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Indicate changes and retain applicable notices.

## Third-party material and design status

The project refers to off-the-shelf components, standard CAD symbols, vendor footprints, reference numbers and manufacturers' information. They and their marks remain subject to their respective terms. The design files retain the library information needed to open the project. The project does not grant separate rights to vendor libraries, CAD software or proprietary device models.

The original transient tests used NI Multisim 14.3. No simulator installation, third-party device model library, institutional course template or personal student report is distributed here. The circuit template refers to local device models. The saved voltage samples can be checked without these models. See [simulation/README.md](simulation/README.md).

This design is provided without warranty, to the extent permitted by applicable law. Prototype behavior, assembled-board performance, availability of parts and fabrication prices have not been certified.

## 中文说明

硬件使用 CERN-OHL-S-2.0 强互惠许可。修改和分发硬件时请保留适用声明，注明修改日期、修改内容，按许可要求提供完整源文件或通知接收方取得源文件的地址。工具代码使用 MIT 许可。原创文档、示意图和仿真数据使用 CC BY 4.0，引用时请注明作者、项目、许可及修改情况。嵌入文档或工具的硬件设计数据仍适用硬件许可。各许可的具体范围和条款见上列原文。
