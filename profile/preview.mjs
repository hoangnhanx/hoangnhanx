import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { resolve, extname, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(fileURLToPath(new URL('..', import.meta.url)));
const port = Number(process.env.PORT || 4173);
const fullNames = ['header', 'about', 'stack', 'streak', 'projects-heading', 'footer'];
const title = name => ({
  header: 'Header', about: 'About me', stack: 'Stack', stats: 'Stats', languages: 'Languages',
  streak: 'Contribution year', 'projects-heading': 'Projects heading', footer: 'Footer',
  'project-1': 'SOC Log Triage Notes', 'project-2': 'Network Analysis Lab',
  'project-3': 'Blue Team Detection Lab', 'project-4': 'Python Security Utilities',
  'link-github': 'GitHub', 'link-linkedin': 'LinkedIn', 'link-email': 'Email'
}[name] || name);
const image = (name, mode) => `<figure><figcaption>${title(name)}</figcaption><img src="/profile/cards/${name}-${mode}.svg" alt="${title(name)} ${mode} card"></figure>`;
const layout = mode => [
  ...fullNames.slice(0, 3).map(name => image(name, mode)),
  `<div class="pair">${image('stats', mode)}${image('languages', mode)}</div>`,
  image('streak', mode), image('projects-heading', mode),
  `<div class="pair">${image('project-1', mode)}${image('project-2', mode)}</div>`,
  `<div class="pair">${image('project-3', mode)}${image('project-4', mode)}</div>`,
  `<div class="links">${['link-github', 'link-linkedin', 'link-email'].map(name => image(name, mode)).join('')}</div>`,
  image('footer', mode)
].join('\n');
const page = `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Profile cards preview</title><style>
*{box-sizing:border-box}body{margin:0;background:#e9e3df;color:#1e0b0c;font:14px system-ui,sans-serif}.mode{padding:32px 20px 52px}.mode.dark{background:#0b0909;color:#fbf3ec}.wrap{width:min(1280px,100%);margin:auto}h1{font-size:22px;margin:0 0 18px}figure{min-width:0;margin:0 0 12px}figcaption{font-size:12px;opacity:.7;margin:0 0 4px}img{display:block;width:100%;height:auto}.pair{display:grid;grid-template-columns:49% 49%;justify-content:space-between;gap:1%;margin-bottom:12px}.links{display:grid;grid-template-columns:repeat(4,23%);justify-content:space-between;gap:1%;margin-bottom:12px}@media(max-width:720px){.pair{grid-template-columns:1fr}.links{grid-template-columns:repeat(2,49%)}}
</style><body><section class="mode"><main class="wrap"><h1>Light theme · GitHub README width (1280 px)</h1>${layout('light')}</main></section><section class="mode dark"><main class="wrap"><h1>Dark theme · GitHub README width (1280 px)</h1>${layout('dark')}</main></section></body></html>`;
const motionPage = `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Animated profile header</title><style>body{margin:0;padding:36px 20px;background:#e9e3df;color:#1e0b0c;font:14px system-ui,sans-serif}.wrap{width:min(1280px,100%);margin:auto}h1{font-size:22px}p{opacity:.75}picture,img{display:block;width:100%;height:auto}@media(prefers-color-scheme:dark){body{background:#0b0909;color:#fbf3ec}}</style><main class="wrap"><h1>Animated profile header</h1><p>The pixel portrait and name ripple, then hold and repeat on a 12-second loop.</p><picture><source media="(prefers-color-scheme:dark)" srcset="/profile/cards/header-dark.svg"><img src="/profile/cards/header-light.svg" alt="Animated profile header with pixel portrait and animated NHAN lettering"></picture></main></html>`;

const server = createServer(async (request, response) => {
  const url = new URL(request.url, `http://${request.headers.host || 'localhost'}`);
  if (url.pathname === '/motion') {
    response.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
    response.end(motionPage);
    return;
  }
  if (url.pathname === '/' || url.pathname === '/preview') {
    response.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
    response.end(page);
    return;
  }
  const requested = resolve(root, `.${decodeURIComponent(url.pathname)}`);
  if (!requested.startsWith(root + sep)) {
    response.writeHead(403).end('Forbidden');
    return;
  }
  try {
    const bytes = await readFile(requested);
    const types = { '.svg': 'image/svg+xml', '.png': 'image/png', '.json': 'application/json' };
    response.writeHead(200, { 'content-type': types[extname(requested)] || 'application/octet-stream' });
    response.end(bytes);
  } catch {
    response.writeHead(404).end('Not found');
  }
});
server.listen(port, '127.0.0.1', () => console.log(`Preview ready at http://localhost:${port}/`));
