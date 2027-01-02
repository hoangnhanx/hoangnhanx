// Reads content.yml and checks it, so that a typing mistake gives a clear message instead of a broken profile.
import { access, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { parseDocument } from 'yaml';

export const STYLES = ['cards', 'list', 'frames']; // how a section with "items" is drawn
export const PICTURES = ['laptop', 'graduate'];
const COUNTED = ['skills', 'tools', 'certificates']; // numbers that are counted from the sections

export async function loadContent(file, root) {
  const problems = [];
  const document = parseDocument(await readFile(file, 'utf8'));
  for (const error of document.errors) problems.push(`Dòng ${error.linePos?.[0].line ?? '?'}: viết sai cú pháp. ${error.message.split('\n')[0]}`);
  const raw = problems.length ? {} : document.toJS() ?? {};

  const string = value => value === null || value === undefined ? '' : String(value).trim();
  const list = (value, where) => {
    if (value === null || value === undefined) return [];
    if (Array.isArray(value)) return value.filter(entry => entry !== null);
    problems.push(`"${where}" phải là danh sách, mỗi dòng bắt đầu bằng dấu -`);
    return [];
  };
  const strings = (value, where) => list(value, where).map(entry => {
    if (typeof entry === 'object') problems.push(`"${where}": có câu chứa dấu hai chấm, hãy đặt cả câu trong "ngoặc kép"`);
    return string(entry);
  }).filter(Boolean);
  const link = (value, where) => {
    const url = string(value);
    if (url && !/^(https?:\/\/|mailto:)/.test(url)) problems.push(`${where}: link phải bắt đầu bằng https:// hoặc mailto:`);
    return url;
  };
  const choice = (value, allowed, where) => {
    const chosen = string(value);
    if (chosen && !allowed.includes(chosen)) problems.push(`${where}: "${chosen}" không dùng được, hãy chọn ${allowed.join(', ')}`);
    return chosen;
  };

  const banner = raw.banner ?? {};
  const content = {
    name: string(raw.name),
    banner: Object.fromEntries(['question', 'tagline', 'calm', 'alert', 'ending'].map(key => [key, string(banner[key])])),
    photo: string(raw.photo),
    links: list(raw.links, 'links').map(entry => ({ name: string(entry.name), url: link(entry.url, `links > ${string(entry.name)}`) })),
    about: strings(raw.about, 'about'),
    stats: list(raw.stats, 'stats').map(entry => ({ number: string(entry.number), label: string(entry.label) })),
    sections: list(raw.sections, 'sections').map(section => {
      const title = string(section.title), when_empty = string(section.when_empty);
      if (!title) problems.push('Có một mục trong "sections" chưa có "title"');
      if (section.tools) {
        const tools = Object.entries(section.tools)
          .map(([name, tools]) => ({ name, tools: strings(tools, `${title} > ${name}`) })).filter(group => group.tools.length);
        return { title, tools };
      }
      const items = list(section.items, `${title} > items`).map(item => ({
        name: string(item.name), text: Array.isArray(item.text) ? strings(item.text, `${title} > ${string(item.name)} > text`) : [string(item.text)].filter(Boolean),
        time: string(item.time), url: link(item.url, `${title} > ${string(item.name)}`)
      })).filter(item => item.name || item.text.length || item.time || item.url); // a card left completely empty is not a mistake
      if (items.some(item => !item.name)) problems.push(`Mục "${title}" có một card chưa có "name"`);
      return { title, style: choice(section.style, STYLES, `${title} > style`) || 'cards', picture: choice(section.picture, PICTURES, `${title} > picture`), when_empty, items };
    })
  };

  if (!document.errors.length) {
    if (!content.name) problems.push('Thiếu "name"');
    if (content.links.some(entry => entry.url && !entry.name)) problems.push('Có một link chưa có "name"');
    if (content.stats.length > 4) problems.push('"stats" chỉ chứa được tối đa 4 con số');
    for (const entry of content.stats) {
      if (Boolean(entry.number) !== Boolean(entry.label)) problems.push('"stats": mỗi dòng cần cả "number" và "label"');
      else if (!/^\d{1,4}\+?$/.test(entry.number) && entry.number && !COUNTED.includes(entry.number)) problems.push(`"stats": "${entry.number}" phải là một số, hoặc ${COUNTED.join(', ')} để tự đếm`);
    }
    if (content.photo) await access(resolve(root, content.photo)).catch(() => problems.push(`Không tìm thấy ảnh "${content.photo}"`));
  }
  if (problems.length) {
    throw Object.assign(new Error(`content.yml có ${problems.length} chỗ cần sửa:\n${problems.map(problem => `  - ${problem}`).join('\n')}`), { problems });
  }
  return content;
}

// What a visitor sees: empty parts are left out, and counted numbers are filled in.
export function visible(content) {
  const has = section => section.tools?.length || section.items?.length;
  const count = {
    skills: content.sections.filter(section => section.style === 'list').reduce((sum, section) => sum + section.items.length, 0),
    tools: content.sections.reduce((sum, section) => sum + (section.tools ?? []).reduce((all, group) => all + group.tools.length, 0), 0),
    certificates: content.sections.filter(section => section.style === 'frames').reduce((sum, section) => sum + section.items.length, 0)
  };
  return {
    ...content,
    links: content.links.filter(link => link.url),
    stats: content.stats.filter(entry => entry.number).map(entry => ({ number: String(count[entry.number] ?? entry.number), label: count[entry.number] === 1 ? entry.label.replace(/s$/, '') : entry.label })).filter(entry => entry.number !== '0'),
    sections: content.sections.filter(section => has(section) || (section.style === 'frames' && section.when_empty))
  };
}
