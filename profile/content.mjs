// Reads content.yml and checks it, so that a typing mistake gives a clear message instead of a broken profile.
import { access, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { parseDocument } from 'yaml';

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

  const content = {
    name: string(raw.name),
    short_name: string(raw.short_name).toUpperCase(),
    roles: strings(raw.roles, 'roles'),
    location: string(raw.location),
    photo: string(raw.photo),
    about: strings(raw.about, 'about'),
    links: list(raw.links, 'links').map(entry => ({ name: string(entry.name), url: link(entry.url, `links > ${string(entry.name)}`) })),
    sections: list(raw.sections, 'sections').map(section => {
      const title = string(section.title);
      if (!title) problems.push('Có một mục trong "sections" chưa có "title"');
      if (section.tools) {
        const tools = Object.entries(section.tools)
          .map(([name, tools]) => ({ name, tools: strings(tools, `${title} > ${name}`) })).filter(group => group.tools.length);
        return { title, tools };
      }
      const items = list(section.items, `${title} > items`).map(item => {
        const name = string(item.name);
        if (!name) problems.push(`Mục "${title}" có một card chưa có "name"`);
        return { name, text: Array.isArray(item.text) ? strings(item.text, `${title} > ${name} > text`) : [string(item.text)].filter(Boolean), bullets: Array.isArray(item.text), time: string(item.time), status: string(item.status), url: link(item.url, `${title} > ${name}`) };
      });
      return { title, items };
    }).filter(section => (section.tools ?? section.items).length)
  };

  if (!document.errors.length) {
    if (!content.name) problems.push('Thiếu "name"');
    if (!/^[A-Z]{1,6}$/.test(content.short_name)) problems.push('"short_name" phải có từ 1 đến 6 chữ cái A-Z, không dấu');
    if (content.roles.length < 1 || content.roles.length > 2) problems.push('"roles" cần 1 hoặc 2 dòng');
    if (content.links.some(entry => !entry.name)) problems.push('Có một link chưa có "name"');
    if (content.photo) await access(resolve(root, content.photo)).catch(() => problems.push(`Không tìm thấy ảnh "${content.photo}"`));
  }
  if (problems.length) {
    throw Object.assign(new Error(`content.yml có ${problems.length} chỗ cần sửa:\n${problems.map(problem => `  - ${problem}`).join('\n')}`), { problems });
  }
  return content;
}
