# Render a DXF to SVG with ezdxf's native SVG backend (faithful CAD preview:
# handled entities, TEXT/MTEXT, dimensions, blocks, hatches, line types).
# Usage: python render_ezdxf.py <in.dxf> <out.svg> [bg_color] [color|swap|negate] [xmin ymin xmax ymax]
#        python render_ezdxf.py --bbox <in.dxf>   (prints "xmin ymin xmax ymax")
import os, sys

def _workspace_root():
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (os.environ.get("CAD_WORKSPACE"), os.getcwd(), os.path.dirname(here)):
        if c and os.path.isdir(os.path.join(c, ".cad-tools")):
            return c
    return os.getcwd()

ROOT = _workspace_root()
_here = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(ROOT, ".cad-tools", "pydeps"), os.path.join(ROOT, ".cad-tools"), _here):
    if _p and os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from ezdxf import readfile, bbox
    from ezdxf.addons.drawing import Frontend, RenderContext, layout, config
    from ezdxf.addons.drawing.svg import SVGBackend
    from ezdxf.math import BoundingBox2d
except ModuleNotFoundError as e:  # pragma: no cover
    raise SystemExit(
        "ezdxf is not importable. Install it (pip install ezdxf fonttools) or set PYTHONPATH. "
        "Missing: %s" % e.name
    )
from ezdxf_helpers import setup_fonts, decode_texts
import re as _re

if len(sys.argv) >= 2 and sys.argv[1] == "--bbox":
    doc = readfile(sys.argv[2])
    ext = bbox.extents(doc.modelspace())
    if not ext.has_data:
        print("0 0 100 100")
    else:
        print(f"{ext.extmin.x:.4f} {ext.extmin.y:.4f} {ext.extmax.x:.4f} {ext.extmax.y:.4f}")
    sys.exit(0)

if len(sys.argv) < 3:
    raise SystemExit("Usage: render_ezdxf.py <in.dxf> <out.svg> [bg] [color|swap|negate] [xmin ymin xmax ymax]")

inp, out = sys.argv[1], sys.argv[2]
bg = sys.argv[3] if len(sys.argv) > 3 else "#212830"
policy = sys.argv[4] if len(sys.argv) > 4 else "color"
box = [float(v) for v in sys.argv[5:9]] if len(sys.argv) >= 9 else None

setup_fonts()
doc = readfile(inp)
decode_texts(doc)
msp = doc.modelspace()
backend = SVGBackend()
if policy == "negate":
    cp = config.ColorPolicy.COLOR_NEGATIVE
elif policy == "swap":
    cp = config.ColorPolicy.COLOR_SWAP_BW
else:
    cp = config.ColorPolicy.COLOR
cfg = config.Configuration(
    background_policy=config.BackgroundPolicy.CUSTOM,
    custom_bg_color=bg,
    color_policy=cp,
)
Frontend(RenderContext(doc), backend, config=cfg).draw_layout(msp, finalize=True)
page = layout.Page(0, 0, layout.Units.mm)
rb = None
if box:
    rb = BoundingBox2d([(box[0], box[1]), (box[2], box[3])])
svg = backend.get_string(page, settings=layout.Settings(fit_page=True, crop_at_margins=False), render_box=rb)
# make the outer size match the viewBox so rasterisers keep the aspect ratio exact
m = _re.search(r'viewBox="([^"]+)"', svg)
if m:
    _x, _y, _w, _h = m.group(1).split()
    svg = _re.sub(r'width="[^"]+"', f'width="{_w}"', svg, count=1)
    svg = _re.sub(r'height="[^"]+"', f'height="{_h}"', svg, count=1)
open(out, "w", encoding="utf-8").write(svg)
print(out, len(svg))
