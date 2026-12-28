# cad-drawing — 可迁移的 CAD 制图技能包

一套面向 AI 编码代理的开源 CAD 制图技能：先读懂题目（Word / PDF / 图片），拆成可检查的任务，再用代码精确生成或修改 DWG/DXF，自动回读验收并输出预览图——**全程不需要 AutoCAD 等付费软件，也不靠图形界面点鼠标画图**。

`SKILL.md` 是给 AI 读的工作流、规范与检查清单；本 README 说明配套脚本、依赖与用法。

## 优势

- **零付费软件依赖**：DXF 读写用开源的 `@node-projects/acad-ts` / `ezdxf`，DWG 转换用免费的 ODA File Converter，渲染用 `ezdxf + matplotlib`；不需要 AutoCAD 等商业 CAD 软件。
- **不用 GUI 低效画图**：图元按精确坐标用代码生成/编辑，图层、线型、文字样式、标注样式、图块都在文件表里真实建立；不靠“看屏幕 → 点鼠标”的界面操作，天然可批处理、可复现、可 diff。
- **部署方便、迁移成本低**：技能目录自带全部通用脚本，复制到工作区即可运行（或直接运行 skill 里的脚本）；路径用环境变量 / 自动探测，不写死机器路径；依赖不过是 `pip install` 加一个免费 ODA。
- **运行效率高**：建模、改图、回读、渲染、合成对比图都是一条命令，改完秒级重出图；同一套脚本可连续处理多张图/多次修改，不用重复手工操作。
- **面向大学 CAD 课程**：覆盖课程实验与作业的常见考核点（图层与图块、二维平面、尺寸标注、文字表格、图框标题栏、三维建模、综合练习、期中补画、批注精简、提交打包、修改前后对比图），并内置 GB/T 50001（建筑）与 GB/T 4458.4（机械）制图规则。
- **有自检闭环**：每张图都做 ODA 往返 DWG→DXF 回读核对、矢量渲染目检和逐项检查清单，交付前能发现问题。

## 功能

- **多格式题目解析与任务拆分**：读 Word（docx 正文 + 内嵌参考图）、PDF、图片及已有 DWG/DXF，提取步骤、图层表、尺寸/角度、文字与标注样式、文件名/目录要求，拆成可逐项检查的子任务。
- **二维绘图与编辑**：直线、圆、弧、多段线、多线（MLINE）、墙体 HATCH、门窗图块、表格、图框与标题栏、尺寸标注（线性/对齐/直径/半径等）、中文字体与 SHX 别名映射；支持精确改图、批量替换和 DWG/DXF 互转。
- **三维建模与编辑**：拉伸、旋转、放样、扫掠、布尔运算、圆角/倒角、阵列；可出三维实体着色预览（FreeCAD / 可选 cadaclysm 链路）。
- **规范内置**：建筑制图按 GB/T 50001（墙体交接、轴号、尺寸斜短线、墙厚默认 240/120/60 等）；机械制图按 GB/T 4458.4（R/Ø 尺寸线过圆心、箭头、数量前缀等）。
- **自我检查与验收**：ODA 回读检查实体数/图层/线型/样式/块/尺寸，渲染 PNG 目检，按检查清单核对；交付说明里记录检查结果。
- **输出与交付**：DWG/DXF 成品、深色 CAD 风格预览 PNG、PDF、修改前后对比图；按题目命名并打包提交（只打包要求提交的内容，多余批注精简）。

## 获取

```bash
git clone https://github.com/ZimW754/cad-drawing.git
```

## 目录结构

```
SKILL.md                   技能主文档（工作流、规范、验收清单、发布约定）
README.md                  本文件：依赖安装、环境变量、脚本用法、排障
LICENSE                    MIT 许可
scripts/
  render_mpl.py            ezdxf + matplotlib 直接出 PNG（首选预览）
  render_ezdxf.py          ezdxf 原生 SVG 输出（备选）
  render_svg.mjs           acad-ts DXF → SVG
  svg2png.py               Qt (PySide6) SVG → PNG
  ezdxf_helpers.py         字体别名 + \M+5XXXX (GB2312) 解码
  convert_oda.sh           DXF → DWG
  convert_oda_back.sh      DWG → DXF
  oda_lib.sh               ODA 驱动（自动找 ODA/Xvfb，无显示环境自起 Xvfb）
templates/fonts/           字体放置说明
examples/                  最小样例说明
```

## 环境依赖

| 依赖 | 用途 | 安装 |
|---|---|---|
| Node.js 20+ | acad-ts DXF 读写、SVG 输出 | `npm install @node-projects/acad-ts` |
| Python 3.10+ | ezdxf 渲染、字体映射、对比图合成 | `pip install ezdxf matplotlib pillow fonttools` |
| ODA File Converter | DXF ↔ DWG（免费第三方工具，**不随仓库分发**） | 官网下载：<https://www.opendesign.com/guestfiles/oda_file_converter> |
| Xvfb | 无显示器 Linux 下跑 ODA | `apt install xvfb`（桌面会话已有 DISPLAY 可省略） |
| FreeCAD 26+（可选） | `freecadcmd svg2png.py`、TechDraw | 官网下载 |
| Noto Sans CJK SC Regular/Bold | 中文与 SHX 字体映射（SIL OFL 1.1） | 放入 `templates/fonts/` 或 `.cad-tools/fonts/`（见下） |

ODA File Converter 为第三方免费工具（需自行下载并接受其许可）；可选三维布尔依赖 `cadaclysm` 为非开源 EULA。两者均不随本仓库分发。

## 安装到工作区

脚本会从以下位置找依赖：`CAD_WORKSPACE` → 当前目录 → 脚本的父目录，取第一个含 `.cad-tools/` 或 `.oda/` 的目录作为工作区根。

```bash
mkdir -p .cad-tools/fonts .cad-tools/pydeps
npm install @node-projects/acad-ts
python3 -m pip install ezdxf matplotlib pillow fonttools
cp scripts/* .cad-tools/
chmod +x .cad-tools/*.py .cad-tools/*.sh .cad-tools/*.mjs
# ODA（Linux 示例）：AppImage --appimage-extract 到 .oda/squashfs-root
# Xvfb：apt install xvfb（或把便携版放 .oda/xvfb-root）
```

也可以不复制，直接运行 skill 目录里的 `scripts/...`：脚本自动定位 `.cad-tools/`、`.oda/` 与字体目录。

中文字体：把 Noto Sans CJK SC Regular/Bold 的 `.otf`/`.ttf` 放到 `templates/fonts/` 或 `<工作区>/.cad-tools/fonts/`（文件名需含 `NotoSansCJKsc-Regular` 等可识别字样；若只有 `.ttc` 也可，`setup_fonts()` 会做别名）。字体下载：<https://github.com/notofonts/noto-cjk/releases>。

## 环境变量

| 变量 | 作用 | 默认 |
|---|---|---|
| `CAD_WORKSPACE` | 工作区根目录 | 当前目录 / 脚本父目录（自动探测） |
| `ODA_BIN` | `ODAFileConverter` 可执行文件路径 | 自动搜索 `.oda/squashfs-root/usr/bin/`、`/opt/ODAFileConverter/`、PATH |
| `XVFB_BIN` | `Xvfb` 路径 | 自动搜索 `.oda/xvfb-root/usr/bin/`、PATH |
| `CAD_FONTS_DIR` | 字体目录 | `.cad-tools/fonts`、`templates/fonts`、系统 noto/liberation/dejavu、`~/.fonts` |
| `ACAD_TS_PATH` | acad-ts 包目录 | 工作区 `node_modules/@node-projects/acad-ts` |
| `MPLCONFIGDIR` | matplotlib 缓存目录（无写权限环境用） | 默认 |

## 用法

### DXF → PNG（深色 CAD 预览，首选）

```bash
python3 .cad-tools/render_mpl.py in.dxf out.png 2200
python3 .cad-tools/render_mpl.py in.dxf out.png 1600 0 0 21000 14850 '#212830'
python3 .cad-tools/render_mpl.py --bbox  in.dxf   # 输出完整范围 xmin ymin xmax ymax
python3 .cad-tools/render_mpl.py --rbbox in.dxf   # 稳健范围（忽略错位到远处的孤立实体）
```

- 第 4–7 个参数是渲染框 `xmin ymin xmax ymax`，第 8 个是背景色（默认 `#212830`）。
- `--rbbox` 按实体中心 2%/98% 分位取框；仅当完整范围比稳健框大 1.8 倍以上时才启用，正常图纸仍用完整 bbox。
- 用 FreeCAD 自带 Python 时：

```bash
PYTHONPATH=$PWD/.cad-tools/pydeps MPLCONFIGDIR=$PWD/.cad-tools/mplcache \
  /path/to/freecad/bin/python .cad-tools/render_mpl.py in.dxf out.png 2200
```

### acad-ts SVG（备选）

```bash
node .cad-tools/render_svg.mjs in.dxf out.svg
freecadcmd .cad-tools/svg2png.py out.svg out.png 2200 '#212830'
```

QtSvg 对大 SVG 光栅化可能超过 300 秒；ImageMagick `convert` 会出现弧填充变黑、数字压扁，**不可**用于交付预览。

### DXF ↔ DWG

```bash
.cad-tools/convert_oda.sh      in_dir out_dir   # DXF → DWG
.cad-tools/convert_oda_back.sh in_dir out_dir   # DWG → DXF
```

输入目录放目标类型文件（转换 DXF→DWG 时输入目录放 `.dxf`），输出目录得到同名 `.dwg`/`.dxf`。无显示器时脚本自动启动 Xvfb。

## 故障排查

- `ezdxf is not importable`：安装依赖，或设 `PYTHONPATH=<工作区>/.cad-tools/pydeps`。
- 中文显示为 □：字体未找到或别名未生效；检查 `.cad-tools/fonts/` 或 `templates/fonts/` 里有 `NotoSansCJKsc-Regular.otf`（或系统 Noto）。
- `ODA File Converter not found`：设 `ODA_BIN=/path/to/ODAFileConverter`，或放到 `.oda/squashfs-root/usr/bin/`。
- ODA 失败：看 `/tmp/oda-final.log`；确认 `Xvfb` 或 `DISPLAY` 可用。
- matplotlib 缓存目录不可写：`export MPLCONFIGDIR=<可写目录>`。
- macOS/Windows：ODA 转换脚本默认面向 Linux/X11，其他系统建议直接装桌面版 ODA File Converter，并按 README 设 `ODA_BIN`，无 Xvfb 时脚本会使用现有显示（非 X11 需改用桌面版命令行）。

## 许可

本仓库的 `SKILL.md`、`README.md` 与 `scripts/` 内容采用 MIT 许可（见 [`LICENSE`](LICENSE)）。第三方：Noto Sans CJK SC（SIL OFL 1.1，分发字体时须附 OFL 文本）；ezdxf、fonttools、@node-projects/acad-ts（MIT）；matplotlib、Pillow（各自许可）；ODA File Converter、cadaclysm 不随仓库分发，遵循各自许可。

## 开发自检

```bash
node --check scripts/render_svg.mjs
bash -n scripts/oda_lib.sh scripts/convert_oda.sh scripts/convert_oda_back.sh
python3 -m py_compile scripts/*.py
```
