# Shared helpers for ezdxf-based CAD preview rendering (fonts + MIF decoding).
# Portable: the workspace root is taken from CAD_WORKSPACE, the current working
# directory, or the directory above a ".cad-tools" folder holding this script.
import os, sys
from pathlib import Path

def _workspace_root():
    here = os.path.dirname(os.path.abspath(__file__))
    cands = [os.environ.get("CAD_WORKSPACE"), os.getcwd(), os.path.dirname(here)]
    for c in cands:
        if c and (os.path.isdir(os.path.join(c, ".cad-tools")) or os.path.isdir(os.path.join(c, ".oda"))):
            return c
    return cands[1] or here

ROOT = _workspace_root()
_pydeps = os.path.join(ROOT, ".cad-tools", "pydeps")
if os.path.isdir(_pydeps) and _pydeps not in sys.path:
    sys.path.insert(0, _pydeps)

try:
    from ezdxf.fonts import fonts
    from ezdxf.fonts.font_manager import CacheEntry
    from ezdxf.fonts.font_face import FontFace
    from ezdxf.lldxf.encoding import decode_mif_to_unicode, has_mif_encoding
except ModuleNotFoundError as e:  # pragma: no cover
    raise SystemExit(
        "ezdxf is not importable. Install it (pip install ezdxf fonttools) or set "
        "PYTHONPATH=<workspace>/.cad-tools/pydeps. Missing: %s" % e.name
    )


def _font_dirs():
    dirs = []
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (os.environ.get("CAD_FONTS_DIR"),
              os.path.join(ROOT, ".cad-tools", "fonts"),
              os.path.normpath(os.path.join(here, "..", "templates", "fonts")),
              "/usr/share/fonts/opentype/noto",
              "/usr/share/fonts/truetype/noto",
              "/usr/share/fonts/truetype/liberation",
              "/usr/share/fonts/truetype/dejavu",
              os.path.expanduser("~/.fonts"),
              os.path.expanduser("~/.local/share/fonts")):
        if d and os.path.isdir(d) and d not in dirs:
            dirs.append(d)
    return dirs


def setup_fonts():
    """Map common DXF font names (SimSun/SimHei/SHX/Arial/Times) onto installed
    CJK / Liberation TTF fonts so ezdxf can render Chinese text."""
    fm = fonts.font_manager
    for d in _font_dirs():
        try:
            fm.scan_folder(Path(d))
        except Exception:
            pass
    c = fm._font_cache._cache

    def first(*keys):
        for k in keys:
            e = c.get(k)
            if e is not None:
                return e
        return None

    cjk = first("notosanscjksc-regular.otf", "notosanscjksc-regular.ttc",
                "notosanscjk-regular.otf", "notosanscjk-regular.ttc",
                "notosanscjkjp-regular.ttf", "notosanscjksc-regular.ttf",
                "droidsansfallbackfull.ttf")
    if cjk is None:
        # fall back to any CJK-looking cached font
        for k, e in c.items():
            if isinstance(k, str) and ("cjk" in k or "sourcehan" in k):
                cjk = e
                break
    lsans = first("liberationsans-regular.ttf", "dejavusans.ttf")
    lserif = first("liberationserif-regular.ttf", "dejavuserif.ttf")
    latin = lsans or cjk

    def alias(entry, family, keys):
        ff = FontFace(filename=entry.font_face.filename, family=family,
                      style="Regular", weight=400, width=5)
        ce = CacheEntry(entry.file_path, ff)
        for k in keys:
            c[k.lower()] = ce
        c[("fam_" + family).lower()] = ce

    if cjk is not None:
        alias(cjk, "SimHei", ["simhei.ttf"])
        alias(cjk, "SimSun", ["simsun.ttc", "simsun.ttf"])
        alias(cjk, "宋体", ["stsong.ttf"])
        alias(cjk, "黑体", ["simhei2.ttf"])
    # AutoCAD font-linking renders Chinese inside "Arial" text, so alias Arial to the
    # CJK font (its Latin glyphs are complete as well).
    target = cjk if cjk is not None else latin
    if target is not None:
        alias(target, "Arial", ["arial.ttf"])
    # SHX engineering fonts are commonly used for Chinese text (gbenor/gbeitc with
    # the gbcbig bigfont); map them to the CJK font so glyphs exist at all.
    if target is not None:
        for shx in ("gbeitc.shx", "gbenor.shx", "simplex.shx", "tssdeng.shx",
                    "gbcbig.shx", "gbcbig", "txt.shx", "hztxt.shx", "romans.shx",
                    "gbenor", "gbeitc"):
            ff = FontFace(filename=target.font_face.filename, family="SimHei",
                          style="Regular", weight=400, width=5)
            c[shx.lower()] = CacheEntry(target.file_path, ff)
    if lserif is not None:
        alias(lserif, "Times New Roman", ["times.ttf", "times new roman.ttf"])


def decode_texts(doc):
    """Decode \\M+5XXXX (GB2312) escapes in TEXT/MTEXT/ATTRIB so they render as text."""
    def fix(e):
        try:
            if e.dxftype() == "MTEXT":
                t = e.text
                if t and has_mif_encoding(t):
                    e.text = decode_mif_to_unicode(t)
            elif e.dxftype() in ("TEXT", "ATTRIB"):
                t = e.dxf.text
                if t and has_mif_encoding(t):
                    e.dxf.text = decode_mif_to_unicode(t)
        except Exception:
            pass
    for e in doc.modelspace():
        fix(e)
    for blk in doc.blocks:
        for e in blk:
            fix(e)
