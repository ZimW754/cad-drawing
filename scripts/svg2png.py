# Rasterise an SVG to PNG with Qt (PySide6). Runs under any Python that has
# PySide6 6.x (e.g. `freecadcmd svg2png.py in.svg out.png [width_px]`), or
# `python3 svg2png.py ...` if PySide6 is installed.
# Usage: svg2png.py <in.svg> <out.png> [width_px=2000] [bg=#ffffff]
import sys
from PySide6.QtGui import QGuiApplication, QImage, QPainter, QColor
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtCore import QByteArray

args = sys.argv[1:]
if len(args) >= 2 and args[0].endswith('.py'):
    args = args[1:]  # invoked by freecadcmd: argv[0]=freecadcmd, argv[1]=script
if len(args) < 2:
    raise SystemExit('Usage: svg2png.py <in.svg> <out.png> [width_px] [bg]')
inp, out = args[0], args[1]
width = int(args[2]) if len(args) > 2 else 2000
bg = args[3] if len(args) > 3 else '#ffffff'
app = QGuiApplication.instance() or QGuiApplication([])
r = QSvgRenderer(QByteArray(open(inp, 'rb').read()))
size = r.defaultSize()
w = width
h = max(1, round(w * size.height() / max(1, size.width())))
img = QImage(w, h, QImage.Format_ARGB32)
img.fill(QColor(bg))
p = QPainter(img)
p.setRenderHint(QPainter.Antialiasing, True)
r.render(p)
p.end()
img.save(out)
print(out, w, h)
