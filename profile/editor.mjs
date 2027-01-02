// The editing page. Runs only on this computer; "Update" commits content.yml and pushes it to GitHub,
// where the workflow redraws the cards.
import { createServer } from 'node:http';
import { execFile } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { basename, dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import sharp from 'sharp';
import { parseDocument } from 'yaml';
import { loadContent } from './content.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const contentFile = resolve(root, 'content.yml');
const PHOTO = 'profile/assets/me.jpg';
const REPOSITORY = 'hoangnhanx/hoangnhanx';
const token = randomBytes(24).toString('hex');
const work = await mkdtemp(resolve(tmpdir(), 'profile-editor-'));
const draftFile = resolve(work, 'content.yml');
const draftPhoto = resolve(work, 'me.jpg');
const run = promisify(execFile);
const git = async (...args) => (await run('git', args, { cwd: root, timeout: 90_000, windowsHide: true })).stdout.trim();

class Problem extends Error {} // a message meant for the person, not a bug

// Puts the form's values into the YAML file and keeps the notes at the top of it.
async function toYaml(form, photo) {
  const document = parseDocument(await readFile(contentFile, 'utf8'));
  const filled = object => Object.fromEntries(Object.entries(object).filter(([, value]) => value !== '' && value !== undefined));
  const item = ({ name, time, url, text }) => filled({ name, time, url, text: text.length > 1 ? text : text[0] });
  const values = {
    name: form.name, banner: form.banner, photo: photo || null,
    links: form.links.filter(({ name, url }) => name || url).map(({ name, url }) => ({ name, url })),
    about: form.about, stats: form.stats.filter(({ number, label }) => number || label).map(({ number, label }) => ({ number: /^\d+$/.test(number) ? Number(number) : number, label })),
    sections: form.sections.map(section => section.tools
      ? { title: section.title, tools: Object.fromEntries(section.tools.map(group => [group.name, group.tools])) }
      : { ...filled({ title: section.title, style: section.style, picture: section.picture, when_empty: section.when_empty }), items: section.items.map(item).filter(entry => Object.keys(entry).length) })
  };
  const notes = (document.get('sections')?.items ?? []).map(section => [section.get('title'), section.commentBefore, section.spaceBefore]);
  for (const [key, value] of Object.entries(values)) {
    const old = document.get(key, true), node = document.createNode(value);
    if (old?.comment) node.comment = old.comment;
    if (old?.commentBefore) node.commentBefore = old.commentBefore;
    if (old?.spaceBefore) node.spaceBefore = true;
    document.set(key, node);
  }
  for (const section of document.get('sections').items) {
    const note = notes.find(([title]) => title === section.get('title'));
    if (note) section.commentBefore = note[1]; // the help written above a section
    section.spaceBefore = note?.[2] ?? true;
    for (const group of section.get('tools')?.items ?? []) group.value.flow = true;
  }
  return document.toString({ lineWidth: 0, nullStr: '', flowCollectionPadding: false });
}

// Saves an uploaded picture again as a small JPEG, which also drops the location data phones add.
async function savePhoto(dataUrl, file) {
  try {
    await sharp(Buffer.from(dataUrl.split(',')[1], 'base64')).rotate().resize(800, 800, { fit: 'inside', withoutEnlargement: true }).jpeg({ quality: 88 }).toFile(file);
  } catch { throw new Problem('Không đọc được ảnh này. Hãy dùng ảnh JPG hoặc PNG.'); }
}

async function check(file) {
  try { return await loadContent(file, root); }
  catch (error) { throw error.problems ? new Problem(error.problems.join('\n')) : error; }
}

async function preview({ form, newPhoto }) {
  if (newPhoto) await savePhoto(newPhoto, draftPhoto);
  await writeFile(draftFile, await toYaml(form, newPhoto ? draftPhoto : form.photo));
  await check(draftFile);
  await run(process.execPath, [resolve(root, 'profile/render.mjs')], { cwd: root, windowsHide: true, env: { ...process.env, PROFILE_CONTENT: draftFile, PROFILE_OUT: work } });
  const stamp = Date.now();
  return { html: toHtml(await readFile(resolve(work, 'README.md'), 'utf8')).replaceAll('./profile/cards/', `/cards/${stamp}/`) };
}

const toHtml = markdown => markdown.split(/\n{2,}/).map(block => {
  const bold = value => value.replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
  if (block.startsWith('## ')) return `<h2>${block.slice(3)}</h2>`;
  if (block.startsWith('- ')) return `<ul>${block.split('\n').map(entry => `<li>${bold(entry.slice(2))}</li>`).join('')}</ul>`;
  if (/^<(br|!--)/.test(block)) return block;
  return `<p>${bold(block)}</p>`;
}).join('\n');

const showAt = async (commit, path) => { try { return await git('show', `${commit}:${path}`); } catch { return null; } };

async function publish({ form, newPhoto }) {
  if (await git('branch', '--show-current') !== 'main') throw new Problem('Thư mục này đang không ở nhánh main nên mình không dám đẩy.');
  try { await git('fetch', 'origin', 'main'); }
  catch { throw new Problem('Không kết nối được GitHub. Kiểm tra mạng rồi bấm Update lại.'); }
  const online = await showAt('origin/main', 'content.yml');
  if (online === null) throw new Problem('Bản profile mới chưa được đẩy lên GitHub lần đầu, nên chưa Update được.');
  if (online !== await showAt('HEAD', 'content.yml') && await git('rev-list', '--count', 'HEAD..origin/main') !== '0') {
    throw new Problem('Nội dung trên GitHub vừa được sửa ở chỗ khác. Chép lại phần bạn đang viết, đóng trang này rồi mở lại để lấy bản mới.');
  }

  const text = await toYaml(form, newPhoto ? PHOTO : form.photo);
  await writeFile(draftFile, newPhoto ? await toYaml(form, draftPhoto) : text);
  if (newPhoto) await savePhoto(newPhoto, draftPhoto);
  const wanted = await check(draftFile);
  const same = !newPhoto && JSON.stringify(wanted) === JSON.stringify(await check(contentFile));
  const paths = ['content.yml'];
  if (newPhoto) { await savePhoto(newPhoto, resolve(root, PHOTO)); paths.push(PHOTO); }
  if (!same) await writeFile(contentFile, text);

  await git('add', '--', ...paths);
  const changed = await git('status', '--porcelain', '--', ...paths);
  if (changed) await git('commit', '-m', 'Update profile content', '--', ...paths);
  else if (await git('rev-list', '--count', 'origin/main..HEAD') === '0') return { unchanged: true };
  try {
    await git('pull', '--rebase', '--autostash', 'origin', 'main');
    await git('push', 'origin', 'main');
  } catch (error) {
    await git('rebase', '--abort').catch(() => {});
    console.error(error.stderr || error);
    throw new Problem('Đã lưu trên máy nhưng chưa đẩy lên GitHub được. Kiểm tra mạng rồi bấm Update lại.');
  }
  return { commit: await git('rev-parse', 'HEAD'), photo: newPhoto ? PHOTO : form.photo };
}

// Asks GitHub whether the cards for this commit have been drawn.
async function progress({ commit }) {
  if (!/^[0-9a-f]{40}$/.test(commit)) throw new Problem('Sai mã commit.');
  const response = await fetch(`https://api.github.com/repos/${REPOSITORY}/actions/workflows/profile-cards.yml/runs?head_sha=${commit}`, { headers: { 'User-Agent': 'profile-editor' } });
  if (!response.ok) return { state: 'unknown' };
  const [latest] = (await response.json()).workflow_runs;
  if (latest?.status !== 'completed') return { state: 'running' };
  return { state: latest.conclusion === 'success' ? 'done' : 'failed', url: latest.html_url };
}

const actions = { preview, publish, progress };
let queue = Promise.resolve(); // one at a time: they share files

const server = createServer(async (request, response) => {
  const send = (status, body, type = 'application/json') => {
    response.writeHead(status, { 'content-type': type === 'image/png' ? type : `${type}; charset=utf-8`, 'cache-control': 'no-store', 'x-frame-options': 'SAMEORIGIN' });
    response.end(type === 'application/json' ? JSON.stringify(body) : body);
  };
  const host = `127.0.0.1:${server.address().port}`;
  try {
    if (request.headers.host !== host) return send(403, { error: 'Forbidden' });
    const { pathname } = new URL(request.url, `http://${host}`);
    if (request.method === 'GET' && pathname === '/') {
      const content = await check(contentFile);
      const data = JSON.stringify({ token, content }).replaceAll('<', '\\u003c');
      return send(200, (await readFile(resolve(root, 'profile/editor.html'), 'utf8')).replace('"%%DATA%%"', () => data), 'text/html');
    }
    if (request.method === 'GET' && pathname.startsWith('/cards/')) {
      return send(200, await readFile(resolve(work, 'profile/cards', basename(pathname))), pathname.endsWith('.png') ? 'image/png' : 'image/svg+xml');
    }
    const action = request.method === 'POST' && pathname.startsWith('/api/') && Object.hasOwn(actions, pathname.slice(5)) && actions[pathname.slice(5)];
    if (!action) return send(404, { error: 'Not found' });
    // The token is only known to our own page, so no other website can press "Update".
    if (request.headers['x-editor-token'] !== token) return send(403, { error: 'Trang này đã cũ. Hãy đóng và mở lại.' });
    const chunks = [];
    let size = 0;
    for await (const chunk of request) {
      if ((size += chunk.length) > 30e6) return send(413, { error: 'Ảnh quá lớn, tối đa khoảng 20 MB.' });
      chunks.push(chunk);
    }
    const body = JSON.parse(Buffer.concat(chunks));
    const result = queue.then(() => action(body));
    queue = result.catch(() => {});
    send(200, await result);
  } catch (error) {
    if (!(error instanceof Problem)) console.error(error);
    const message = error instanceof Problem ? error.message : `Có lỗi: ${error.message.split('\n')[0]}`;
    if (request.method === 'GET') send(500, message, 'text/plain');
    else send(400, { error: message });
  }
});

// Start from what is on GitHub now. Without a connection, work with what is here.
try { await git('pull', '--ff-only', '--autostash', 'origin', 'main'); }
catch { console.log('Chưa lấy được bản mới nhất từ GitHub, đang dùng bản trên máy.'); }

server.listen(Number(process.env.PORT || 0), '127.0.0.1', () => {
  const url = `http://127.0.0.1:${server.address().port}/`;
  console.log(`\n  Trang sửa profile: ${url}\n  Sửa xong thì đóng cửa sổ này.\n`);
  if (!process.env.NO_OPEN && process.platform === 'win32') execFile('explorer.exe', [url], () => {});
});
process.on('SIGINT', async () => { await rm(work, { recursive: true, force: true }); process.exit(); });
