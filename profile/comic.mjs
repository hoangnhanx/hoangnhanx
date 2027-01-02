// The comic book look. Each function returns what save() in draw.mjs needs. `phone` picks the narrow layout.
import { INK, PAPER, SOFT, RED, BLUE, YELLOW, MIDDLE, widthOf, fit, wrap, round, times, ink, rect, circle, ellipse, shape, line, polygon, text, mixedLine, iconFor, logo } from './draw.mjs';

const SPACING = .5, SPACED = `letter-spacing="${SPACING}"`;
const pageSize = phone => phone ? { width: 420, radius: 14 } : { width: 840, radius: 10 };
const halftone = (id, color, step, r) => `<pattern id="${id}" width="${step}" height="${step}" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><circle cx="${step / 2}" cy="${step / 2}" r="${r}" fill="${color}"/></pattern>`;
const DOTS = halftone('dots-paper', '#eee7d2', 9, 2.6) + halftone('dots-yellow', '#ff8a00', 9, 2.6) + halftone('dots-night', '#4b3fb0', 8, 2.3) + halftone('dots-red', '#c40f2e', 10, 3.2) + halftone('dots-sky', '#0a86c8', 8, 2.4) + halftone('dots-blue', '#0d49ab', 9, 2.6);
const clip = (id, points) => `<clipPath id="${id}"><polygon points="${points.map(point => point.map(round).join(',')).join(' ')}"/></clipPath>`;
const frame = points => polygon(points, 'none', ink(5));
const rays = (cx, cy, count, color, name) => `<g class="${name}" style="transform-origin:${cx}px ${cy}px">${times(count, i => {
  const a = i / count * 2 * Math.PI, b = a + Math.PI / count;
  return shape(`M${cx} ${cy}L${round(cx + 520 * Math.cos(a))} ${round(cy + 520 * Math.sin(a))}L${round(cx + 520 * Math.cos(b))} ${round(cy + 520 * Math.sin(b))}Z`, color);
})}</g>`;
const burst = (cx, cy, count, outer, inner, fill, extra = '') => shape(`M${Array.from({ length: count * 2 }, (_, i) => {
  const angle = i / count * Math.PI - Math.PI / 2, r = i % 2 ? inner : outer * (1 + (i * 7 % 5) * .05);
  return `${round(cx + r * 1.22 * Math.cos(angle))} ${round(cy + r * Math.sin(angle))}`;
}).join('L')}Z`, fill, extra);
// A caption box as wide as its words. Shrinks the words if they do not fit in `max`.
function caption(x, y, h, value, size, max, fill = '#fff', align = 'left') {
  if (!value) return '';
  const fitted = fit('comic', value, size, max - 22, SPACING), w = widthOf('comic', value, fitted, SPACING) + 22;
  const left = align === 'middle' ? x - w / 2 : align === 'right' ? x - w : x;
  return rect(left, y, w, h, fill, 0, ink(3)) + text('comic', left + w / 2, y + h / 2 + fitted * .36, value, fitted, INK, `${MIDDLE} ${SPACED}`);
}
// Words in a speech bubble: **words** are blue and bigger. Shrinks until everything fits.
function speech(cx, top, height, max, value, size, strong, maxLines = 4) {
  const words = [];
  for (const [i, part] of value.split('**').entries()) part.split(/\s+/).filter(Boolean).forEach((word, w, run) => words.push({ word, size: i % 2 ? strong : size, fill: i % 2 ? BLUE : INK, together: i % 2 && !w ? run.length : 1 }));
  for (let scale = 1; ; scale -= .05) {
    const lines = [[]];
    const width = entries => entries.reduce((sum, entry) => sum + widthOf('comic', `${entry.word} `, entry.size * scale, SPACING), 0);
    for (const [i, entry] of words.entries()) { // blue words that belong together move to the next line together
      if (lines.at(-1).length && width([...lines.at(-1), ...words.slice(i, i + entry.together)]) > max) lines.push([entry]);
      else lines.at(-1).push(entry);
    }
    const heights = lines.map(entries => Math.max(0, ...entries.map(entry => entry.size)) * scale * 1.12), total = heights.reduce((a, b) => a + b, 0);
    if (scale > .4 && (lines.length > maxLines || total > height || lines.some(entries => width(entries) > max + 6))) continue;
    let y = top + (height - total) / 2;
    return lines.map((entries, i) => {
      y += heights[i];
      return mixedLine('comic', cx, y - heights[i] * .2, entries.map(entry => ({ ...entry, size: entry.size * scale })), `${MIDDLE} ${SPACED}`);
    }).join('');
  }
}

// ---------- the cat ----------
const FUR = '<radialGradient id="fur" cx=".42" cy=".3" r=".8"><stop offset="0" stop-color="#ffc98a"/><stop offset=".55" stop-color="#f2a55c"/><stop offset="1" stop-color="#d9772f"/></radialGradient>';
const headset = line('M52 104Q46 16 140 14Q234 16 228 104', '#fff', 13) + line('M56 92Q56 22 140 20', '#fff', 3, 'opacity=".35"') + [36, 214].map(x => rect(x, 84, 30, 52, '#e5392f', 14)).join('') + rect(41, 92, 6, 34, '#fff', 3, 'opacity=".35"') + line('M230 132Q226 164 176 162', '#fff', 6) + rect(160, 155, 24, 13, '#e5392f', 6);
const mask = `<path fill-rule="evenodd" d="M50 88Q84 70 140 86Q196 70 230 88Q226 136 180 132Q154 130 140 114Q126 130 100 132Q54 136 50 88ZM86 104a21 20 0 1 0 42 0a21 20 0 1 0 -42 0ZM152 104a21 20 0 1 0 42 0a21 20 0 1 0 -42 0Z" fill="#ffd21f" stroke="#e8452f" stroke-width="4" stroke-linejoin="round"/>`;
const graduationCap = shape('M76 66L82 18H198L204 66Q140 40 76 66Z', '#20264a', ink(4)) + shape('M140 -40L256 4L140 46L24 4Z', '#2f3a78', ink(5)) + shape('M140 -32L226 2L140 8L54 2Z', '#fff', 'opacity=".14"') + `<g class="tassel" style="transform-origin:140px 4px">${line('M140 4L232 14V58', YELLOW, 5)}${shape('M224 56H240L244 84H220Z', YELLOW, ink(3))}</g>` + circle(140, 4, 6, YELLOW, ink(2.5));
function head(extra = '') {
  const fur = '#f2a55c', stripe = '#d9772f', cream = '#fff0dc', brown = '#8a3f14';
  const ear = side => `<g class="ear${side > 0 ? ' late' : ''}" style="transform-origin:${140 + side * 52}px 52px"><g transform="translate(140 0) scale(${side} 1)">${shape('M22 46Q44 12 66 6Q78 4 80 18Q84 52 76 88Z', 'url(#fur)')}${shape('M40 46Q54 26 66 21Q72 20 72 28Q74 50 68 72Z', '#f58f86')}</g></g>`;
  const eye = side => `<g transform="translate(${140 + side * 33} 104)">${ellipse(0, 0, 20, 19, '#fff')}${circle(0, 1, 14.5, '#ffb81f')}${ellipse(0, 1, 7.5, 11.5, '#1d1420')}${circle(4.5, -4, 4, '#fff')}${circle(-4, 6, 2, '#fff', 'opacity=".8"')}<clipPath id="eye${side}"><ellipse rx="20.6" ry="19.6"/></clipPath><g clip-path="url(#eye${side})">${shape('M-23 -4Q0 -12 23 -4V-24H-23Z', '#eda05a')}</g>${line('M-21 -4Q0 -12 21 -4', brown, 3.2)}<g class="lid">${ellipse(0, 0, 23, 21, fur)}${line('M-18 4Q0 12 18 4', brown, 3.4)}</g></g>`;
  return ear(-1) + ear(1) + shape('M140 32C196 32 226 66 226 106C226 150 190 176 140 176C90 176 54 150 54 106C54 66 84 32 140 32Z', 'url(#fur)')
    + [[-16, 34, -12, 60], [0, 32, 0, 66], [16, 34, 12, 60]].map(([a, b, c, d]) => line(`M${140 + a} ${b + 3}L${140 + c} ${d}`, stripe, 8)).join('')
    + line('M60 112Q72 112 80 117M63 130Q74 128 82 131M220 112Q208 112 200 117M217 130Q206 128 198 131', stripe, 6) + ellipse(140, 142, 46, 29, cream) + ellipse(140, 124, 18, 18, cream) + eye(-1) + eye(1)
    + shape('M128 124Q140 118 152 124Q150 135 140 138Q130 135 128 124Z', '#e9655f') + ellipse(136, 125, 4, 2, '#fff', 'opacity=".6"') + line('M140 138V146M140 146Q131 156 120 150M140 146Q149 156 160 150', brown, 3)
    + line('M92 140L58 136M93 149L60 153M188 140L222 136M187 149L220 153', '#fff', 2, 'opacity=".85"') + [84, 196].map(x => ellipse(x, 138, 12, 7, '#ff8f7a', 'opacity=".45"')).join('') + ellipse(112, 48, 30, 10, '#fff', 'opacity=".22" transform="rotate(-18 112 48)"') + extra;
}
const CAT_CSS = '.lid{opacity:0;animation:lid 4.4s steps(1) infinite}@keyframes lid{0%,91%{opacity:0}92%,96%{opacity:1}97%{opacity:0}}.ear{animation:ear 5s infinite}.late{animation-delay:-1.7s}@keyframes ear{0%,86%,94%,100%{transform:none}90%{transform:rotate(-9deg)}}.nod{animation:nod 4s ease-in-out infinite}@keyframes nod{0%,30%,100%{transform:none}50%,80%{transform:rotate(-6deg) translateY(4px)}}.tassel{animation:tassel 2.4s ease-in-out infinite alternate}@keyframes tassel{from{transform:rotate(-2deg)}to{transform:rotate(3deg)}}';

export function catCard(letter, phone) {
  const light = '#ffd21f', dark = '#e8452f';
  const arm = d => line(d, dark, 34) + line(d, 'url(#suit)', 29);
  const cape = `<g class="cape" style="transform-origin:140px 180px">${shape('M92 186Q26 262 44 344Q66 330 92 342Q116 330 140 342Q164 330 188 342Q214 330 236 344Q254 262 188 186Z', '#1fa8e8')}${line('M70 322Q66 260 104 206M210 322Q214 260 176 206', '#000', 4, 'opacity=".15"')}</g>`;
  const tail = `<g class="tail" style="transform-origin:190px 290px">${line('M186 292Q240 300 244 246Q246 214 262 206', '#b85c1e', 24)}${line('M186 292Q240 300 244 246Q246 214 262 206', '#f2a55c', 19)}${line('M240 268L250 272M240 240L254 242', '#d9772f', 7)}${circle(261, 207, 9.5, '#fff0dc')}</g>`;
  const legs = [98, 144].map(x => rect(x, 272, 38, 74, '#1c2a7a', 12)).join('') + [98, 144].map(x => rect(x, 272, 10, 70, '#fff', 6, 'opacity=".12"')).join('');
  const shoes = [78, 142].map(x => shape(`M${x + 8} 352Q${x + 4} 330 ${x + 28} 330H${x + 56}Q${x + 60} 352 ${x + 60} 356H${x + 2}Q${x + 2} 352 ${x + 8} 352Z`, dark) + rect(x, 352, 62, 11, '#fff', 5) + line(`M${x + 26} 337h14M${x + 24} 343h14`, '#fff', 3)).join('');
  const body = shape('M88 204Q86 176 120 172H160Q194 176 192 204L200 284Q140 302 80 284Z', 'url(#suit)') + shape('M82 276Q140 294 199 276L200 287Q140 304 80 287Z', dark) + ellipse(140, 178, 66, 22, dark) + line('M124 186V214M156 186V210', '#fff', 3.5) + text('bold', 140, 284, letter, 15, '#fff', `${MIDDLE} opacity=".95"`);
  const arms = arm('M196 214Q216 250 188 254L106 248') + circle(100, 247, 14, '#fff0dc') + arm('M84 214Q62 252 92 260L172 244') + circle(178, 241, 15, '#fff0dc') + line('M174 234v8M181 233v8', '#e2b98f', 2.4);
  const cat = `<defs>${FUR}<linearGradient id="suit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${light}"/><stop offset="1" stop-color="${dark}"/></linearGradient></defs><g transform="translate(${phone ? 148 : 8} 16)">${ellipse(140, 363, 80, 8, '#000', 'opacity=".28" class="shadow" style="transform-origin:140px 363px"')}<g class="bob">${cape}${tail}${legs}${shoes}${body}${arms}<g class="look" style="transform-origin:140px 172px">${head(mask)}</g></g></g>`;
  return { width: phone ? 600 : 300, height: 392, scale: phone ? 1 : 230 / 300, body: cat, css: `${CAT_CSS}.cape{animation:cape 2.8s ease-in-out infinite alternate}@keyframes cape{from{transform:skewX(-3deg)}to{transform:skewX(4deg) scaleY(1.02)}}.bob{animation:bob 3s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-5px)}}.shadow{animation:shadow 3s ease-in-out infinite}@keyframes shadow{50%{transform:scaleX(.92)}}.look{animation:look 6s ease-in-out infinite}@keyframes look{0%,40%,100%{transform:none}50%,62%{transform:rotate(-5deg)}74%,88%{transform:rotate(4deg)}}.tail{animation:tail 2.4s ease-in-out infinite alternate}@keyframes tail{from{transform:rotate(-7deg)}to{transform:rotate(9deg)}}` };
}
// A photo of the owner instead of the cat, in a comic frame. Turned into a PNG by render.mjs.
export const photoCard = jpeg => ({ width: 300, height: 340, body: rect(18, 18, 272, 312, INK) + rect(10, 10, 272, 312, PAPER, 0, ink(5)) + `<image x="22" y="22" width="248" height="288" href="data:image/jpeg;base64,${jpeg}"/>` + rect(22, 22, 248, 288, 'none', 0, ink(4)) });

// ---------- scenes ----------
const suit = width => shape('M10 320Q24 180 140 166Q256 180 270 320Z', '#3f7bff', ink(width));
const laptopCat = `<g transform="translate(352 84) scale(.53)">${shape('M30 260Q36 180 140 166Q244 180 250 260Z', '#3f7bff', ink(7))}<g class="nod" style="transform-origin:140px 170px">${head(headset)}</g></g>${shape('M360 222L372 172H478L470 222Z', '#d8dcea', ink(4))}${circle(420, 197, 6, '#fff', ink(2.5))}${rect(336, 222, 140, 8, '#aab0c4', 3, ink(3))}`;
const nightScene = rect(270, 0, 310, 280, '#2b2470') + rect(270, 0, 310, 280, 'url(#dots-night)') + circle(478, 58, 20, '#fff3b0', ink(3)) + circle(486, 52, 17, '#2b2470') + rect(270, 214, 310, 70, '#8a4a2a', 0, ink(4)) + laptopCat;
function alertScene(value) {
  const size = fit('comic', value, 45, 112), eye = x => `${ellipse(x, 232, 31, 34, '#fff', ink(4))}<g class="shake">${circle(x, 234, 15, '#ffb81f', ink(2.5))}${circle(x, 234, 6.5, INK)}${circle(x + 5, 228, 3.4, '#fff')}</g>`;
  return rect(430, 0, 350, 280, RED) + rect(430, 0, 350, 280, 'url(#dots-red)') + rays(612, 96, 16, '#ff5a3a', 'back') + `<g class="boom" style="transform-origin:610px 92px">${burst(610, 92, 13, 66, 46, '#fff', ink(5))}${burst(610, 92, 13, 54, 38, YELLOW)}<g transform="rotate(-9 610 92)">${text('comic', 610, 92 + size / 3, value, size, RED, `${MIDDLE} ${ink(6)} paint-order="stroke"`)}</g></g>${rect(430, 184, 350, 100, '#f2a55c', 0, ink(5))}${line('M606 184V204M590 184L594 200M622 184L618 200', '#d9772f', 7)}${eye(562)}${eye(652)}${shape('M594 262Q607 254 620 262Q617 276 607 278Q597 276 594 262Z', '#e9655f', ink(3))}`;
}

// ---------- 1. banner: a four panel story that plays every 12 seconds ----------
export function bannerCard({ name, banner }, phone) {
  const [first, ...others] = name.split(/\s+/), rest = others.join(' ');
  const title = (x, y, size, lead, max, shift) => {
    const fitted = Math.min(fit('comic', first, size, max), fit('comic', rest || first, size, max));
    return [[shift, RED, 10], [0, '#fff', 7]].map(([d, fill, stroke]) => [first, rest].filter(Boolean).map((part, i) => text('comic', x + d, y + d + i * lead, part, fitted, fill, `${ink(stroke)} paint-order="stroke"`)).join('')).join('');
  };
  const calm = nightScene, alert = alertScene(banner.alert), blank = points => polygon(points, 'url(#dots-paper)', 'stroke="#cfc8b4" stroke-width="3" stroke-linejoin="round"');
  const p = phone
    ? { a: [[10, 10], [410, 10], [410, 254], [10, 272]], b: [[10, 268], [200, 259], [180, 446], [10, 446]], c: [[213, 258], [410, 249], [410, 446], [193, 446]], d: [[10, 459], [410, 459], [410, 590], [10, 590]] }
    : { a: [[10, 10], [342, 10], [312, 270], [10, 270]], b: [[354, 10], [520, 10], [490, 270], [324, 270]], c: [[532, 10], [690, 10], [712, 270], [502, 270]], d: [[702, 10], [830, 10], [830, 270], [724, 270]] };
  const panel = (step, key, art, over) => `<g class="p${step}"><g clip-path="url(#${key})">${art}</g>${frame(p[key])}${over}</g>`;
  const defs = `<defs>${Object.entries(p).map(([key, points]) => clip(key, points)).join('')}${DOTS}${FUR}</defs>`;
  const css = `${CAT_CSS}.turn{animation:turn 60s linear infinite}.back{animation:turn 24s linear infinite reverse}@keyframes turn{to{transform:rotate(360deg)}}.boom{animation:boom .5s ease-in-out infinite alternate}@keyframes boom{from{transform:scale(.95) rotate(-2deg)}to{transform:scale(1.05) rotate(2deg)}}.shake{animation:shake .18s linear infinite alternate}@keyframes shake{from{transform:translate(-1px,0)}to{transform:translate(1.500px,1px)}}.p1,.p2,.p3{animation:p1 12s infinite}.p2{animation-name:p2}.p3{animation-name:p3}@keyframes p1{0%,2%{opacity:0;transform:translateY(-24px)}6%,96%{opacity:1;transform:none}99%,100%{opacity:0;transform:none}}@keyframes p2{0%,13%{opacity:0;transform:translate(0,30px)}16%,96%{opacity:1;transform:none}99%,100%{opacity:0;transform:none}}@keyframes p3{0%,34%{opacity:0;transform:translateX(40px)}38%,96%{opacity:1;transform:none}99%,100%{opacity:0;transform:none}}`;
  if (phone) {
    const intro = rect(0, 0, 420, 290, YELLOW) + rays(210, 120, 14, '#ffe873', 'turn') + shape('M0 290V190Q200 240 420 180V290Z', 'url(#dots-yellow)', 'opacity=".55"') + `<g transform="rotate(-3 210 110)">${title(30, 106, 69, 70, 352, 5)}</g>` + caption(26, 195, 32, banner.question, 22, 360) + caption(26, 231, 28, banner.tagline, 18.5, 360, '#7fe0ff');
    const sky = rect(0, 450, 420, 150, '#5fd0ff') + rect(0, 500, 420, 100, 'url(#dots-sky)', 0, 'opacity=".5"') + `<g transform="translate(18 478) scale(.56)">${suit(7)}${head(headset)}</g>`;
    return { width: 420, height: 618, radius: 14, css, body: `${defs}${rect(0, 0, 420, 618, PAPER)}<g transform="translate(0 18)">${blank(p.b)}${blank(p.c)}${blank(p.d)}</g><g clip-path="url(#a)">${intro}</g>${frame(p.a)}<g transform="translate(0 18)">`
      + panel(1, 'b', `<g transform="translate(-213 252) scale(.72)">${calm}</g>`, caption(18, 276, 27, banner.calm, 18, 166, '#fff8c8')) + panel(2, 'c', `<g transform="translate(-166 236) scale(.775)">${alert}</g>`, '')
      + panel(3, 'd', sky, banner.ending && shape('M196 474H396V576H196V540L172 530L196 518Z', '#fff', ink(3.5)) + speech(296, 480, 90, 184, banner.ending, 22, 29)) + '</g>' };
  }
  const intro = rect(0, 0, 350, 280, YELLOW) + rays(176, 150, 14, '#ffe873', 'turn') + shape('M0 280V176Q160 230 350 170V280Z', 'url(#dots-yellow)', 'opacity=".55"') + `<g transform="rotate(-4 170 110)">${title(29, 102, 60, 68, 288, 4)}</g>` + caption(24, 192, 31, banner.question, 20, 282) + caption(24, 231, 28, banner.tagline, 17, 278, '#7fe0ff');
  const sky = rect(690, 0, 150, 280, '#5fd0ff') + rect(690, 120, 150, 160, 'url(#dots-sky)', 0, 'opacity=".5"') + `<g transform="translate(718 154) scale(.43)">${suit(8)}${head(headset)}</g>`;
  return { width: 840, height: 280, radius: 10, css, body: `${defs}${rect(0, 0, 840, 280, PAPER)}${blank(p.b)}${blank(p.c)}${blank(p.d)}<g clip-path="url(#a)">${intro}</g>${frame(p.a)}`
    + panel(1, 'b', calm, caption(346, 20, 27, banner.calm, 17, 160, '#fff8c8')) + panel(2, 'c', alert, '')
    + panel(3, 'd', sky, banner.ending && shape('M716 24H820V132H784L776 152L766 132H718Z', '#fff', ink(3.5)) + speech(768, 27, 102, 98, banner.ending, 17, 23)) };
}

// ---------- 2. contact buttons ----------
export function buttonCard(name, phone) {
  const path = iconFor(name), inset = path ? 42 : 18, width = Math.ceil(inset + widthOf('bold', name, 16) + 22);
  return { width: width + 4, height: 44, scale: phone ? .84 : 1, css: '.shine{animation:shine 5s ease-in-out infinite}@keyframes shine{0%,55%{transform:translateX(-60px)}90%,100%{transform:translateX(260px)}}',
    body: `<clipPath id="in"><rect x="2" y="2" width="${width - 4}" height="36"/></clipPath>${rect(5, 5, width - 2, 38, INK)}${rect(1.5, 1.5, width - 3, 37, RED, 0, ink(3))}<g clip-path="url(#in)">${shape('M0 0H24L8 40H-16Z', '#fff', 'class="shine" opacity=".3"')}</g>${path ? logo(path, 14, 11, 19, '#fff') : ''}${text('bold', inset, 25.5, name, 16, '#fff')}` };
}

// ---------- pages made of panels ----------
const LOOKS = [[YELLOW, 'dots-yellow'], [BLUE, 'dots-blue'], [RED, 'dots-red']];
const MARGIN = 10, GUTTER = 12, SLANT = 7;
// The corners of the panels in one row. The gutters between them lean left and right in turn.
function rowOf(weights, y, h, width) {
  const room = width - MARGIN * 2 - GUTTER * (weights.length - 1), total = weights.reduce((a, b) => a + b, 0);
  let x = MARGIN;
  return weights.map((weight, i) => {
    const w = room * weight / total, left = i ? (i % 2 ? SLANT : -SLANT) : 0, right = i < weights.length - 1 ? ((i + 1) % 2 ? SLANT : -SLANT) : 0;
    const cell = { x, w, y, h, inner: [x + (i ? SLANT : 0) + 14, x + w - (i < weights.length - 1 ? SLANT : 0) - 14], points: [[x + left, y], [x + w + right, y], [x + w - right, y + h], [x - left, y + h]] };
    x += w + GUTTER;
    return cell;
  });
}

// ---------- 3. numbers ----------
export function statsCard(stats, phone) {
  const { width, radius } = pageSize(phone), rows = phone && stats.length === 4 ? [stats.slice(0, 2), stats.slice(2)] : [stats], h = 138;
  let defs = '', body = '', index = 0;
  rows.forEach((row, r) => rowOf(row.map(() => 1), MARGIN + r * (h + GUTTER), h, width).forEach((cell, i) => {
    const { number, label } = row[i], id = `n${index}`, [color, dots] = LOOKS[index++ % 3], cx = round(cell.x + cell.w / 2), size = fit('comic', number, 74, cell.w - 50);
    const labels = wrap('comic', label, phone ? 17 : 19, cell.inner[1] - cell.inner[0] - 10, SPACING), boxH = labels.length * 20 + 9, boxW = Math.max(...labels.map(value => widthOf('comic', value, phone ? 17 : 19, SPACING))) + 20, top = cell.y + h - 10 - boxH;
    defs += clip(id, cell.points);
    body += `<g clip-path="url(#${id})">${rect(cell.x - 10, cell.y, cell.w + 20, h, color)}${rays(cx, cell.y + 50, 14, 'rgba(255,255,255,.22)', 'turn')}${rect(cell.x - 10, cell.y + h * .55, cell.w + 20, h * .45, `url(#${dots})`, 0, 'opacity=".55"')}</g>${frame(cell.points)}`
      + `<g class="pop" style="transform-origin:${cx}px ${round(cell.y + 50)}px;animation-delay:${round(index * .5)}s">${text('comic', cx, (cell.y + top) / 2 + size * .36, number, size, '#fff', `${MIDDLE} ${ink(9)} paint-order="stroke"`)}</g>`
      + rect(cx - boxW / 2, top, boxW, boxH, '#fff', 0, ink(3)) + labels.map((value, l) => text('comic', cx, top + 20 + l * 20, value, phone ? 17 : 19, INK, `${MIDDLE} ${SPACED}`)).join('');
  }));
  const height = MARGIN * 2 + rows.length * h + (rows.length - 1) * GUTTER;
  return { width, height, radius, css: '.turn{animation:turn 60s linear infinite}@keyframes turn{to{transform:rotate(360deg)}}.pop{animation:pop 4s ease-in-out infinite}@keyframes pop{0%,24%,100%{transform:none}8%{transform:scale(1.14) rotate(-4deg)}16%{transform:scale(.97)}}', body: `<defs>${DOTS}${defs}</defs>${rect(0, 0, width, height, PAPER)}${body}` };
}

// ---------- 4. list (skills) ----------
export function listCard(items, phone) {
  const { width, radius } = pageSize(phone), columns = phone ? 2 : Math.min(3, items.length), gap = 14, left = 14;
  const w = (width - left * 2 - 4 - gap * (columns - 1)) / columns, names = phone ? 20 : 22, details = phone ? 15 : 15;
  let y = 14, body = '', index = 0;
  for (let i = 0; i < items.length; i += columns) {
    const row = items.slice(i, i + columns).map(item => ({ title: wrap('comic', item.name, names, w - 34, SPACING), detail: item.text.flatMap(value => wrap('text', value, details, w - 34)) }));
    const h = Math.max(...row.map(({ title, detail }) => 20 + title.length * 24 + detail.length * 20));
    row.forEach(({ title, detail }, column) => {
      const x = left + column * (w + gap), [color] = LOOKS[(index + (columns === 3 ? Math.floor(index / 3) : 0)) % 3];
      body += rect(x + 4, y + 4, w, h, INK) + rect(x, y, w, h, '#fff', 0, ink(3)) + rect(x, y, 10, h, color, 0, ink(3)) + `<rect class="glint" x="${round(x + 2)}" y="${round(y + 2)}" width="6" height="14" fill="#fff" opacity="0" style="--end:${round(h - 18)}px;animation-delay:${round(index * .35)}s"/>`
        + title.map((value, l) => text('comic', x + 22, y + 29 + l * 24, value, names, INK, SPACED)).join('') + detail.map((value, l) => text('text', x + 22, y + 26 + title.length * 24 + l * 20, value, details, SOFT)).join('');
      index++;
    });
    y += h + gap;
  }
  return { width, height: round(y + 4), radius, css: '.glint{animation:glint 4s ease-in-out infinite}@keyframes glint{0%{opacity:0;transform:none}8%{opacity:.9}30%{opacity:.9;transform:translateY(var(--end))}36%,100%{opacity:0;transform:translateY(var(--end))}}', body: `<defs>${DOTS}</defs>${rect(0, 0, width, y + 4, PAPER)}${rect(0, 0, width, y + 4, 'url(#dots-paper)')}${body}` };
}

// ---------- 5. tools ----------
export function toolsCard(groups, phone) {
  const { width, radius } = pageSize(phone), size = phone ? 16 : 14.5, h = phone ? 36 : 34, right = width - 22, side = phone ? 14 : 11, gap = phone ? 10 : 8;
  const indent = phone ? 22 : 40 + Math.min(200, Math.max(...groups.map(group => widthOf('comic', group.name, 22, SPACING))));
  let y = 26, body = '', index = 0;
  for (const group of groups) {
    if (phone) { body += text('comic', 22, y + 16, group.name, fit('comic', group.name, 22, 370), RED, SPACED); y += 28; }
    else body += text('comic', 24, y + 25, group.name, fit('comic', group.name, 22, 200, SPACING), RED, SPACED);
    let x = indent;
    for (const tool of group.tools) {
      const path = iconFor(tool), inset = path ? side + 23 : side, w = inset + widthOf('text', tool, size) + side;
      if (x > indent && x + w > right) { x = indent; y += h + 10; }
      body += rect(x + 2.5, y + 2.5, w, h, INK) + `<g class="hop" style="animation-delay:${round(index * .28)}s">${rect(x, y, w, h, '#fff', 0, ink(2))}<rect class="flash" x="${round(x + 1)}" y="${y + 1}" width="${round(w - 2)}" height="${h - 2}" fill="${YELLOW}" opacity="0" style="animation-delay:${round(index++ * .28)}s"/>` + (path ? logo(path, x + side - 2, y + h / 2 - 8.5, 17, BLUE) : '') + text('text', x + inset, y + h / 2 + 5.5, tool, size, INK) + '</g>';
      x += w + gap;
    }
    y += h + (phone ? 18 : 14);
  }
  const height = y + (phone ? 6 : 10);
  // The tools jump one after another, off their own shadow.
  const css = `.hop,.flash{animation:hop ${round(Math.max(3, index * .28 + .8))}s ease-in-out infinite}.flash{animation-name:flash}@keyframes hop{0%,22%,100%{transform:none}7%{transform:translate(-3px,-7px) rotate(-.6deg)}14%{transform:translate(1px,1px)}}@keyframes flash{0%,24%,100%{opacity:0}7%,12%{opacity:1}}.hop{transform-box:fill-box;transform-origin:center}`;
  return { width, height, radius, css, body: `${rect(0, 0, width, height, PAPER)}${rect(MARGIN, MARGIN, width - MARGIN * 2, height - MARGIN * 2, 'none', 0, ink(4))}${body}` };
}

// ---------- 6. cards (experience, labs, projects, education) ----------
function scene(name, cell) {
  const cx = cell.x + cell.w / 2, bottom = cell.y + cell.h;
  const k = Math.min(1, (cell.w - 24) / 165, cell.h / 170), box = (fill, extra = '') => rect(cell.x - 10, cell.y, cell.w + 20, cell.h, fill, 0, extra);
  if (name === 'graduate') return box(YELLOW) + rays(round(cx), round(bottom - 40), 14, '#ffe873', 'turn') + box('url(#dots-yellow)', 'opacity=".25"') + `<g transform="translate(${round(cx - 140 * .68 * k)} ${round(bottom - 226 * .68 * k)}) scale(${round(68 * k) / 100})">${suit(6)}<g class="nod" style="transform-origin:140px 170px">${head(graduationCap)}</g></g>`;
  return box('#2b2470') + box('url(#dots-night)') + circle(cell.x + cell.w - 30, cell.y + 30, 14, '#fff3b0', ink(3)) + circle(cell.x + cell.w - 24, cell.y + 26, 12, '#2b2470') + rect(cell.x - 10, bottom - 26 * k, cell.w + 20, 40, '#8a4a2a', 0, ink(4)) + `<g transform="translate(${round(cx - 418 * k)} ${round(bottom - 242 * k)}) scale(${round(k * 100) / 100})">${laptopCat}</g>`;
}
export function cardsCard(section, phone) {
  const { width, radius } = pageSize(phone), items = [...section.items, ...(section.picture ? [null] : [])]; // null is the picture
  const columns = phone ? 1 : items.length === 4 ? 2 : Math.min(3, items.length), size = phone ? 17 : 15.5, lead = phone ? 24 : 22, names = phone ? 23 : 24;
  let y = MARGIN, body = '', defs = '', index = 0;
  for (let from = 0; from < items.length; from += columns) {
    const row = items.slice(from, from + columns), weights = row.map(item => row.length === 2 && columns === 2 && items.length === 2 && section.picture ? (item ? 2.5 : 1) : 1);
    const parts = rowOf(weights, 0, 0, width).map((cell, i) => {
      const item = row[i], room = cell.inner[1] - cell.inner[0];
      if (!item) return null;
      const timeW = item.time ? widthOf('comic', item.time, 17, SPACING) + 22 : 0, beside = timeW && widthOf('comic', item.name, names, SPACING) + timeW + 14 <= room;
      const title = wrap('comic', item.name, names, room, SPACING), many = item.text.length > 1;
      return { item, title, beside, band: title.length * 27 + 23, paragraphs: item.text.map(value => wrap('text', value, size, room - (many ? 20 : 0))), many };
    });
    const band = Math.max(0, ...parts.map(part => part?.band ?? 0));
    const needed = part => band + (part.item.time && !part.beside ? 36 : 0) + part.paragraphs.reduce((sum, lines) => sum + lines.length * lead + 4, 0) + (part.paragraphs.length ? 24 : 0);
    const h = Math.max(...parts.map(part => part ? needed(part) : phone ? 150 : 140));
    rowOf(weights, y, h, width).forEach((cell, i) => {
      const part = parts[i], id = `c${index}`, [left, right] = cell.inner;
      defs += clip(id, cell.points);
      if (!part) { body += `<g clip-path="url(#${id})">${scene(section.picture, cell)}</g>${frame(cell.points)}`; return; }
      const [color, dots] = LOOKS[index++ % 3];
      body += `<g clip-path="url(#${id})">${rect(cell.x - 10, y, cell.w + 20, h, '#fff')}${rect(cell.x - 10, y, cell.w + 20, band, color)}${rect(cell.x - 10, y, cell.w + 20, band, `url(#${dots})`, 0, 'opacity=".4"')}${line(`M${round(cell.x - 10)} ${y + band}H${round(cell.x + cell.w + 10)}`, INK, 4)}</g>${frame(cell.points)}`;
      const shift = (band - part.band) / 2;
      body += part.title.map((value, l) => text('comic', left, y + shift + 37 + l * 27, value, fit('comic', value, names, right - left, SPACING), '#fff', `${ink(5)} paint-order="stroke" ${SPACED}`)).join('');
      let at = y + band;
      if (part.item.time) {
        if (part.beside) body += caption(right, y + band / 2 - 14, 28, part.item.time, 17, 200, '#fff8c8', 'right');
        else { body += caption(left, at + 12, 27, part.item.time, 17, right - left, '#fff8c8'); at += 36; }
      }
      at += 10;
      for (const lines of part.paragraphs) {
        if (part.many) body += shape(`M${round(left)} ${round(at + lead / 2 - 4)}l9 6l-9 6Z`, RED);
        lines.forEach(value => { at += lead; body += text('text', left + (part.many ? 20 : 0), at - 5, value, size, SOFT); });
        at += 4;
      }
    });
    y += h + GUTTER;
  }
  const height = round(y - GUTTER + MARGIN);
  return { width, height, radius, css: `${CAT_CSS}.turn{animation:turn 60s linear infinite}@keyframes turn{to{transform:rotate(360deg)}}`, body: `<defs>${DOTS}${section.picture ? FUR : ''}${defs}</defs>${rect(0, 0, width, height, PAPER)}${body}` };
}

// ---------- 7. frames on a wall (certificates) ----------
export function framesCard(section, phone) {
  const { width, radius } = pageSize(phone), columns = phone ? 2 : 3, slotW = (width - 32) / columns, w = slotW - 24, size = phone ? 18 : 20;
  const empty = !section.items.length, items = empty ? Array(columns - (phone ? 0 : 1)).fill(null) : section.items;
  const entries = items.map(item => item && { ...item, title: wrap('comic', item.name, size, w - 40, SPACING), lines: item.text.flatMap(value => wrap('text', value, 14, w - 40)) });
  const slots = [...entries];
  if (empty || (items.length % columns)) slots.push('cat'); // the cat takes the free place
  let y = 16, body = '';
  for (let from = 0; from < slots.length; from += columns) {
    const row = slots.slice(from, from + columns), framed = row.filter(entry => entry !== 'cat');
    const h = Math.max(framed.length ? 138 : 104, ...framed.filter(Boolean).map(entry => 78 + entry.title.length * 23 + entry.lines.length * 19 + (entry.time ? 19 : 0)));
    row.forEach((entry, i) => {
      const center = 16 + slotW * i + slotW / 2, top = y + 30;
      if (entry === 'cat') {
        const alone = row.length === 1 && phone, x = alone ? width / 2 : center, catX = alone ? x - 120 : x, scale = .5;
        body += `<g transform="translate(${round(catX - 140 * scale)} ${round(top + h + 24 - 200 * scale)}) scale(${scale})">${suit(7)}<g class="nod" style="transform-origin:140px 170px">${head(headset)}</g></g>`;
        if (empty && alone) body += shape(`M${x - 30} ${top + 14}H${x + 176}V${top + 92}H${x - 30}V${top + 66}L${x - 50} ${top + 62}L${x - 30} ${top + 46}Z`, '#fff', ink(3.5)) + speech(x + 73, top + 18, 70, 184, section.when_empty, 21, 24, 3);
        else if (empty) body += shape(`M${round(x - 112)} ${top - 16}H${round(x + 112)}V${top + 44}H${round(x + 14)}L${round(x + 2)} ${top + 60}L${round(x - 10)} ${top + 44}H${round(x - 112)}Z`, '#fff', ink(3.5)) + speech(x, top - 13, 54, 204, section.when_empty, 20, 23, 2);
        return;
      }
      const x = center - w / 2, tilt = [-1.5, 1.2, -1][(from + i) % 3];
      body += `<g class="sway" style="transform-origin:${round(center)}px ${y + 8}px;animation-delay:${round(-(from + i) * .9)}s"><g transform="rotate(${tilt} ${round(center)} ${y + 8})">${line(`M${round(center - 40)} ${top}L${round(center)} ${y + 8}L${round(center + 40)} ${top}`, INK, 3)}${rect(x + 5, top + 5, w, h, '#000', 0, 'opacity=".25"')}${rect(x, top, w, h, '#ffb02e', 0, ink(4))}${rect(x + 12, top + 12, w - 24, h - 24, PAPER, 0, ink(3))}`;
      if (entry) {
        let at = top + 22;
        entry.title.forEach(value => { at += 23; body += text('comic', center, at - 3, value, fit('comic', value, size, w - 36, SPACING), INK, `${MIDDLE} ${SPACED}`); });
        entry.lines.forEach(value => { at += 19; body += text('text', center, at, value, 14, SOFT, MIDDLE); });
        if (entry.time) { at += 19; body += text('bold', center, at, entry.time, 13, BLUE, MIDDLE); }
        body += shape(`M${round(x + w - 34)} ${round(top + h - 20)}l-7 26l10 -5l6 9l4 -27Z`, '#1668e3', ink(2.5)) + burst(x + w - 28, top + h - 26, 10, 14, 11, RED, ink(2.5));
      }
      body += `</g>${circle(center, y + 8, 5, '#d8dcea', ink(2.5))}</g>`;
    });
    y += h + 48;
  }
  const height = round(y + 6), wall = [[MARGIN, MARGIN], [width - MARGIN, MARGIN], [width - MARGIN, height - MARGIN], [MARGIN, height - MARGIN]];
  return { width, height, radius, css: `${CAT_CSS}.sway{animation:sway 3.6s ease-in-out infinite alternate}@keyframes sway{from{transform:rotate(-.7deg)}to{transform:rotate(.7deg)}}`, body: `<defs>${DOTS}${FUR}${clip('wall', wall)}</defs>${rect(0, 0, width, height, PAPER)}<g clip-path="url(#wall)">${rect(0, 0, width, height, '#5fd0ff')}${rect(0, height * .55, width, height, 'url(#dots-sky)', 0, 'opacity=".4"')}${body}</g>${frame(wall)}` };
}

// ---------- 8. activity ----------
export function activityCard(facts, calendar, phone) {
  const { width, radius } = pageSize(phone), step = phone ? 14 : 15, pad = 24, weeks = Math.floor((width - pad * 2) / step), colors = ['#eee7d2', '#ffe873', YELLOW, '#ff8a00', RED];
  const first = new Date(calendar[0].date).getUTCDay(), last = Math.floor((calendar.length - 1 + first) / 7), max = Math.max(1, ...calendar.map(day => day.contributionCount));
  const body = facts.map(([label, value], i) => { const x = pad + i * (width - pad * 2) / 3; return text('comic', x, 54, value, phone ? 25 : 32, BLUE, SPACED) + text('text', x, 76, label, phone ? 13 : 14, SOFT); }).join('')
    + calendar.map((day, i) => { const column = Math.floor((i + first) / 7) - last + weeks - 1; return column < 0 ? '' : rect(pad + column * step, 96 + (i + first) % 7 * step, step - 3, step - 3, colors[Math.ceil(day.contributionCount / max * 4)]); }).join('');
  const height = 96 + step * 7 + 22;
  return { width, height, radius, body: rect(0, 0, width, height, PAPER) + rect(MARGIN, MARGIN, width - MARGIN * 2, height - MARGIN * 2, '#fff', 0, ink(4)) + body };
}
