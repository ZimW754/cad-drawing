# 字体目录

把以下字体放入本目录（或 `<工作区>/.cad-tools/fonts/`，或由 `CAD_FONTS_DIR` 指定的目录）：

- `NotoSansCJKsc-Regular.otf`（必需，中文 + Latin 字形）
- `NotoSansCJKsc-Bold.otf`（可选，仅对比图合成标题用）

来源：<https://github.com/notofonts/noto-cjk/releases>（Noto Sans CJK SC，SIL Open Font License 1.1）。
分发字体时必须同时附带 OFL 许可文本。若系统已安装 Noto CJK，`ezdxf_helpers.setup_fonts()`
也会扫描 `/usr/share/fonts/opentype/noto` 与 `/usr/share/fonts/truetype/noto`。

SHX、SimSun、SimHei、Arial 等 DXF 字体名会在渲染时被别名映射到这里的 CJK 字体，
否则中文会显示为 □。
