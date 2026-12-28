# 最小样例

在没有现成工作区时，可先用任意一个小 DXF 验证工具链：

```bash
# 1) DXF → PNG（深色 CAD 预览）
python3 ../scripts/render_mpl.py sample.dxf sample.png 1600

# 2) DXF → SVG → PNG（acad-ts + Qt）
node ../scripts/render_svg.mjs sample.dxf sample.svg
freecadcmd ../scripts/svg2png.py sample.svg sample.png 1600 '#212830'

# 3) DXF ↔ DWG（需要 ODA File Converter）
../scripts/convert_oda.sh dxf_in dwg_out
../scripts/convert_oda_back.sh dwg_out dxf_roundtrip
```

没有样例文件时，可用 ezdxf 生成一个：

```python
import ezdxf
doc = ezdxf.new("R2018")
msp = doc.modelspace()
msp.add_line((0, 0), (100, 50))
msp.add_circle((50, 25), 10)
msp.add_text("示例 CAD", dxfattribs={"height": 5, "insert": (10, 40)})
doc.saveas("sample.dxf")
```
