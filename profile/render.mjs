import { readFile, mkdir, writeFile, readdir, unlink } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';
import subsetFont from 'subset-font';
import * as SimpleIcons from 'simple-icons';
import { loadContent } from './content.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const readJson = async path => JSON.parse(await readFile(resolve(root, path), 'utf8'));
const config = await readJson('profile/config.json'); // look: colours and the cat's position in the photo
// Words. Stops here, before touching any card, if the file has a mistake.
const content = await loadContent(process.env.PROFILE_CONTENT ?? resolve(root, 'content.yml'), root).catch(error => {
  console.error(error.problems ? `\n${error.message}\n\nProfile giữ nguyên bản cũ.` : error);
  process.exit(1);
});
const target = process.env.PROFILE_OUT ?? root; // the editor draws its preview somewhere else
const fontBuffer = await readFile(resolve(root, 'profile/assets/JetBrainsMono-Regular.ttf'));
const outDir = resolve(target, 'profile/cards');
await mkdir(outDir, { recursive: true });
for (const file of await readdir(outDir)) if (file.endsWith('.svg')) await unlink(resolve(outDir, file));

// ---------- drawing helpers ----------
const WIDE = 840;   // about the width of a GitHub README column, so text renders at its real size
const NARROW = 400; // phones
const CHAR = 0.6;   // JetBrains Mono advance width, in em

const esc = value => String(value ?? '').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const widthOf = (value, size) => [...String(value)].length * size * CHAR;
let used = '';
const text = (x, y, value, size, fill, extra = '') => {
  used += value;
  return `<text x="${x}" y="${y}" fill="${fill}" font-size="${size}" ${extra}>${esc(value)}</text>`;
};
const rect = (x, y, w, h, fill, rx = 0, extra = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" ${extra}/>`;

function wrap(value, size, maxWidth) {
  const lines = [''];
  for (const word of value.split(/\s+/)) {
    const next = `${lines.at(-1)} ${word}`.trim();
    if (lines.at(-1) && widthOf(next, size) > maxWidth) lines.push(word);
    else lines[lines.length - 1] = next;
  }
  return lines;
}

// Brands that simple-icons does not ship.
const ownIcons = {
  windows: 'M2 2h9.5v9.5H2zM12.500 2H22v9.500h-9.500zM2 12.500h9.500V22H2zM12.500 12.500H22V22h-9.500z',
  linkedin: 'M3 2h4.500v4.500H3zM3 8.500h4.500V22H3zM10 8.500h4.300v1.900c.8-1.400 2.200-2.200 4-2.200 3.400 0 4.700 2.200 4.700 5.800v8h-4.500v-7.300c0-1.900-.5-3-1.900-3-1.500 0-2.100 1.100-2.100 3V22H10z',
  mail: 'M1 4h22v1.800l-11 7.400L1 5.800zM1 8.300l11 7.400 11-7.400V20H1z'
};
const aliases = { bash: 'gnubash', email: 'mail', windowsserver: 'windows', elk: 'elasticstack', elkstack: 'elasticstack' };
// Finds a logo by the name people write, such as "Windows Server". Undefined if there is none.
function iconFor(name) {
  const key = name.toLowerCase().replace(/[^a-z0-9]/g, '');
  const slug = aliases[key] ?? key;
  return ownIcons[slug] ?? Object.values(SimpleIcons).find(item => item?.slug === slug)?.path;
}
const drawIcon = (path, x, y, size, color) => `<svg x="${x}" y="${y}" width="${size}" height="${size}" viewBox="0 0 24 24"><path fill="${color}" d="${path}"/></svg>`;

// Draws many same-sized squares as one path per colour, which keeps the files small.
function squares(cells, step, size) {
  const byColor = new Map();
  for (const [x, y, color] of cells) byColor.set(color, `${byColor.get(color) ?? ''}M${x * step} ${y * step}h${size}v${size}h-${size}z`);
  return [...byColor].map(([color, d]) => `<path fill="${color}" d="${d}"/>`).join('');
}

// Each card is drawn four times: wide and narrow, light and dark. `draw` returns { height, body }.
const made = new Map();
const fonts = new Map();
async function fontFor(letters) {
  const key = [...new Set(letters)].sort().join('');
  if (!fonts.has(key)) fonts.set(key, (await subsetFont(fontBuffer, key, { targetFormat: 'woff2' })).toString('base64'));
  return fonts.get(key);
}
async function card(name, alt, draw, { wide = WIDE, narrow = NARROW, radius = 14 } = {}) {
  made.set(name, alt);
  for (const mode of ['light', 'dark']) for (const [size, width] of [['wide', wide], ['narrow', narrow]]) {
    used = '';
    const c = config.colors[mode];
    const { height, body } = draw(c, width, size === 'narrow');
    const font = await fontFor(used);
    await writeFile(resolve(outDir, `${name}-${size}-${mode}.svg`), `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="${esc(alt)}"><style>
@font-face{font-family:JB;src:url(data:font/woff2;base64,${font}) format('woff2')}text{font-family:JB,'JetBrains Mono',monospace}
.lid{opacity:0;animation:blink 6s steps(1) infinite}@keyframes blink{0%,94%{opacity:0}95%,98%{opacity:1}99%,100%{opacity:0}}
.cursor{animation:cursor 1.2s steps(1) infinite}@keyframes cursor{50%{opacity:0}}
@media(prefers-reduced-motion:reduce){.lid,.cursor{animation:none}}
</style><clipPath id="c"><rect width="${width}" height="${height}" rx="${radius}"/></clipPath><g clip-path="url(#c)">${rect(0, 0, width, height, c.bg)}${body}</g>${rect(.75, .75, width - 1.5, height - 1.5, 'none', radius - .75, `stroke="${c.border}" stroke-width="1.5"`)}</svg>`);
  }
}

// ---------- 1. header ----------
// The cat is cut out of the photo by colour (warm fur against a cold screen), then pixelated.
async function readCat() {
  const { photo, crop, eyes } = config.cat;
  const cols = 34, rows = Math.round(cols * crop.height / crop.width);
  const { data, info } = await sharp(resolve(root, photo)).extract(crop)
    .resize(cols, rows, { fit: 'fill' }).removeAlpha().raw().toBuffer({ resolveWithObject: true });
  const at = (x, y) => data.subarray((y * cols + x) * info.channels, (y * cols + x) * info.channels + 3);
  const warm = (x, y) => { const [r, , b] = at(x, y); return r > b + 14 && r > 50; };

  // Keep only the largest connected warm area, and fill what it encloses (eyes, nostrils).
  const flood = (starts, allowed) => {
    const seen = new Set(), queue = [...starts];
    while (queue.length) {
      const [x, y] = queue.pop(), key = y * cols + x;
      if (x < 0 || y < 0 || x >= cols || y >= rows || seen.has(key) || !allowed(x, y)) continue;
      seen.add(key);
      queue.push([x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]);
    }
    return seen;
  };
  let cat = new Set();
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
    if (cat.has(y * cols + x) || !warm(x, y)) continue;
    const area = flood([[x, y]], warm);
    if (area.size > cat.size) cat = area;
  }
  const edge = [];
  for (let x = 0; x < cols; x++) edge.push([x, 0]);
  for (let y = 0; y < rows; y++) edge.push([0, y]);
  const outside = flood(edge, (x, y) => !cat.has(y * cols + x));

  const light = (x, y) => { const [r, g, b] = at(x, y); return r * .2126 + g * .7152 + b * .0722; };
  const inside = [];
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) if (!outside.has(y * cols + x)) inside.push([x, y, light(x, y)]);
  const sorted = inside.map(cell => cell[2]).sort((a, b) => a - b);
  const low = sorted[Math.floor(sorted.length * .03)], high = sorted[Math.floor(sorted.length * .97)];
  const ramp = [0, 1, 2, 3, 4, 5, 6]; // tone numbers; each theme has its own colours for them
  const cells = inside.map(([x, y, value]) => [x, y, ramp[Math.max(0, Math.min(ramp.length - 1, Math.floor((value - low) / (high - low) * ramp.length)))]]);
  const lids = eyes.flatMap(([ex, ey]) => {
    const cx = (ex - crop.left) / crop.width * cols, cy = (ey - crop.top) / crop.height * rows;
    return cells.filter(([x, y]) => Math.abs(x + .5 - cx) < 3.6 && Math.abs(y + .5 - cy) < 2.3)
      .map(([x, y]) => [x, y, ramp[y + .5 - cy > 1 ? 1 : 5]]);
  });
  return { cols, rows, cells, lids };
}
// Any other photo is pixelated whole, without cutting anything out.
async function readPhoto(path) {
  const cols = 40, rows = 40;
  const { data } = await sharp(resolve(root, path)).rotate().resize(cols, rows, { fit: 'cover', position: 'attention' })
    .flatten({ background: '#000' }).grayscale().normalise().raw().toBuffer({ resolveWithObject: true });
  const channels = data.length / (cols * rows);
  const cells = Array.from({ length: cols * rows }, (_, i) => [i % cols, Math.floor(i / cols), Math.min(6, Math.floor(data[i * channels] / 256 * 7))]);
  return { cols, rows, cells, lids: [] };
}
const portrait = content.photo ? await readPhoto(content.photo) : await readCat();

const pixelFont = {
  A: '01110 10001 10001 11111 10001 10001 10001',
  B: '11110 10001 10001 11110 10001 10001 11110',
  C: '01111 10000 10000 10000 10000 10000 01111',
  D: '11110 10001 10001 10001 10001 10001 11110',
  E: '11111 10000 10000 11110 10000 10000 11111',
  F: '11111 10000 10000 11110 10000 10000 10000',
  G: '01111 10000 10000 10011 10001 10001 01111',
  H: '10001 10001 10001 11111 10001 10001 10001',
  I: '11111 00100 00100 00100 00100 00100 11111',
  J: '00111 00010 00010 00010 00010 10010 01100',
  K: '10001 10010 10100 11000 10100 10010 10001',
  L: '10000 10000 10000 10000 10000 10000 11111',
  M: '10001 11011 10101 10101 10001 10001 10001',
  N: '10001 11001 11001 10101 10011 10011 10001',
  O: '01110 10001 10001 10001 10001 10001 01110',
  P: '11110 10001 10001 11110 10000 10000 10000',
  Q: '01110 10001 10001 10001 10101 10010 01101',
  R: '11110 10001 10001 11110 10100 10010 10001',
  S: '01111 10000 10000 01110 00001 00001 11110',
  T: '11111 00100 00100 00100 00100 00100 00100',
  U: '10001 10001 10001 10001 10001 10001 01110',
  V: '10001 10001 10001 10001 10001 01010 00100',
  W: '10001 10001 10001 10101 10101 11011 10001',
  X: '10001 10001 01010 00100 01010 10001 10001',
  Y: '10001 10001 01010 00100 00100 00100 00100',
  Z: '11111 00001 00010 00100 01000 10000 11111'
};
function pixelWord(word, color) {
  const cells = [];
  [...word].forEach((letter, index) => {
    pixelFont[letter].split(' ').forEach((row, y) => [...row].forEach((bit, x) => { if (bit === '1') cells.push([index * 6 + x, y, color]); }));
  });
  return cells;
}

const toned = (cells, c) => cells.map(([x, y, tone]) => [x, y, c.portrait[tone]]);
await card('header', `${content.name}. ${content.roles.join('. ')}. ${content.location}.`, (c, w, narrow) => {
  const height = narrow ? 452 : 320;
  const step = narrow ? 6 : 8;
  const x = narrow ? 24 : 40;
  const cat = `<g transform="translate(${w - portrait.cols * step} ${height - portrait.rows * step})">${squares(toned(portrait.cells, c), step, step - 1)}<g class="lid">${squares(toned(portrait.lids, c), step, step - 1)}</g></g>`;
  const cell = Math.min(narrow ? 12 : 15, Math.floor((narrow ? 352 : 480) / (content.short_name.length * 6 - 1)));
  const word = `<g transform="translate(${x} ${narrow ? 28 : 36})">${squares(pixelWord(content.short_name, c.accent), cell, cell - 2)}</g>`;
  const nameSize = narrow ? 22 : 27, roleSize = narrow ? 15 : 17;
  const nameY = narrow ? 150 : 188;
  const roleY = nameY + (narrow ? 28 : 34), lead = narrow ? 22 : 26;
  const last = content.roles.length - 1;
  const roles = content.roles.map((role, i) => text(x, roleY + i * lead, role, roleSize, c.text)).join('');
  const cursor = rect(x + widthOf(content.roles[last], roleSize) + 6, roleY + last * lead - roleSize * .82, roleSize * .55, roleSize, c.accent, 0, 'class="cursor"');
  const [city, country] = content.location.split(/,\s*/);
  const place = narrow
    ? text(x, height - 46, city, 13, c.muted) + text(x, height - 26, country, 13, c.muted)
    : text(x, height - 34, content.location, 14, c.muted);
  return { height, body: cat + word + text(x, nameY, content.name, nameSize, c.text) + roles + cursor + place };
});

// ---------- 2. contact buttons ----------
for (const [index, link] of content.links.entries()) {
  const size = 15, path = iconFor(link.name), inset = path ? 44 : 18;
  const width = Math.round(widthOf(link.name, size) + inset + 18);
  await card(`link-${index + 1}`, link.name, c => ({
    height: 42,
    body: (path ? drawIcon(path, 18, 13, 16, c.accent) : '') + text(inset, 26.5, link.name, size, c.text)
  }), { wide: width, narrow: width, radius: 10 });
}

// ---------- 3. sections ----------
function drawTools(groups, c, w, narrow) {
  const columns = narrow ? [[20, w - 20]] : [[32, 404], [436, w - 32]];
  const size = 14, chipH = 34, gap = 8;
  let top = narrow ? 20 : 28, body = '';
  for (let i = 0; i < groups.length; i += columns.length) {
    let bottom = top;
    columns.forEach(([left, right], column) => {
      const group = groups[i + column];
      if (!group) return;
      body += text(left, top + 12, group.name, size, c.accent);
      let x = left, y = top + 24;
      for (const tool of group.tools) {
        const path = iconFor(tool), inset = path ? 38 : 14;
        const chipW = inset + widthOf(tool, size) + 14;
        if (x > left && x + chipW > right) { x = left; y += chipH + gap; }
        body += rect(x, y, chipW, chipH, c.chip, 8, `stroke="${c.border}"`);
        if (path) body += drawIcon(path, x + 13, y + 9, 16, c.accent);
        body += text(x + inset, y + 22, tool, size, c.text);
        x += chipW + gap;
      }
      bottom = Math.max(bottom, y + chipH);
    });
    top = bottom + (narrow ? 20 : 24);
  }
  return { height: top + (narrow ? 0 : 4), body };
}

function drawItem(item, c, w, narrow) {
  const pad = narrow ? 20 : 32, size = 14;
  const open = /^(planned|in progress|learning)$/i.test(item.status ?? ''); // not finished: hollow square
  const side = [item.time, item.status].filter(Boolean).join(' · ');
  const sideW = side ? widthOf(side, 13) + (item.status ? 18 : 0) : 0;
  // Time and status sit at the top right, or under the name when there is no room beside it.
  const beside = side && widthOf(item.name, 17) + 24 + sideW <= w - pad * 2;
  const names = wrap(item.name, 17, w - pad * 2);
  let body = '', y = 36;
  names.forEach((value, i) => { body += text(pad, y + i * 24, value, 17, c.text); });
  y += (names.length - 1) * 24;
  if (side) {
    const color = item.status && !open ? c.accent : c.muted;
    const x = beside ? w - pad - sideW : pad, sideY = beside ? 35 : (y += 24);
    if (item.status) body += rect(x, sideY - 10, 10, 10, open ? 'none' : color, 1, `stroke="${color}" stroke-width="1.5"`);
    body += text(x + (item.status ? 18 : 0), sideY, side, 13, color);
  }
  const indent = item.bullets ? 18 : 0;
  item.text.forEach((paragraph, p) => {
    y += p ? 25 : 26;
    if (item.bullets) body += rect(pad, y - 8, 6, 6, c.accent, 1);
    const lines = wrap(paragraph, size, w - pad * 2 - indent);
    lines.forEach((value, i) => { body += text(pad + indent, y + i * 20, value, size, c.muted); });
    y += (lines.length - 1) * 20;
  });
  return { height: y + 22, body };
}

for (const [s, section] of content.sections.entries()) {
  if (section.tools) {
    const alt = section.tools.map(group => `${group.name}: ${group.tools.join(', ')}`).join('. ');
    await card(`section-${s + 1}`, alt, (c, w, narrow) => drawTools(section.tools, c, w, narrow));
  } else for (const [i, item] of section.items.entries()) {
    const alt = [item.name, item.time, item.status, ...item.text].filter(Boolean).join('. ');
    await card(`section-${s + 1}-${i + 1}`, alt, (c, w, narrow) => drawItem(item, c, w, narrow));
  }
}

// ---------- 4. activity: only with real data, and only once there is something to show ----------
let github = null;
try { github = await readJson('profile/data/github.json'); } catch (error) { if (error.code !== 'ENOENT') throw error; }
const showActivity = (github?.stats.contributions ?? 0) >= config.activity.minContributions;
if (showActivity) {
  const { stats, calendar } = github;
  const days = count => `${count} day${count === 1 ? '' : 's'}`;
  const facts = [['Contributions', stats.contributions], ['Current streak', days(stats.currentStreak)], ['Longest streak', days(stats.longestStreak)]];
  await card('activity', `${stats.contributions} contributions in the last year. Longest streak: ${stats.longestStreak} days.`, (c, w, narrow) => {
    const pad = narrow ? 20 : 32, step = narrow ? 13 : 14.6;
    const weeks = Math.floor((w - pad * 2 + 2) / step);
    const first = new Date(calendar[0].date).getUTCDay();
    const placed = calendar.map((day, i) => ({ ...day, week: Math.floor((i + first) / 7), row: (i + first) % 7 }));
    const from = placed.at(-1).week - weeks + 1;
    const max = Math.max(1, ...calendar.map(day => day.contributionCount));
    const cells = placed.filter(day => day.week >= from)
      .map(day => [day.week - Math.max(0, from), day.row, c.squares[Math.ceil(day.contributionCount / max * 4)]]);
    let body = '';
    facts.forEach(([label, value], i) => {
      const x = pad + i * (w - pad * 2) / 3;
      body += text(x, 46, value, narrow ? 20 : 26, c.text) + text(x, 68, label, narrow ? 11 : 13, c.muted);
    });
    body += `<g transform="translate(${pad} 92)">${squares(cells, step, step - 2.6)}</g>`;
    return { height: Math.round(92 + step * 7 + 22), body };
  });
}

// ---------- README ----------
const picture = (name, attributes = 'width="100%"') => {
  const src = (size, mode) => `./profile/cards/${name}-${size}-${mode}.svg`;
  return `<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="${src('narrow', 'dark')}"><source media="(max-width: 600px)" srcset="${src('narrow', 'light')}"><source media="(prefers-color-scheme: dark)" srcset="${src('wide', 'dark')}"><img src="${src('wide', 'light')}" ${attributes} alt="${esc(made.get(name))}"></picture>`;
};
const linked = (url, content) => url ? `<a href="${esc(url)}">${content}</a>` : content;
const readme = [
  '<!-- Generated by profile/render.mjs. Edit content.yml, not this file. -->',
  picture('header'),
  ...content.about,
  ...(content.links.length ? [`<p>\n${content.links.map((link, i) => linked(link.url, picture(`link-${i + 1}`, 'height="42"'))).join('\n')}\n</p>`] : []),
  ...content.sections.flatMap((section, s) => [
    `### ${section.title}`,
    ...(section.tools ? [picture(`section-${s + 1}`)] : section.items.map((item, i) => linked(item.url, picture(`section-${s + 1}-${i + 1}`))))
  ]),
  ...(showActivity ? ['### Activity', picture('activity')] : [])
].join('\n\n');
await writeFile(resolve(target, 'README.md'), `${readme}\n`);

const files = (await readdir(outDir)).filter(file => file.endsWith('.svg'));
if (!process.env.PROFILE_OUT) await Promise.all(files.map(async file => sharp(await readFile(resolve(outDir, file))).png().toBuffer()));
console.log(`Rendered ${files.length} SVG files and README.md (activity card ${showActivity ? 'shown' : 'hidden'}).`);
