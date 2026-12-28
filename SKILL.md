---
name: cad-drawing
description: 处理 CAD/DWG/DXF 制图任务（作业、实验、补画、修改、核对、出预览/PDF、打包提交、修改前后对比图）时使用：按 acad-ts + ODA + ezdxf 工具链建模/改图，遵守 GB/T 50001 建筑与 GB/T 4458.4 机械制图规范，做逐项回读验收并交付到每作业/实验独立目录。
whenToUse: 用户给出 CAD 作业/实验、要求补全或修改 DWG/DXF、检查尺寸标注/图层/文字表格、生成图纸预览或 PDF、精简批注并打包提交（带版本号）或生成修改前后对比图时。
---

# CAD 制图工作流

> **开工前必做**：如果当前工作区已有经验记录（常见 `笔记/CAD制图规范与经验记录.md` 或根目录同名文件），先读它再按本 skill 执行；没有就按本 skill 的通用规则开始，新踩的坑/新规则完成后追加到工作区自己的经验记录里。

## 0. 环境要求（可迁移）

工具链可按机器替换，功能等价即可。下文的 `.cad-tools/`、`.oda/`、`实验与作业/`、`交付/` 都是**相对工作区根目录的约定**（可用环境变量覆盖），不是固定绝对路径；换机器时先确认，不要假定旧路径存在。

- **Node.js 20+**（`node -v`）：`npm install @node-projects/acad-ts`，用于读/写 DXF/DWG、写 DXF、`SvgWriter` 出 SVG。需要三维布尔建模时加 `cadaclysm`（**注意其 EULA，非开源**，不要把许可证二进制打进公开仓库）。
- **Python 3.10+**：`pip install ezdxf matplotlib pillow fonttools`（或者用 FreeCAD 自带的 Python 并把它加入路径），用于 ezdxf 渲染、字体映射和对比图合成。FreeCAD Python 方案下设 `PYTHONPATH=<工作区>/.cad-tools/pydeps`、`MPLCONFIGDIR=<工作区>/.cad-tools/mplcache`。
- **ODA File Converter**（免费第三方工具，**二进制不要放进仓库**，在仓库 README 写下载地址与安装步骤）：负责 DXF↔DWG；无显示器的 Linux 还需要 `Xvfb`。本仓库脚本约定：`.oda/squashfs-root/usr/bin/ODAFileConverter` + `.oda/xvfb-root/usr/bin/Xvfb`，入口 `.cad-tools/convert_oda.sh <inDir> <outDir>`（DXF→DWG）和 `.cad-tools/convert_oda_back.sh <inDir> <outDir>`（DWG→DXF）。路径由 `oda_lib.sh` 自动搜索，可用环境变量 `ODA_BIN`/`XVFB_BIN`/`CAD_WORKSPACE` 覆盖。
- **FreeCAD 26+**（可选，`freecadcmd`）：SVG→PNG、DXF 导入/TechDraw。没有 FreeCAD 时可直接用 ezdxf+matplotlib 出 PNG。
- **中文字体**：Noto Sans CJK SC（OFL 许可，可随仓库分发）Regular/Bold 放到 `.cad-tools/fonts/`；ezdxf 渲染时把 SHX 字体名（gbenor/gbeitc/gbcbig/simplex 等）和 `Arial` 别名映射到它，否则中文显示为 □。
- **可选**：LibreOffice（docx→PDF）、ImageMagick（图片处理，**不可**当 CAD 预览渲染，会出弧填充/数字压扁）、Ghostscript（PDF）。
- **开工先自检**：`node -v`、`python3 -c "import ezdxf, matplotlib"`、`freecadcmd --version`、ODA 与 Xvfb 可执行文件是否存在。缺什么先安装或明确告诉用户缺什么。

## 1. 看清题目

1. 找到原题 docx / Reference：用 `python-docx` 或直接解 zip 读 `word/document.xml` 正文，**导出 `word/media` 内嵌图片并放大查看**，不要只凭小图猜尺寸。
2. 提取要求：完成步骤、图层表、文件名/目录要求、图形尺寸/角度、文字样式、标注样式、图框/标题栏、布局/PDF要求。
3. 用户最新明确指令优先于旧版/通用标准；用户撤回过的修改必须恢复原要求（例：图框左边距按题目，不要擅自改四周等宽）。
4. 先盘点工作区：已有作业/实验结果、`.cad-tools/`、`.check/`，能复用就复用，避免重复造轮子。

## 2. 工具链

> 通用脚本随本技能分发在 `scripts/`，可复制到工作区 `.cad-tools/` 使用（`cp <skill>/scripts/* .cad-tools/`），也可直接运行；安装与排障见 [`README.md`](README.md)。

- 读/改/建 DXF：`@node-projects/acad-ts`（`DxfReader`、`DxfWriter`、`Line/Circle/Arc/Text/MText/Solid/Hatch/Dimension/Table`...）。
- DXF → DWG：`.cad-tools/convert_oda.sh <inDir> <outDir>`
- DWG → DXF（验收必做）：`.cad-tools/convert_oda_back.sh <inDir> <outDir>`
- 真实矢量预览：首选 ezdxf + matplotlib 直接出 PNG（工作区封装 `.cad-tools/render_mpl.py <in.dxf> <out.png> <width_px> [xmin ymin xmax ymax] [bg]`）；备选 `.cad-tools/render_svg.mjs`（acad-ts SvgWriter）+ `.cad-tools/svg2png.py`（FreeCAD QtSvg）。大 SVG 用 QtSvg 光栅化可能超过 300s；ImageMagick `convert` 有弧填充/数字压扁问题，不可用于验收/交付预览。
- 中文字体：`.cad-tools/ezdxf_helpers.py` 做字体别名映射（SHX 与 `Arial` → Noto Sans CJK SC）；MTEXT 的 `\M+5XXXX` 用 `ezdxf.lldxf.encoding.decode_mif_to_unicode` 解码。不映射会出 □。
- 错位到远处的孤立实体会把全图 bbox 撑爆、整张图缩成一点：用 `render_mpl.py --rbbox` 的稳健框（仅当全图范围 > 稳健框 1.8× 才启用），正常图纸仍用完整 bbox，别把图裁小。
- 自写的 Pillow 渲染脚本只能做**草图快速检查**，不能作为验收依据（它不懂字高/字宽、标注样式、块、填充、线宽）。
- 其他可用工具视机器而定：LibreOffice、gs、ImageMagick、FreeCAD（含 TechDraw/Draft/importDXF/PySide6）。

## 3. 建模/修改要点

### 通用
- 修改前备份；**字符串替换用精确唯一锚点**，不要用会命中前文的 `s.index(...)`；替换后立刻 `node script.mjs` 验证语法。
- 图层、线型、文字样式、标注样式要在 DXF/DWG 表里真实建立，不是只写一行说明。
- 线型/比例：CENTER/DASHED/HIDDEN 正确；线宽交给图层；颜色 ByLayer。
- 改已有 DWG：DWG→DXF → 在 DXF/JS 中精确改 → DXF→DWG → DWG→DXF 回读验收 → 再替换最终文件。

### 建筑制图（GB/T 50001 系列）
- 墙体厚度：题目没有具体要求时，主墙厚 240、局部薄墙 120 / 60（天正类模板默认）；题目/参考图有明确厚度的按题目。
- 墙体画法（2026-12-29 用户确认继续沿用）：户型图/建筑平面图墙体用**矩形（墙线）并集后的连通闭合多段线（LWPOLYLINE）**，作业7 另加实心 HATCH 填充；**不用 MLINE 多线，也不用独立矩形叠加**。理由：多线在 T/L/十字交接易出重线、封口线，难做整体填充与门窗洞处理；Word 要求里没有要求必须用多线（唯一提方法的是实验3 任务B“用偏移生成墙体双线、用阵列生成窗洞、用圆角处理转角”，那属于实验3 的任务要求，OFFSET 120 得双墙线 + FILLET/TRIM 修整）。若某题明确要求多线/双线偏移，则服从该题要求；交付说明里写明墙体实体类型（LWPOLYLINE / HATCH）及交接检查结果。
- 尺寸起止符号：建筑 45° 斜短线（建筑标记）。
- 尺寸界线超出被注对象 2~3mm；尺寸线间距 7~10mm；字高按任务（常见 3.5）。
- 窄尺寸（120、240 等）：用**折线引出**，数字写在水平引出线上方；不要硬塞在短线之间。参考图里端部 120 在尺寸线延长线上方，240/端部 120 折线引出；参考图没有的不要擅自加。
- 尺寸必须由特征点（墙边/窗边/轴线/孔心）引出，不能悬空画一条线。
- 图框/标题栏按任务：A3 左装订边 25mm、其余 5mm（曾错误改成等宽，已撤回）；标题栏文字必须落在单元格内，TABLE 版、TEXT 版都要分别核对。
- 标题栏字段（图名/文件名/日期/比例）如存在 FIELD，注意显示值和 REF 文本；文件名改名时同步更新。

### 题目/用户明确要求用多线（MLINE）时（2026-12-29 已实测）
- 默认仍用连通闭合多段线（LWPOLYLINE，必要时加 HATCH）；**只有题目或用户明确要求多线/双线偏移时才改用 MLINE**（如实验3 任务B 的 OFFSET 双墙线）。
- ezdxf 建多线样式与多线实体（已实测 DXF→DWG→DXF 往返保留）：
```python
doc = ezdxf.new('R2018', setup=True)          # MLINE 需 DXF >= R2000
st = doc.mline_styles.new('240')              # 样式名用厚度名
st.dxf.description = '墙厚 240'
st.elements.append(120, 256)                  # 偏移（半墙厚）+颜色（256=ByLayer）
st.elements.append(-120, 256)
msp = doc.modelspace()
msp.add_mline([(0, 0), (0, 3000), (5000, 3000)], close=False,
    dxfattribs={'style_name': '240', 'scale_factor': 1.0,
                'justification': 1, 'layer': '墙体'})
```
- `justification`：0=TOP、1=ZERO（建筑墙用中线）、2=BOTTOM；`scale_factor=1.0`（偏移已按半墙厚写死，不要再缩放）。
- 墙体转弯用**同一条 MLINE 的连续顶点**（一个墙段一条），门洞处断开；不要用独立墙段拼出重线/封口线；T/十字交接与洞口要检查。
- 出图前 `doc.audit()` 无错；用 render_mpl.py / render_svg.mjs 渲染确认双线正常；DWG 往返后再回读看 MLINE 数量、样式名与元素偏移。
- 墙厚仍按“题目有要求按题目，无要求主墙 240、局部薄墙 120 / 60”。

### 平面户型图 / 建筑平面图墙体交接
- 墙体 T 字、L 字、十字交接处必须真正连通，不能把每段墙画成独立闭合矩形叠在一起而留下封口线。用“墙体区域并集 − 门窗洞”求整体轮廓边界（或等效布尔处理），逐处检查所有转角、T/十字接头、中隔墙与外墙交接、门窗垛口/墙端。
- 墙体的填充/Hatch 边界要跟连通后的墙体轮廓一致；门窗洞位置、宽度和门窗块保持不变。
- 交接检查要做局部放大目检，并核对回读 DXF 的墙线/实体数量。
- 轴线与尺寸标注颜色要有区分：需要时轴线/轴号用红色（ACI 1、CENTER 线型），尺寸标注用蓝色（ACI 5），轴线实体为 ByLayer。
- 只要题目中有平面户型图/建筑平面图就执行上述检查；交付前在说明中记录墙体交接检查结果。

### 机械制图（GB/T 4458.4 系列）
- **R / Ø 尺寸线必须通过或指向圆心**：用圆心到圆周的径向线段（箭头、文字沿线/引线上方），孔的 Ø 引线必须穿过孔心。
- 数量前缀（8-Ø37.5、3-R44、2-R44、6-R25 等）逐项核对，不能漏标/错标。
- 角度标注与线性距离标注要分层、错开空间；线性尺寸界线从轮廓/圆心引出。
- 角度尺寸的两条边都要有界线：非中心线方向的边从对应孔心/特征点引出并越过尺寸弧，不要只画一侧。
- 实心闭合箭头；尺寸界线超出 2~3mm；数字方向按标准。
- 参考图里的所有尺寸线都要对上；用户会检查“少标注线”。

## 4. 预览与验收

1. ODA 回读 DXF 后检查：实体数、图层、线型、文字样式、标注样式、块、布局。
2. 生成预览优先用矢量渲染；若用 acad-ts `SvgWriter` 需注意：
   - 实体 `color` 若为 ByLayer/ByBlock(256/0) 先 `e.color = e.getActiveColor()`（Solid 否则崩溃）。
   - `writer.configuration.backgroundColor = new Color(255,255,255)` 让 ACI 7 显示为黑色。
   - 用 `writer._writer.getOutput()` 取 SVG，别依赖 write 回调。
   - viewBox 需修 y：`minY = -(oldY + h)` 适配根 `scale(1,-1)`。
   - QtSvg 会渲染隐藏 `<tspan visibility="hidden">.</tspan>` 的句点，预览前删掉/隐藏。
   - 模型范围过大时全图线条极细/文字极小，要按任务区域裁剪放大，不要误判缺线。
3. 出一张干净的预览图 + 对比参考图逐项看：圆/弧相切、孔位、尺寸、文字、线型、遮挡。
4. 最终交付：每个作业/实验在 `实验与作业/` 下独立文件夹；文件名按题目要求，题目未要求用 `作业N.dwg`/`实验N.dwg`；保留原题 docx；预览/PDF/过程文件放合理位置。
5. 打包提交：只打包文档要求提交的内容，文件名严格按文档；提交包是副本，不改原件；多余批注精简到题目要求的范围（没要求的文字批注不保留）。交付物放 `交付/`，压缩包文件名带版本信息，用 `_vYYYY-MM-DD`（同一天多次可用时间/序号区分）。修改前后对比图放 `交付/对比图/`，深色 CAD 风格灰黑底（`#212830`），“修改前”=精简前。

## 5. 交付前检查清单

- [ ] 原题所有步骤/图层/尺寸/样式/注释已完成。
- [ ] 参考图中每个尺寸（含角度、半径、直径、数量）都有对应标注且线过圆心/特征点。
- [ ] 图层不混用；0 层无主要图形；线型/文字/标注样式真实存在。
- [ ] 窄尺寸折线引出，无多余标注，无重叠。
- [ ] 图框/标题栏/表格文字正确，单元格对齐；FIELD/文件名同步。
- [ ] ODA 回读后预览正常；DWG 能打开；最终文件已复制到对应作业/实验目录。
- [ ] 提交包/对比图压缩包等交付物在 `交付/`，压缩包文件名带版本号（如 `_v2026-12-29`）。
- [ ] 本次新问题/新规则已追加到工作区自己的经验记录里（若有）。

## 6. 作为 GitHub 技能发布（给维护者）

- **可随仓库分发**：本 `SKILL.md`、通用脚本（`ezdxf_helpers.py`、`render_mpl.py`、`convert_oda.sh`、`convert_oda_back.sh`、`oda_lib.sh` 等）、字体（Noto Sans CJK SC，OFL 许可，附许可证文本）、示例 DXF/输入与期望输出、README（环境依赖表 + 安装步骤 + 示例命令）。
- **不要放进仓库**：ODA File Converter 二进制/AppImage（第三方下载，附官网链接即可）、`cadaclysm`（EULA 非开源）、个人工作区的绝对路径（如 `/home/xxx/...`）、用户作业题面/截图/成品（版权与隐私）、`.check/`/`.cad-tools/pydeps` 这类缓存。
- **通用化要求**：脚本里的路径用相对工作区根目录的约定或环境变量，不写死机器路径；ODA/Xvfb 路径集中在 `oda_lib.sh` 顶部便于修改；README 里说明各依赖的版本下限与本机自检命令。
- **仓库结构（已按此整理）**：`SKILL.md`、`README.md`、`LICENSE`、`scripts/`（通用脚本：`render_mpl.py`、`render_ezdxf.py`、`render_svg.mjs`、`svg2png.py`、`ezdxf_helpers.py`、`convert_oda*.sh`、`oda_lib.sh`）、`templates/fonts/`（字体说明）、`examples/`（最小样例）。
