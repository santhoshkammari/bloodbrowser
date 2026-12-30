// A search engine that isn't one: a front page and a page of results as heavy as those of a large one, for computers that can't reach the real one, and to measure
// the same thing twice. Over HTTP/2 and TLS, behind a line on which everything takes so many milliseconds each way, as on the internet.
//
//     node bench/searchlike.mjs FOLDER-OF-SPEEDOMETER KEY.pem CERTIFICATE.pem [milliseconds each way = 15] [port = 8443]
//
// The scripts are those of real websites, out of Speedometer 3.1. What came, and when, it writes to the standard output: one line of JSON for each connection and request.
import { createSecureServer } from 'node:http2'
import { readFileSync } from 'node:fs'
import { createServer, connect } from 'node:net'
import { brotliCompressSync, constants } from 'node:zlib'

const [folder, key, cert, way = 15, port = 8443] = process.argv.slice(2)
const from = name => readFileSync(`${folder}/resources/${name}`, 'utf8')
const words = 'river stone garden window letter market summer engine paper bridge silver mountain coffee signal harbour forest answer travel music number'.split(' ')
const text = (seed, n) => Array.from({ length: n }, (_, i) => words[(seed * 31 + i * i * 7 + i) % words.length]).join(' ')
const small = i => `(function(){var a=${i},t="${marks(i + 7000, 60)}",b={};for(var k=0;k<40;k++){b['p'+k]=function(x){return x+k+a}}var s=0;for(var p in b)s+=b[p](1);window._s=(window._s||0)+s;})();`
// What such pages have in their attributes: it doesn't pack well.
const marks = (seed, n) => { let x = seed * 2654435761 % 4294967296, out = ''; while (out.length < n) { x = (x * 1664525 + 1013904223) % 4294967296; out += x.toString(36) } return out.slice(0, n) }
const scripts = n => Array.from({ length: n }, (_, i) => small(i)).join('\n')
const style = Array.from({ length: 900 }, (_, i) => `.c${i}{color:#${(i * 4321 % 4096).toString(16).padStart(3, '0')};padding:${i % 7}px ${i % 5}px;margin:${i % 3}px}.c${i}:hover .d${i % 50}{opacity:.${i % 9 + 1}}`).join('')
const logo = '<svg width="272" height="92" viewBox="0 0 272 92"><path fill="#27c" d="M10 80V10h30a20 20 0 0 1 0 40H30v30z"/><circle cx="90" cy="55" r="24" fill="#c33"/><circle cx="150" cy="55" r="24" fill="#db2"/><path fill="#394" d="M190 10h20v70h-20z"/></svg>'
const head = (title, extra = '') => `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>${title}</title><style>body{font:14px/1.58 arial,sans-serif;margin:0;color:#222}a{color:#1a0dab;text-decoration:none}${style}</style>${extra}</head>`
const home = head('Search') + `<body><div style="display:flex;justify-content:flex-end;gap:16px;padding:16px">${text(1, 3).split(' ').map(w => `<a href="#">${w}</a>`).join('')}</div>
<center style="margin-top:120px">${logo}<form style="margin:24px auto;width:580px;height:44px;border:1px solid #dfe1e5;border-radius:24px"><input name="q" style="width:90%;height:40px;border:0;outline:0" autofocus></form>
<button>Search</button> <button>First one</button></center><script>${scripts(260)}</script><script src="/x/one.js" async></script><script src="/x/two.js" async></script></body></html>`
const hit = (i, q) => `<div class="c${i} c${i + 40}" style="margin:0 0 30px 160px;width:650px"><div class="d${i}"><span style="font-size:12px">https://www.example${i}.com › ${words[i]}</span></div><h3 style="font-size:20px;font-weight:400;margin:3px 0"><a href="https://www.example${i}.com/">${q} ${text(i, 7)}</a></h3>
<div>${text(i + 9, 28)} <b>${q}</b> ${text(i + 3, 16)}</div>${Array.from({ length: 110 }, (_, k) => `<div class="c${k * 3}" data-ved="${marks(i * 64 + k + 1, 90)}" jsname="a${k}" style="display:none"><span class="d${k % 50}">${text(k + i, 8)}</span></div>`).join('')}</div>`
const results = q => head(`${q} - Search`) + `<body><div style="padding:20px 30px;border-bottom:1px solid #ebebeb">${logo.replace('272', '92').replace('height="92"', 'height="30"')} <input value="${q}" style="width:600px;height:40px;border-radius:24px;border:1px solid #ddd;padding:0 20px"></div>
<script>${scripts(200)}</script><div id="r" style="padding-top:24px">${Array.from({ length: 10 }, (_, i) => hit(i, q)).join('')}</div><script>${scripts(500)}</script><script src="/x/one.js" async></script><script src="/x/two.js" async></script></body></html>`
const packed = body => brotliCompressSync(body, { params: { [constants.BROTLI_PARAM_QUALITY]: 6 } })
const files = {
    '/': [packed(home), 'text/html; charset=utf-8'],
    '/x/one.js': [packed(from('newssite/news-next/dist/_next/static/chunks/pages/index-61e648f02ae686f6.js')), 'text/javascript'],
    '/x/two.js': [packed(from('react-stockcharts/build/static/js/2.8e539c84.chunk.js')), 'text/javascript'],
}
const say = what => console.log(JSON.stringify({ at: performance.timeOrigin + performance.now(), ...what }))
say({ what: 'sizes', home: [home.length, files['/'][0].length], results: [results('weather').length, packed(results('weather')).length], scripts: [files['/x/one.js'][0].length, files['/x/two.js'][0].length] })
const server = createSecureServer({ key: readFileSync(key), cert: readFileSync(cert), allowHTTP1: true }, (ask, answer) => {
    const u = new URL(ask.url, 'https://x')
    say({ what: 'request', path: ask.url, purpose: ask.headers['sec-purpose'] })
    const [body, kind] = u.pathname === '/search' ? [packed(results(u.searchParams.get('q').replace(/[<>"&]/g, ''))), files['/'][1]] : files[u.pathname] ?? [null]
    if (!body) return answer.writeHead(404).end()
    // It thinks for as long as such a server does.
    setTimeout(() => answer.writeHead(200, { 'content-type': kind, 'content-encoding': 'br', 'cache-control': kind === 'text/javascript' ? 'public, max-age=31536000' : 'private, max-age=0' }).end(body), u.pathname === '/search' ? 80 : 20)
})
server.listen(0, '127.0.0.1', () => {
    // The line in front of it.
    const late = (a, b) => {
        a.on('data', d => setTimeout(() => b.writable && b.write(d), +way))
        a.on('end', () => setTimeout(() => b.end(), +way))
        a.on('error', () => b.destroy())
    }
    createServer(near => {
        say({ what: 'connection' })
        const far = connect(server.address().port, '127.0.0.1')
        // SYN and its answer.
        near.setNoDelay()
        far.setNoDelay()
        late(far, near)
        near.pause()
        setTimeout(() => { late(near, far); near.resume() }, 2 * way)
    }).listen(+port, '127.0.0.1', () => say({ what: 'ready', way: +way }))
})
