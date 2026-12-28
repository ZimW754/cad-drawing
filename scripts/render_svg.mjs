// Render a DXF to SVG with acad-ts (TEXT/MTEXT, dimensions, blocks, hatches...).
// Usage: node render_svg.mjs <in.dxf> <out.svg>
// Requires @node-projects/acad-ts (npm install @node-projects/acad-ts), found via
// normal resolution from the workspace root, or ACAD_TS_PATH.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

async function loadAcadTs() {
  try {
    return await import('@node-projects/acad-ts');
  } catch {}
  const dirs = [];
  if (process.env.ACAD_TS_PATH) dirs.push(process.env.ACAD_TS_PATH);
  for (const base of [process.env.CAD_WORKSPACE, process.cwd()]) {
    if (base) dirs.push(path.join(base, 'node_modules', '@node-projects', 'acad-ts'));
  }
  for (const dir of dirs) {
    try {
      const pkg = JSON.parse(fs.readFileSync(path.join(dir, 'package.json'), 'utf8'));
      const entry = path.resolve(dir, pkg.main || pkg.module || 'dist/index.js');
      return await import(pathToFileURL(entry).href);
    } catch {}
  }
  throw new Error('Cannot find @node-projects/acad-ts. Run: npm install @node-projects/acad-ts (or set ACAD_TS_PATH).');
}

const { DxfReader, SvgWriter, Color } = await loadAcadTs();
const [inp, out] = process.argv.slice(2);
if (!inp || !out) throw new Error('Usage: node render_svg.mjs <in.dxf> <out.svg>');
const buf = fs.readFileSync(inp);
const doc = DxfReader.readFromStream(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength));
if (!doc) throw new Error('read failed');
// acad-ts SVG writer reads solid.color directly; resolve ByLayer/ByBlock first.
for (const e of doc.modelSpace.entities) {
  try { const c = e.getActiveColor?.(); if (c && e.color && (e.color.index === 256 || e.color.index === 0)) e.color = c; } catch {}
}
let chunks = [];
const writer = new SvgWriter({ write(v) { chunks.push(v); } }, doc);
writer.configuration.backgroundColor = new Color(255, 255, 255);
writer.write();
let svg = '';
try { svg = writer._writer?.getOutput?.() ?? ''; } catch {}
if (!svg) throw new Error('empty svg output');
// SvgXmlWriter 根节点带 scale(1,-1)，getOutput 的 viewBox 需要按 -(y+h) 校正 y 区间，否则上半部分被裁。
svg = svg.replace(/viewBox="([^"]+)"/, (m, vb) => {
  const [x, y, w, h] = vb.trim().split(/\s+/).map(Number);
  return `viewBox="${x} ${-(y + h)} ${w} ${h}"`;
});
// 清理隐藏的 tspan（QtSvg 会错误显示成句点）
svg = svg.replace(/<tspan[^>]*visibility="hidden"[^>]*>[\s\S]*?<\/tspan>/g, '');
// 预览：取消 non-scaling-stroke，并把 mm 线宽换成屏幕可见的 user units
svg = svg.replace(/\s*vector-effect="non-scaling-stroke"/g, '');
svg = svg.replace(/stroke-width="([0-9.]+)mm"/g, (m, mm) => `stroke-width="${Math.max(5, Number(mm) * 24).toFixed(1)}"`);
fs.writeFileSync(out, svg);
console.log(out, svg.length);
