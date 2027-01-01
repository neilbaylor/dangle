// Dangle: a small static server for hosting the game at its own address (Railway or anywhere Node runs). No dependencies.
// Serves ./public (a copy of duo/out). Every file is sent with an ETag and "no-cache", so a browser always asks whether its copy is still current and gets a
// short "not modified" when it is: the game's own offline copy (sw.js) and its update check rely on sw.js and version.json never being served stale.
const http = require('http'), fs = require('fs'), path = require('path'), zlib = require('zlib'), crypto = require('crypto');
const ROOT = path.join(__dirname, 'public'), PORT = process.env.PORT || 8080;
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.woff2': 'font/woff2', '.txt': 'text/plain; charset=utf-8', '.xml': 'application/xml; charset=utf-8', '.webmanifest': 'application/manifest+json' };
const kept = new Map(); // path -> { tag, raw, br, gz }: files are read and squeezed once, then served from memory
function load(file) {
  let f = kept.get(file);
  if (f) return f;
  const raw = fs.readFileSync(file), text = /\.(html|js|json|svg|webmanifest|txt|xml)$/.test(file);
  f = { raw, tag: '"' + crypto.createHash('sha1').update(raw).digest('hex').slice(0, 16) + '"', br: text ? zlib.brotliCompressSync(raw, { params: { [zlib.constants.BROTLI_PARAM_QUALITY]: 5 } }) : null, gz: text ? zlib.gzipSync(raw) : null };
  kept.set(file, f);
  return f;
}
http
  .createServer((req, res) => {
    if (req.method != 'GET' && req.method != 'HEAD') return res.writeHead(405).end();
    let p;
    try {
      p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    } catch {
      return res.writeHead(400).end();
    }
    if (p.endsWith('/')) p += 'index.html';
    const file = path.join(ROOT, p);
    if (!file.startsWith(ROOT + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) return res.writeHead(404, { 'Content-Type': 'text/plain' }).end('Not found');
    const f = load(file), h = { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-cache', ETag: f.tag, Vary: 'Accept-Encoding', 'X-Content-Type-Options': 'nosniff' };
    if (/[?&]prof\b/.test(req.url)) h['Document-Policy'] = 'js-profiling'; // only the device report's address (/?prof): lets Chrome name the functions that ran
    if (req.headers['if-none-match'] == f.tag) return res.writeHead(304, h).end();
    const ae = req.headers['accept-encoding'] || '';
    let body = f.raw;
    if (f.br && /\bbr\b/.test(ae)) ((body = f.br), (h['Content-Encoding'] = 'br'));
    else if (f.gz && /\bgzip\b/.test(ae)) ((body = f.gz), (h['Content-Encoding'] = 'gzip'));
    h['Content-Length'] = body.length;
    res.writeHead(200, h).end(req.method == 'HEAD' ? undefined : body);
  })
  .listen(PORT, () => console.log('Dangle on port ' + PORT));
