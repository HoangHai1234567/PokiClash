// Công cụ đọc rig bằng runtime AtomSpine (core) cho banner "Tiểu Quỷ múa rồng": chạy bằng tsx của repo AtomSpine.
//   world <anim> <t0:t1:step | t,t,...> <bone,bone>    -> JSON {"t": {"bone": [x, y, rotDeg]}}
//   frames <anim> <fps> <w> <h> <outDir> [t0] [t1]      -> PNG từng khung, khung nhìn = cửa sổ banner [0..1152] x [0..339]
//   frame <anim|-> <t> <w> <h> <out.png> [x0 y0 x1 y1] [bones]
// Gọi: node <AtomSpine>/node_modules/tsx/dist/cli.mjs cong_cu.mts <lệnh> ...  (cwd = thư mục dự án)
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';

const ATOM = process.env.ATOMSPINE_DIR ?? resolve(process.cwd(), '../../../../../../AtomSpine');
const core = await import(pathToFileURL(join(ATOM, 'packages/core/src/index.ts')).href);
const { parseProject, decodePng, encodePng, Pose, renderFrame } = core;

const dir = process.cwd();
const project = parseProject(readFileSync(join(dir, 'atomspine.json'), 'utf8'));
const images = new Map<string, any>();
function loadImages() {
  for (const im of project.images) images.set(im.name, decodePng(readFileSync(resolve(dir, im.path))));
}
const WIN = { minX: 0, minY: 0, maxX: 1152, maxY: 339 };

function times(spec: string): number[] {
  if (spec.includes(':')) {
    const [a, b, s] = spec.split(':').map(Number);
    const out: number[] = [];
    const n = Math.round((b - a) / s);
    for (let k = 0; k <= n; k++) out.push(+(a + k * s).toFixed(5));
    return out;
  }
  return spec.split(',').map(Number);
}

const [cmd, ...a] = process.argv.slice(2);
if (cmd === 'world') {
  const [anim, spec, bonesCsv] = a;
  const bones = bonesCsv.split(',');
  const pose = new Pose(project);
  const out: Record<string, Record<string, number[]>> = {};
  for (const t of times(spec)) {
    pose.setToSetup();
    if (anim !== '-') pose.apply(anim, t, { loop: false });
    pose.updateWorld();
    const row: Record<string, number[]> = {};
    for (const b of bones) {
      const m = pose.boneWorld(b);
      row[b] = [+m.x.toFixed(3), +m.y.toFixed(3), +((Math.atan2(m.c, m.a) * 180) / Math.PI).toFixed(3)];
    }
    out[String(t)] = row;
  }
  process.stdout.write(JSON.stringify(out));
} else if (cmd === 'frames') {
  loadImages();
  const [anim, fpsS, wS, hS, outDir, t0S, t1S] = a;
  const fps = Number(fpsS), w = Number(wS), h = Number(hS);
  const an = project.anims.find((x: any) => x.name === anim);
  const dur = an.dur ?? 0;
  const t0 = t0S ? Number(t0S) : 0, t1 = t1S ? Number(t1S) : dur;
  mkdirSync(outDir, { recursive: true });
  const n = Math.round((t1 - t0) * fps);
  for (let k = 0; k < n; k++) {
    const t = t0 + k / fps;
    const img = renderFrame(project, images, { anim, t, width: w, height: h, fit: WIN, padding: 0, bg: [0, 0, 0, 255] });
    writeFileSync(join(outDir, `f${String(k).padStart(4, '0')}.png`), encodePng(img, { level: 1 }));
  }
  process.stdout.write(`${n} frames\n`);
} else if (cmd === 'frame') {
  loadImages();
  const [anim, tS, wS, hS, out, x0, y0, x1, y1, bonesFlag] = a;
  const box = x0 !== undefined ? { minX: +x0, minY: +y0, maxX: +x1, maxY: +y1 } : WIN;
  const img = renderFrame(project, images, {
    anim: anim === '-' ? undefined : anim, t: Number(tS), width: Number(wS), height: Number(hS), fit: box, padding: 0,
    bg: [40, 40, 40, 255], bones: bonesFlag === 'bones', mesh: bonesFlag === 'mesh',
  });
  writeFileSync(out, encodePng(img, { level: 1 }));
} else if (cmd === 'framet') {
  // framet <anim> <t> <w> <h> <out.png>: một khung cửa sổ, nền trong suốt (ghép lên ảnh trời đủ cho ảnh tĩnh)
  loadImages();
  const [anim, tS, wS, hS, out] = a;
  const img = renderFrame(project, images, { anim, t: Number(tS), width: Number(wS), height: Number(hS), fit: WIN, padding: 0, bg: [0, 0, 0, 0] });
  writeFileSync(out, encodePng(img, { level: 6 }));
} else if (cmd === 'vis') {
  // vis <image> <out.png> <fps>: thay ảnh <image> bằng màu hồng sen đặc, dựng mọi khung của mọi clip ở cỡ cửa sổ 1152x339,
  // điểm nào từng ra hồng sen = phần ảnh đó từng lộ (ảnh trời phủ đúng cửa sổ nên điểm màn = điểm ảnh)
  loadImages();
  const [name, out, fpsS] = a;
  const src = images.get(name);
  const mag = { w: src.w, h: src.h, data: new Uint8Array(src.w * src.h * 4) };
  for (let i = 0; i < src.w * src.h; i++) { mag.data[i * 4] = 255; mag.data[i * 4 + 2] = 255; mag.data[i * 4 + 3] = 255; }
  images.set(name, mag);
  const W = 1152, H = 339, fps = Number(fpsS);
  const acc = new Uint8Array(W * H);
  let n = 0;
  for (const an of project.anims) {
    const nf = Math.round((an.dur ?? 0) * fps);
    for (let k = 0; k <= nf; k++) {
      const img = renderFrame(project, images, { anim: an.name, t: Math.min(k / fps, an.dur), width: W, height: H, fit: WIN, padding: 0, bg: [0, 0, 0, 255] });
      const d = img.data;
      for (let i = 0; i < W * H; i++) if (d[i * 4] > 200 && d[i * 4 + 1] < 60 && d[i * 4 + 2] > 200) acc[i] = 255;
      n++;
    }
  }
  const o = { w: W, h: H, data: new Uint8Array(W * H * 4) };
  for (let i = 0; i < W * H; i++) { o.data[i * 4] = o.data[i * 4 + 1] = o.data[i * 4 + 2] = acc[i]; o.data[i * 4 + 3] = 255; }
  writeFileSync(out, encodePng(o, { level: 6 }));
  process.stdout.write(`${n} frames\n`);
} else {
  process.stderr.write('usage: world|frames|frame|vis\n');
  process.exit(1);
}
