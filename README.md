# 无 MCU 电子琴 · WienKey 37

[English](README.en.md) · [制作手册 PDF](docs/WienKey-37.pdf) · [嘉立创 EDA 源工程](hardware/WienKey-37) · [采购表](bom/WienKey-37.xlsx) · [验证结果](simulation/README.md)

一根公母杜邦线就是琴笔。母头插进 `PEN`，公头点在金属琴键上。笔尖选通一组电阻和一组电容，文氏桥产生正弦波，互补推挽级驱动扬声器。整板用模拟电路发声，无需单片机、固件或烧录器。

![WienKey 37 正面装配示意，杜邦线母端接右上角 PEN，公端点中排 A4](docs/images/wiring.png)

> **硬件 Rev 1.0 · 首版待实测**<br>
> 图中为按 PCB 文件绘制的装配效果。公开工程已通过嘉立创 EDA 原理图检查和 PCB DRC，剩余飞线为 0。37 键有标称仿真数据，尚无焊接样机测试结果。建议先装一块，尤其要复核最高音 C6 的起振裕量。

| 项目 | 设计 |
| --- | --- |
| 琴面 | 三排，22 个自然音和 15 个升音。C3 至 C6，一次一个音，无需换档 |
| 音源 | TL071 文氏桥振荡器，反并联二极管稳幅 |
| 选音 | 37 只共阳双二极管，8 片 CD4066B，共 32 路模拟开关 |
| 电源 | USB-C 5 V 输入，隔离变换至约 ±12 V，再稳压为约 ±6 V |
| 输出 | 互补推挽级，J3 接 32 Ω、0.5 W 扬声器。J5 用于有源音箱的线路输入 |
| PCB | 98 × 98 mm，双层 FR-4，1.6 mm，外层铜厚 1 oz |

## 从哪里开始

| 我想做什么 | 打开哪个文件 |
| --- | --- |
| 看懂一根线如何选音 | [信号路径与频率计算](docs/how-it-works.md) · [手册](docs/WienKey-37.pdf)末尾两张连线图 |
| 修改原理图或 PCB | 下载整个仓库，用嘉立创 EDA 专业版打开 [WienKey-37.eprj3](hardware/WienKey-37/WienKey-37.eprj3)，保留同级文件夹。也可导入[单文件备份](hardware/WienKey-37.epro2) |
| 查看每一张原理图 | [电源](hardware/schematics/01-power.svg) · [文氏桥](hardware/schematics/02-bridge.svg) · [推挽](hardware/schematics/03-output.svg) · [选阻](hardware/schematics/04-pitch.svg) · [选容](hardware/schematics/05-octave.svg) · [琴面](hardware/schematics/06-contacts.svg) |
| 打板、采购、组装 | [装配与首上电](docs/build.md) · [Gerber](fabrication/WienKey-37-Gerber.zip) · [板上元件](bom/parts.csv) · [板外配件](bom/accessories.csv) |
| 分拣阻容、查焊盘 | 解压后用浏览器打开[配对工具](tools/matching.html)和[装配工具](tools/assembly.html)，两者均可离线使用 |
| 复查电路数据 | [37 键选音表](hardware/keys.csv) · [连接表](hardware/nets.csv) · [仿真复算](simulation/README.md) |

从页面上方的 **Code → Download ZIP** 下载整套工程。GitHub 的文件预览不会运行 HTML 工具。下载后保留原目录结构，无需服务器。

## 先把一根笔接对

1. 琴面正对自己，USB-C 在左上方。用一根 2.54 mm、20 至 30 cm 长的公母杜邦线。母端插在 **J2 右侧的 PEN 针**，左侧 G 脚留空。
2. 新焊的板先按[分段上电步骤](docs/build.md#先测电源)验收，通过后断电，将 J3 从假负载换到 32 Ω 喇叭。J1 接普通 5 V、至少 1 A 的 USB 电源，J4 留空。
3. 握住公端绝缘壳，轻点中排 A4 的金属区。可以用热缩管把外露针尖缩短到约 1 mm。针尖跨到两键会改变选频网络。

K22 对应 A4。触笔通过 D122 同时抬高 `PA` 和 `O4`。U9 选入 15.9 kΩ 与 17.0 kΩ，U11 选入两只 22 nF。A4 的目标是 440 Hz。整板按八个基准音扩展，C4 为 264 Hz，升音取相邻自然音的几何平均值。使用十二平均律调音器时，部分显示会和[目标表](hardware/keys.csv)不同。

## 已验证到哪一步

| 项目 | 37 键标称仿真 |
| --- | ---: |
| 最大绝对频差 | 0.291% |
| 振荡端 THD 最大值 | 0.836% |
| 32 Ω 负载端 THD 最大值 | 0.628% |
| 负载电功率范围 | 106.69 至 127.90 mW |
| 抬笔后降至峰值 1% 内并保持的最长时间 | 51.22 ms |

仿真使用理想 ±6 V 和 32 Ω 电阻。实际开关导通电阻、走线寄生、电容配对及接触状态会影响结果。较大的寄生和导通电阻组合下，K37 可能无法维持振荡。详见[偏差测试](simulation/sensitivity.csv)和[测试边界](simulation/README.md)。

在仓库根目录运行下面的命令。第一条只用 Python 标准库，第二、三条用于从已有采样重新计算指标。

```bash
python tools/check_design.py
python -m pip install -r simulation/requirements.txt
python simulation/recalculate.py
```

## 复刻与贡献

欢迎提交有测量条件的首板记录。请写明板版本、元件替代、键号、负载、两条电源轨电压、TP1 与 TP3 波形，必要时附上探头倍率和 RV1、RV2 设置。修改硬件时请同步更新源工程、制造文件及相应表格，再跑一次原生 DRC。

**请按开源文件核算打样费用。** [嘉立创月券规则](https://www.jlc.com/coupons)将开源文件列为不支持免费打样的情形，实际费用以平台审核为准。

## 开源许可

- 硬件设计、原理图、PCB、制造资料与定时网络采用 [CERN-OHL-S-2.0](LICENSE)。
- Python 和离线网页工具的代码采用 [MIT](LICENSES/MIT.txt)。
- 文字说明、示意图与公开测试数据采用 [CC BY 4.0](LICENSES/CC-BY-4.0.txt)。

来源、许可范围、硬件分发与第三方器件说明见 [NOTICE.md](NOTICE.md)。
