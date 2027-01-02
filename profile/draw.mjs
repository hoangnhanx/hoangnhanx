// Drawing helpers: shapes, text that is measured before it is placed, and saving one SVG with its fonts inside.
import { readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import subsetFont from 'subset-font';
import * as SimpleIcons from 'simple-icons';

const assets = resolve(dirname(fileURLToPath(import.meta.url)), 'assets');
export const INK = '#14121c', PAPER = '#fffdf4', SOFT = '#4a4658', RED = '#e5281f', BLUE = '#1668e3', YELLOW = '#ffd21f';

// ---------- fonts ----------
const fonts = {};
for (const [name, file] of [['comic', 'Bangers.ttf'], ['text', 'BeVietnamPro-Medium.ttf'], ['bold', 'BeVietnamPro-ExtraBold.ttf']]) {
  const buffer = await readFile(resolve(assets, file));
  fonts[name] = { buffer, width: readWidths(buffer), subsets: new Map() };
}

// Reads how wide each letter is from the font file, so that text can be wrapped and shrunk to fit.
function readWidths(buffer) {
  const u16 = at => buffer.readUInt16BE(at), u32 = at => buffer.readUInt32BE(at);
  const table = {};
  for (let i = 0; i < u16(4); i++) table[buffer.toString('latin1', 12 + i * 16, 16 + i * 16)] = u32(20 + i * 16);
  const em = u16(table.head + 18), metrics = u16(table.hhea + 34);
  let map;
  for (let i = 0; i < u16(table.cmap + 2); i++) {
    const at = table.cmap + u32(table.cmap + 8 + i * 8);
    if (u16(at) === 4) map = at;
  }
  const count = u16(map + 6) / 2, ends = map + 14, starts = ends + count * 2 + 2, deltas = starts + count * 2, offsets = deltas + count * 2;
  const glyph = code => {
    for (let i = 0; i < count; i++) {
      if (code > u16(ends + i * 2)) continue;
      const start = u16(starts + i * 2), delta = u16(deltas + i * 2), offset = u16(offsets + i * 2);
      if (code < start) return 0;
      if (!offset) return (code + delta) & 0xffff;
      const found = u16(offsets + i * 2 + offset + (code - start) * 2);
      return found ? (found + delta) & 0xffff : 0;
    }
    return 0;
  };
  return letter => {
    const code = letter.codePointAt(0), id = code > 0xffff ? 0 : glyph(code);
    return id ? u16(table.hmtx + Math.min(id, metrics - 1) * 4) / em : 1.2; // not in the font: probably an emoji
  };
}

export const widthOf = (font, value, size, spacing = 0) => [...String(value)].reduce((sum, letter) => sum + fonts[font].width(letter) * size + spacing, 0);
export const fit = (font, value, size, max, spacing = 0) => Math.min(size, round(size * max / Math.max(1, widthOf(font, value, size, spacing))));
export function wrap(font, value, size, max, spacing = 0) {
  const lines = [''];
  for (const word of String(value).split(/\s+/)) {
    const next = `${lines.at(-1)} ${word}`.trim();
    if (lines.at(-1) && widthOf(font, next, size, spacing) > max) lines.push(word);
    else lines[lines.length - 1] = next;
  }
  return lines;
}

// ---------- shapes ----------
export const round = value => Math.round(value * 10) / 10;
export const times = (count, draw) => Array.from({ length: count }, (_, i) => draw(i)).join('');
export const escape = value => String(value ?? '').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
export const ink = width => `stroke="${INK}" stroke-width="${width}" stroke-linejoin="round"`;
export const MIDDLE = 'text-anchor="middle"';
export const rect = (x, y, w, h, fill, rx = 0, extra = '') => `<rect x="${round(x)}" y="${round(y)}" width="${round(w)}" height="${round(h)}" fill="${fill}"${rx ? ` rx="${rx}"` : ''} ${extra}/>`;
export const circle = (x, y, r, fill, extra = '') => `<circle cx="${round(x)}" cy="${round(y)}" r="${round(r)}" fill="${fill}" ${extra}/>`;
export const ellipse = (x, y, rx, ry, fill, extra = '') => `<ellipse cx="${round(x)}" cy="${round(y)}" rx="${round(rx)}" ry="${round(ry)}" fill="${fill}" ${extra}/>`;
export const shape = (d, fill, extra = '') => `<path d="${d}" fill="${fill}" ${extra}/>`;
export const line = (d, color, width = 2, extra = '') => `<path d="${d}" fill="none" stroke="${color}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round" ${extra}/>`;
export const polygon = (points, fill, extra = '') => `<polygon points="${points.map(point => point.map(round).join(',')).join(' ')}" fill="${fill}" ${extra}/>`;

let used = {};
const use = (font, value) => { used[font] = (used[font] ?? '') + value; };
export function text(font, x, y, value, size, fill, extra = '') {
  use(font, value);
  return `<text font-family="${font}" x="${round(x)}" y="${round(y)}" font-size="${round(size)}" fill="${fill}" ${extra}>${escape(value)}</text>`;
}
// A line made of words in two styles: [{ word, size, fill }].
export function mixedLine(font, x, y, words, extra = '') {
  use(font, `${words.map(entry => entry.word).join(' ')} `);
  return `<text font-family="${font}" x="${round(x)}" y="${round(y)}" ${extra}>${words.map(({ word, size, fill }) => `<tspan font-size="${round(size)}" fill="${fill}">${escape(word)}</tspan>`).join(' ')}</text>`;
}

// ---------- logos ----------
const ownIcons = { // brands that simple-icons does not ship
  windows: 'M2 2h9.500v9.500H2zM12.500 2H22v9.500h-9.500zM2 12.500h9.500V22H2zM12.500 12.500H22V22h-9.500z',
  linkedin: 'M3 2h4.500v4.500H3zM3 8.500h4.500V22H3zM10 8.500h4.300v1.900c.8-1.400 2.200-2.200 4-2.200 3.400 0 4.700 2.200 4.700 5.800v8h-4.500v-7.300c0-1.900-.5-3-1.900-3-1.500 0-2.100 1.100-2.100 3V22H10z',
  mail: 'M1 4h22v1.800l-11 7.400L1 5.800zM1 8.300l11 7.400 11-7.400V20H1z'
};
const aliases = { bash: 'gnubash', email: 'mail', windowsserver: 'windows', elk: 'elasticstack', elkstack: 'elasticstack' };
export function iconFor(name) { // undefined if there is no logo with this name
  const key = name.toLowerCase().replace(/[^a-z0-9]/g, '');
  const slug = aliases[key] ?? key;
  return ownIcons[slug] ?? Object.values(SimpleIcons).find(item => item?.slug === slug)?.path;
}
export const logo = (path, x, y, size, color) => `<svg x="${round(x)}" y="${round(y)}" width="${size}" height="${size}" viewBox="0 0 24 24"><path fill="${color}" d="${path}"/></svg>`;

// ---------- saving ----------
async function fontFace(name, letters) {
  const { buffer, subsets } = fonts[name], key = [...new Set(letters)].sort().join('');
  if (!subsets.has(key)) subsets.set(key, (await subsetFont(buffer, key, { targetFormat: 'woff2' })).toString('base64'));
  return `@font-face{font-family:${name};src:url(data:font/woff2;base64,${subsets.get(key)}) format('woff2')}`;
}
// `draw` returns { width, height, body, css, radius }. `scale` only changes the size it is shown at.
export async function save(file, alt, draw) {
  used = {};
  const { width, height, body, css = '', radius = 0, scale = 1 } = draw();
  const letters = used;
  const faces = await Promise.all(Object.entries(letters).map(([name, value]) => fontFace(name, value)));
  const clipped = radius ? `<clipPath id="page"><rect width="${width}" height="${height}" rx="${radius}"/></clipPath><g clip-path="url(#page)">${body}</g>` : body;
  await writeFile(file, `<svg xmlns="http://www.w3.org/2000/svg" width="${round(width * scale)}" height="${round(height * scale)}" viewBox="0 0 ${width} ${height}" role="img" aria-label="${escape(alt)}"><style>${faces.join('')}${css}@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>${clipped}</svg>`);
}
