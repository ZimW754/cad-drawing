# Render a DXF to a PNG directly through ezdxf's matplotlib backend (Agg) —
# CAD-faithful preview (TEXT/MTEXT, dimensions, blocks, hatches, line types)
# without the slow Qt SVG rasterisation step.
# Usage: python render_mpl.py <in.dxf> <out.png> <width_px> [xmin ymin xmax ymax] [bg]
#        python render_mpl.py --bbox <in.dxf>      (full extents)
#        python render_mpl.py --rbbox <in.dxf>     (robust extents: ignores stray far entities)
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
    from ezdxf import readfile, bbox as ezbbox
    from ezdxf.addons.drawing import Frontend, RenderContext, config
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.addons.drawing.properties import LayoutProperties
except ModuleNotFoundError as e:  # pragma: no cover
    raise SystemExit(
        "ezdxf is not importable. Install it (pip install ezdxf matplotlib pillow fonttools) "
        "or set PYTHONPATH. Missing: %s" % e.name
    )
import matplotlib
matplotlib.use("agg")
import matplotlib.pyplot as plt
from ezdxf_helpers import setup_fonts, decode_texts

if len(sys.argv) >= 2 and sys.argv[1] in ("--bbox", "--rbbox"):
    doc = readfile(sys.argv[2])
    msp = doc.modelspace()
    if sys.argv[1] == "--bbox":
        ext = ezbbox.extents(msp)
        if not ext.has_data:
            print("0 0 100 100")
        else:
            print(f"{ext.extmin.x:.4f} {ext.extmin.y:.4f} {ext.extmax.x:.4f} {ext.extmax.y:.4f}")
        sys.exit(0)
    # robust bbox: ignore stray far-away entities (e.g. accidentally misplaced blocks)
    boxes, centers = [], []
    for e in msp:
        try:
            b = ezbbox.extents([e])
        except Exception:
            continue
        if b.has_data:
            boxes.append(b); centers.append(b.center)
    if not boxes:
        print("0 0 100 100"); sys.exit(0)
    xs = sorted(c.x for c in centers); ys = sorted(c.y for c in centers)
    def q(v, p):
        return v[min(len(v) - 1, int(p * (len(v) - 1)))]
    lx, hx = q(xs, 0.02), q(xs, 0.98)
    ly, hy = q(ys, 0.02), q(ys, 0.98)
    sel = [b for b, c in zip(boxes, centers) if lx <= c.x <= hx and ly <= c.y <= hy]
    if not sel:
        sel = boxes
    xmin = min(b.extmin.x for b in sel); xmax = max(b.extmax.x for b in sel)
    ymin = min(b.extmin.y for b in sel); ymax = max(b.extmax.y for b in sel)
    sw, sh = xmax - xmin, ymax - ymin
    xmin -= 0.05 * sw; xmax += 0.05 * sw; ymin -= 0.05 * sh; ymax += 0.05 * sh
    # use the robust box only when the full extents are blown up by stray entities
    full = ezbbox.extents(msp)
    if full.has_data:
        fw, fh = full.size.x, full.size.y
        if fw <= 1.8 * (xmax - xmin) and fh <= 1.8 * (ymax - ymin):
            print(f"{full.extmin.x:.4f} {full.extmin.y:.4f} {full.extmax.x:.4f} {full.extmax.y:.4f}")
            sys.exit(0)
    print(f"{xmin:.4f} {ymin:.4f} {xmax:.4f} {ymax:.4f}")
    sys.exit(0)

if len(sys.argv) < 4:
    raise SystemExit("Usage: render_mpl.py <in.dxf> <out.png> <width_px> [xmin ymin xmax ymax] [bg]")

inp, out, width = sys.argv[1], sys.argv[2], int(sys.argv[3])
box = [float(v) for v in sys.argv[4:8]] if len(sys.argv) >= 8 else None
bg = sys.argv[8] if len(sys.argv) > 8 else "#212830"

setup_fonts()
doc = readfile(inp)
decode_texts(doc)
msp = doc.modelspace()

if box is None:
    ext = ezbbox.extents(msp)
    if ext.has_data:
        box = [ext.extmin.x, ext.extmin.y, ext.extmax.x, ext.extmax.y]
    else:
        box = [0, 0, 100, 100]
xmin, ymin, xmax, ymax = box
bw = max(1e-6, xmax - xmin)
bh = max(1e-6, ymax - ymin)
W = max(1, width)
H = max(1, round(W * bh / bw))

dpi = 100
fig = plt.figure(figsize=(W / dpi, H / dpi), dpi=dpi)
ax = fig.add_axes((0, 0, 1, 1))
lp = LayoutProperties.from_layout(msp)
lp.set_colors(bg)
cfg = config.Configuration(
    background_policy=config.BackgroundPolicy.CUSTOM,
    custom_bg_color=bg,
    color_policy=config.ColorPolicy.COLOR,
)
backend = MatplotlibBackend(ax, adjust_figure=False)
Frontend(RenderContext(doc), backend, config=cfg).draw_layout(
    msp, finalize=True, layout_properties=lp
)
ax.set_aspect("auto")
ax.set_xlim(xmin, xmax)
ax.set_ylim(ymin, ymax)
fig.savefig(out, dpi=dpi, facecolor=bg)
plt.close(fig)
print(out, W, H)
