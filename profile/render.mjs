import { readFile, mkdir, writeFile, readdir, unlink } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';
import subsetFont from 'subset-font';
import * as SimpleIcons from 'simple-icons';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const config = JSON.parse(await readFile(resolve(root, 'profile/config.json'), 'utf8'));
const fontBuffer = await readFile(resolve(root, 'profile/assets/JetBrainsMono-Regular.ttf'));
const outDir = resolve(root, 'profile/cards');
await mkdir(outDir, { recursive: true });
for (const file of await readdir(outDir)) if (file.endsWith('.svg')) await unlink(resolve(outDir, file));

const esc = value => String(value ?? '').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll("'", '&apos;');
const simpleIcon = slug => Object.values(SimpleIcons).find(icon => icon && typeof icon === 'object' && icon.slug === slug && typeof icon.path === 'string');
const palette = mode => config.colors[mode];
const sampleStats = {
  commits: 28, pullRequests: 3, issues: 5, stars: 2, repositories: 1,
  contributions: 36, followers: 7, currentStreak: 4, longestStreak: 9, longestStreakEndDate: 'SAMPLE DATE'
};
const sampleLanguages = [
  { name: 'Python', color: '#3572A5', size: 46 },
  { name: 'Markdown', color: '#083fa1', size: 28 },
  { name: 'Shell', color: '#89e051', size: 16 },
  { name: 'Other', color: '#8b8b8b', size: 10 }
];

let github = null;
try { github = JSON.parse(await readFile(resolve(root, 'profile/data/github.json'), 'utf8')); }
catch { /* render the explicitly marked sample state */ }
const stats = github?.stats ?? sampleStats;
const languages = github?.languages?.length ? github.languages : sampleLanguages;
const calendar = github?.calendar ?? Array.from({ length: 371 }, (_, index) => {
  const week = Math.floor(index / 7);
  const day = index % 7;
  const contributionCount = ((week * 7 + day * 3 + 5) % 13 < 4) ? ((week + day) % 5) + 1 : 0;
  return { date: new Date(Date.UTC(2026, 0, 1 + index)).toISOString().slice(0, 10), contributionCount };
});
const isSample = !github;
const statusLabel = isSample ? 'SAMPLE DATA' : 'LIVE GITHUB DATA';

const textNodes = [];
const rect = (x, y, w, h, fill, rx = 0, extra = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" ${extra}/>`;
const line = (x1, y1, x2, y2, stroke, width = 1, extra = '') => `<path d="M${x1} ${y1}L${x2} ${y2}" fill="none" stroke="${stroke}" stroke-width="${width}" ${extra}/>`;
const text = (x, y, value, size, fill, extra = '') => {
  textNodes.push(String(value));
  return `<text x="${x}" y="${y}" fill="${fill}" font-size="${size}" ${extra}>${esc(value)}</text>`;
};
const base = (w, h, c, title, content) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(title)}"><style>
@font-face{font-family:JB;src:url(data:font/ttf;base64,%%FONT%%) format('truetype')}*{font-family:JB,'JetBrains Mono',monospace}.card{fill:${c.bg};stroke:${c.border};stroke-width:2}.ink{fill:${c.text}}.muted{fill:${c.muted}}.sq{opacity:1;animation:cycle 12s ease-in-out infinite;animation-delay:var(--delay,0s)}@keyframes cycle{0%,5%{opacity:1}8%{opacity:0}20%,84%{opacity:1}89%{opacity:0}100%{opacity:1}}.glow{animation:sweep 12s ease-in-out infinite}@keyframes sweep{0%,15%{opacity:0;transform:translateX(-90px)}28%,70%{opacity:.42}85%,100%{opacity:0;transform:translateX(720px)}}.flip{transform-box:fill-box;transform-origin:center;animation:flip 12s ease-in-out infinite;animation-delay:var(--delay,0s)}@keyframes flip{0%,6%{transform:rotateY(0deg)}10%{transform:rotateY(90deg)}22%,85%{transform:rotateY(0deg)}90%{transform:rotateY(90deg)}100%{transform:rotateY(0deg)}}@media(prefers-reduced-motion:reduce){.sq,.glow,.flip{animation:none!important;opacity:1;transform:none}}
</style>${rect(1, 1, w - 2, h - 2, c.bg, 18, `class="card"`)}${content}</svg>`;

async function saveCard(name, w, h, title, buildContent) {
  for (const mode of ['light', 'dark']) {
    textNodes.length = 0;
    const content = buildContent(palette(mode), mode);
    const glyphs = [...new Set(textNodes.join(''))].join('') || 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
    const subset = await subsetFont(fontBuffer, glyphs);
    const svg = base(w, h, palette(mode), title, content).replace('%%FONT%%', subset.toString('base64'));
    const path = resolve(outDir, `${name}-${mode}.svg`);
    await writeFile(path, svg);
  }
}

function label(c, x, y, value, size = 18, fill = c.text, extra = '') { return text(x, y, value, size, fill, extra); }
function sqCell(x, y, size, fill, index, radius = 2) {
  const delay = ((index % 160) / 160 * 1.7).toFixed(3);
  return rect(x, y, size, size, fill, radius, `class="sq" style="--delay:${delay}s"`);
}
function iconMarkup(slug, x, y, size, color) {
  const icon = simpleIcon(slug);
  if (!icon) return `<path d="M${x + size * .2} ${y + size * .5}h${size * .6}M${x + size * .5} ${y + size * .2}v${size * .6}" stroke="${color}" stroke-width="2" fill="none"/>`;
  return `<svg x="${x}" y="${y}" width="${size}" height="${size}" viewBox="0 0 24 24" aria-hidden="true"><path fill="${color}" d="${icon.path}"/></svg>`;
}
function pixelWord(word, x, y, cell, gap, fill, c) {
  const font = {
    N:['10001','11001','10101','10011','10001','10001','10001'],
    H:['10001','10001','10001','11111','10001','10001','10001'],
    A:['01110','10001','10001','11111','10001','10001','10001'],
    ' ':['00000','00000','00000','00000','00000','00000','00000']
  };
  let out = '';
  const advance = 5 * (cell + gap) + cell;
  [...word].forEach((_, letterIndex) => {
    for (let ry = 0; ry < 7; ry++) for (let rx = 0; rx < 5; rx++) {
      const seed = (letterIndex * 37 + ry * 19 + rx * 11) % 17;
      if (seed < 7) out += rect(x + letterIndex * advance + rx * (cell + gap), y + ry * (cell + gap), Math.max(4, cell - 8), Math.max(4, cell - 8), c.squares[0], 2, `opacity=".62" class="sq" style="--delay:${(seed * .09).toFixed(2)}s"`);
    }
  });
  [...word].forEach((char, letterIndex) => {
    const rows = font[char] ?? font[' '];
    rows.forEach((row, ry) => [...row].forEach((bit, rx) => {
      if (bit === '1') out += sqCell(x + letterIndex * advance + rx * (cell + gap), y + ry * (cell + gap), cell, fill, letterIndex * 35 + ry * 5 + rx, 2);
    }));
  });
  return out;
}
function wrapWords(value, maxChars) {
  const lines = [];
  let current = '';
  for (const word of String(value).split(/\s+/)) {
    const next = current ? `${current} ${word}` : word;
    if (next.length > maxChars && current) { lines.push(current); current = word; }
    else current = next;
  }
  if (current) lines.push(current);
  return lines;
}

// 1. Header: the photo itself is read by sharp and reduced to a 40×40 contribution grid.
const avatarPath = resolve(root, config.identity.photo);
const avatar = await sharp(avatarPath).resize(40, 40, { fit: 'cover', position: 'attention' }).removeAlpha().raw().toBuffer({ resolveWithObject: true });
const facePixels = [];
for (let y = 0; y < 40; y++) for (let x = 0; x < 40; x++) {
  const offset = (y * 40 + x) * avatar.info.channels;
  const [r, g, b] = avatar.data.subarray(offset, offset + 3);
  const luminance = (r * 0.2126 + g * 0.7152 + b * 0.0722) / 255;
  facePixels.push(luminance < .035 ? 0 : Math.min(5, Math.max(1, Math.ceil(luminance * 5))));
}
await saveCard('header', 1280, 420, `${config.identity.name} profile header`, (c, mode) => {
  let out = rect(18, 18, 1244, 384, c.bg, 14, `fill-opacity=".72"`);
  for (let y = 0; y < 40; y++) for (let x = 0; x < 40; x++) {
    const level = facePixels[y * 40 + x];
    if (level) out += sqCell(30 + x * 10, 10 + y * 10, 8, c.squares[mode === 'light' ? 5 - level : level - 1], y * 40 + x, 2);
  }
  out += pixelWord(config.identity.shortName.toUpperCase(), 510, 110, 22, 5, c.squares[4], c);
  out += `<rect class="glow" x="500" y="90" width="3" height="225" fill="${c.squares[4]}"/>`;
  const roleParts = config.identity.role.split(' · ');
  out += label(c, 510, 306, roleParts[0].toUpperCase(), 18, c.text);
  out += label(c, 510, 334, roleParts.slice(1).join(' · ').toUpperCase(), 18, c.text);
  out += label(c, 510, 372, config.identity.location, 15, c.muted);
  out += label(c, 510, 401, `@${config.identity.username}  ·  ${statusLabel}`, 11, c.squares[3]);
  return out;
});

// 2. Commit-message timeline.
await saveCard('about', 1280, 250, 'About and learning timeline', c => {
  let out = label(c, 36, 42, 'GIT LOG  --graph  --oneline', 18, c.squares[3]);
  out += label(c, 1242, 42, 'SOC → BLUE TEAM', 12, c.muted, 'text-anchor="end"');
  const startY = 88;
  config.about.forEach((entry, i) => {
    const y = startY + i * 39;
    out += line(54, y - 11, 54, y + 8, c.squares[2], 2);
    out += rect(50, y - 4, 8, 8, c.squares[4], 1, `class="sq" style="--delay:${(i * .12).toFixed(2)}s"`);
    const hash = [...`${entry.message}|${entry.date}`].reduce((acc, ch) => (acc * 31 + ch.charCodeAt(0)) >>> 0, 7).toString(16).padStart(7, '0').slice(-7);
    out += label(c, 75, y + 5, hash, 12, c.squares[2]);
    out += label(c, 165, y + 5, `${entry.message}${i === 0 ? '  (HEAD -> main)' : ''}`, 13, c.text);
    out += label(c, 1230, y + 5, entry.date, 11, c.muted, 'text-anchor="end"');
  });
  return out;
});

// 3. Tool grid.
await saveCard('stack', 1280, 280, 'Tools and technology stack', c => {
  let out = label(c, 36, 42, 'TOOLBOX', 18, c.squares[3]);
  out += label(c, 1242, 42, '16 TOOLS  ·  SOC FOUNDATIONS', 12, c.muted, 'text-anchor="end"');
  config.stack.forEach((tool, i) => {
    const col = i % 8, row = Math.floor(i / 8);
    const x = 28 + col * 153, y = 66 + row * 96;
    out += `<g class="flip" style="--delay:${(i * .07).toFixed(2)}s">${rect(x, y, 140, 78, c.bg, 9, `stroke="${c.border}" stroke-width="1.5"`)}${iconMarkup(tool.icon, x + 56, y + 12, 28, c.squares[3])}${label(c, x + 70, y + 63, tool.name, 11, c.text, 'text-anchor="middle"')}</g>`;
  });
  return out;
});

// 4. Stats as block towers. Live counts are used when fetched; fallback values say Sample data.
await saveCard('stats', 630, 390, 'GitHub statistics', c => {
  let out = label(c, 26, 38, 'GITHUB STATS', 17, c.squares[3]);
  out += label(c, 604, 38, statusLabel, 10, c.muted, 'text-anchor="end"');
  const items = [['COMMITS', stats.commits], ['PULL REQUESTS', stats.pullRequests], ['ISSUES', stats.issues], ['STARS', stats.stars], ['REPOS', stats.repositories]];
  items.forEach(([name, value], i) => {
    const x = 36 + i * 116;
    const blocks = Math.max(1, Math.min(6, Math.round(Math.log2(Number(value) + 1))));
    out += label(c, x + 25, 76, String(value), 17, c.text, 'text-anchor="middle"');
    for (let b = 0; b < blocks; b++) out += rect(x + 19, 144 - b * 12, 12, 9, c.squares[Math.min(4, Math.floor(b / 2) + 1)], 1, `class="sq" style="--delay:${(i * .12 + b * .08).toFixed(2)}s"`);
    out += label(c, x + 25, 164, name, 9, c.muted, 'text-anchor="middle"');
  });
  out += label(c, 28, 210, `FOLLOWERS  ${stats.followers ?? 7}`, 11, c.text);
  out += label(c, 602, 210, 'COUNTS: LAST 12 MONTHS', 9, c.muted, 'text-anchor="end"');
  return out;
});

// 5. Language composition.
await saveCard('languages', 630, 390, 'Language breakdown', c => {
  let out = label(c, 26, 38, 'LANGUAGES', 17, c.squares[3]);
  out += label(c, 604, 38, isSample ? 'SAMPLE DATA' : 'BY REPOSITORY BYTES', 10, c.muted, 'text-anchor="end"');
  const total = languages.reduce((sum, language) => sum + language.size, 0) || 1;
  const percentages = languages.slice(0, 5).map(language => ({ ...language, percent: Math.round(language.size / total * 100) }));
  if (percentages.length) percentages[0].percent += 100 - percentages.reduce((sum, language) => sum + language.percent, 0);
  const cells = 100;
  for (let i = 0; i < cells; i++) {
    const x = 28 + (i % 10) * 29, y = 66 + Math.floor(i / 10) * 26;
    let cumulative = 0, color = c.squares[0];
    for (const language of percentages) {
      cumulative += language.percent;
      if (i < cumulative) { color = language.color || c.squares[Math.min(4, Math.floor(cumulative / 20))]; break; }
    }
    out += sqCell(x, y, 20, color, i, 3);
  }
  percentages.forEach((language, i) => {
    const y = 90 + i * 43;
    out += rect(350, y - 12, 10, 10, language.color || c.squares[i + 1], 2);
    out += label(c, 372, y - 3, `${language.name}  ${language.percent}%`, 11, c.text);
  });
  return out;
});

// 6. Contribution year + streak summary.
await saveCard('streak', 1280, 350, 'Contribution calendar and streak', c => {
  let out = label(c, 36, 40, 'CONTRIBUTION YEAR', 18, c.squares[3]);
  out += label(c, 1240, 40, statusLabel, 11, c.muted, 'text-anchor="end"');
  const days = calendar.slice(-371);
  const max = Math.max(1, ...days.map(day => day.contributionCount));
  days.forEach((day, i) => {
    const x = 40 + Math.floor(i / 7) * 12, y = 70 + (i % 7) * 15;
    const level = day.contributionCount === 0 ? 0 : Math.min(4, Math.ceil(day.contributionCount / max * 4));
    out += sqCell(x, y, 10, c.squares[level], i, 2);
  });
  const summary = [
    ['TOTAL CONTRIBUTIONS', stats.contributions],
    ['CURRENT STREAK', `${stats.currentStreak} DAYS`],
    ['LONGEST STREAK', `${stats.longestStreak} DAYS`],
    ['LONGEST STREAK END', stats.longestStreakEndDate ?? '—']
  ];
  summary.forEach(([name, value], i) => {
    const y = 98 + i * 48;
    out += label(c, 760, y, name, 10, c.muted);
    out += label(c, 760, y + 20, String(value), 15, c.text);
  });
  out += label(c, 40, 215, 'LESS', 9, c.muted);
  c.squares.forEach((color, i) => { out += rect(84 + i * 17, 205, 12, 12, color, 2); });
  out += label(c, 178, 215, 'MORE', 9, c.muted);
  return out;
});

// 7. Project heading plus four independently linkable cards.
await saveCard('projects-heading', 1280, 118, 'Selected and planned projects', c => label(c, 36, 48, 'PROJECTS  /  PRACTICAL SECURITY WORK', 18, c.squares[3]) + label(c, 1240, 48, 'PLANNED ITEMS ARE LAB ROADMAPS', 11, c.muted, 'text-anchor="end"'));
for (let i = 0; i < config.projects.length; i++) {
  const project = config.projects[i];
  await saveCard(`project-${i + 1}`, 630, 240, `${project.name} project card`, c => {
    let out = label(c, 26, 38, project.name, 15, c.text);
    out += label(c, 604, 38, project.status, 9, c.squares[3], 'text-anchor="end"');
    const descriptionLines = wrapWords(project.description, 86).slice(0, 3);
    descriptionLines.forEach((description, lineIndex) => out += label(c, 26, 75 + lineIndex * 16, description, 9, c.muted));
    out += label(c, 26, 124, project.language, 10, c.squares[4]);
    project.tags.slice(0, 3).forEach((tag, j) => {
      const x = 26 + j * 150;
      out += rect(x, 155, 136, 30, c.bg, 15, `stroke="${c.border}"`);
      out += label(c, x + 68, 174, tag.toUpperCase(), 9, c.text, 'text-anchor="middle"');
    });
    return out;
  });
}

// 8. Social buttons. Missing destinations remain visibly unset and are not fake links.
for (let i = 0; i < config.links.length; i++) {
  const link = config.links[i];
  await saveCard(`link-${link.name.toLowerCase()}`, 300, 116, `${link.name} link`, c => {
    let out = rect(10, 10, 280, 96, c.bg, 14, `stroke="${c.border}" stroke-width="2"`);
    out += iconMarkup(link.icon, 34, 42, 30, c.squares[3]);
    out += label(c, 80, 55, link.name.toUpperCase(), 12, c.text);
    out += label(c, 80, 78, link.url ? 'OPEN PROFILE' : 'ADD URL IN CONFIG', 8, link.url ? c.muted : c.squares[2]);
    return out;
  });
}

// 9. Footer's build bar.
await saveCard('footer', 1280, 140, 'Profile card build status', c => {
  let out = label(c, 36, 46, '$ git push origin main', 16, c.text);
  for (let i = 0; i < 48; i++) out += sqCell(38 + i * 23, 68, 14, c.squares[Math.min(4, 1 + Math.floor(i / 12))], i, 3);
  out += label(c, 36, 115, 'Everything up-to-date', 12, c.squares[3]);
  return out;
});

const altFor = name => ({
  header: `${config.identity.name} profile header`, about: 'About me commit timeline', stack: 'Security tools and technology stack',
  stats: 'GitHub statistics; sample values are labeled', languages: 'Repository language breakdown; sample values are labeled',
  streak: 'GitHub contribution calendar and streak; sample values are labeled', 'projects-heading': 'Projects and security lab roadmap', footer: 'Profile build status'
}[name] ?? config.projects[Number(name.match(/^project-(\d+)$/)?.[1]) - 1]?.name ?? config.links.find(link => name === `link-${link.name.toLowerCase()}`)?.name + ' link' ?? name.replaceAll('-', ' '));
const picture = name => `<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="./profile/cards/${name}-dark.svg">\n  <img src="./profile/cards/${name}-light.svg" width="100%" alt="${esc(altFor(name))}">\n</picture>`;
const pair = names => `<div align="center">\n<table><tr>${names.map(name => `<td width="49%">${picture(name)}</td>`).join('')}</tr></table>\n</div>`;
const links = config.links.map(link => {
  const name = `link-${link.name.toLowerCase()}`;
  const image = picture(name);
  return link.url ? `<td width="23%"><a href="${esc(link.url)}">${image}</a></td>` : `<td width="23%">${image}</td>`;
}).join('');
const readme = [
  '<!-- Generated by profile/render.mjs. Edit profile/config.json to customize. -->',
  '<p align="center">', picture('header'), '</p>',
  '<p align="center">', picture('about'), '</p>',
  '<p align="center">', picture('stack'), '</p>',
  pair(['stats', 'languages']),
  '<p align="center">', picture('streak'), '</p>',
  '<p align="center">', picture('projects-heading'), '</p>',
  `<div align="center"><table><tr>${config.projects.slice(0, 2).map((project, i) => `<td width="49%"><a href="${esc(project.url)}">${picture(`project-${i + 1}`)}</a></td>`).join('')}</tr></table></div>`,
  `<div align="center"><table><tr>${config.projects.slice(2, 4).map((project, i) => `<td width="49%"><a href="${esc(project.url)}">${picture(`project-${i + 3}`)}</a></td>`).join('')}</tr></table></div>`,
  `<div align="center">\n<table><tr>${links}</tr></table>\n</div>`,
  '<p align="center">', picture('footer'), '</p>'
].join('\n\n');
await writeFile(resolve(root, 'README.md'), readme);
const svgFiles = (await readdir(outDir)).filter(file => file.endsWith('.svg'));
for (const file of svgFiles) await sharp(await readFile(resolve(outDir, file))).png().toBuffer();
console.log(`Rendered and validated ${svgFiles.length} light/dark SVG cards and README (${isSample ? 'sample metrics' : 'GitHub metrics'}).`);
