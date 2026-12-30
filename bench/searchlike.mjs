// A search engine that isn't one: a front page and a page of results as heavy as those of a large one, for computers that can't reach the real one, and to measure
// the same thing twice. Over HTTP/2 and TLS, behind a line on which everything takes so many milliseconds each way, as on the internet.
//
// With an address of its own for www.google.com in /etc/hosts, a certificate for it that this computer trusts, and port 443, browsers do with it what they do with Google only:
// connect early, ask for likely results before Enter, and take an older page as the dictionary for the next. Undo the line in /etc/hosts afterwards.
//
// Why these times: 40 ms there and back is an assumption for a home line in India to the nearest Google, between the few milliseconds of a fibre line in the same city and the 64 ms
// that speedof.me has as the median of India for the first half of 2026, phones included. With 100 ms for the search itself the first byte comes after 140 ms: Request Metrics
// measured 145.
//
//     node bench/searchlike.mjs FOLDER-OF-SPEEDOMETER KEY.pem CERTIFICATE.pem [milliseconds each way = 20] [port = 8443] [milliseconds for each search = 100]
//
// The scripts are those of real websites, out of Speedometer 3.1. What came, and when, it writes to the standard output: one line of JSON for each connection and request.
import { createSecureServer } from 'node:http2'
import { readFileSync } from 'node:fs'
import { createServer, connect } from 'node:net'
import { brotliCompressSync, constants } from 'node:zlib'
import { createHash } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'

const [folder, key, cert, way = 20, port = 8443, think = 100] = process.argv.slice(2)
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
// Which words and marks a page has goes by what somebody looks for, so that two pages have no more in common than those of a real engine.
const seed = q => [...q].reduce((a, c) => (a * 33 + c.charCodeAt(0)) % 9973, 7)
const hit = (i, q, n = seed(q) + i) => `<div class="c${i} c${i + 40}" style="margin:0 0 30px 160px;width:650px"><div class="d${i}"><span style="font-size:12px">https://www.example${i}.com › ${words[i]}</span></div><h3 style="font-size:20px;font-weight:400;margin:3px 0"><a href="https://www.example${i}.com/">${q} ${text(n, 7)}</a></h3>
<div>${text(n + 9, 28)} <b>${q}</b> ${text(n + 3, 16)}</div>${Array.from({ length: 110 }, (_, k) => `<div class="c${k * 3}" data-ved="${marks(n * 128 + k + 1, 90)}" jsname="a${k}" style="display:none"><span class="d${k % 50}">${text(k + n, 8)}</span></div>`).join('')}</div>`
const results = q => head(`${q} - Search`) + `<body><div style="padding:20px 30px;border-bottom:1px solid #ebebeb">${logo.replace('272', '92').replace('height="92"', 'height="30"')} <input value="${q}" style="width:600px;height:40px;border-radius:24px;border:1px solid #ddd;padding:0 20px"></div>
<script>${scripts(200)}</script><div id="r" style="padding-top:24px">${Array.from({ length: 10 }, (_, i) => hit(i, q)).join('')}</div><script>${scripts(500)}</script><script src="/x/one.js" async></script><script src="/x/two.js" async></script></body></html>`
const packed = body => brotliCompressSync(body, { params: { [constants.BROTLI_PARAM_QUALITY]: 5 } })
const sum = body => createHash('sha256').update(body).digest()
// Compression Dictionary Transport, RFC 9842: `dcb` is Brotli with an older page as the dictionary. Node has no way for that, so the program `brotli` does it.
const older = new Map(), against = new Map()
function by_dictionary(page, name) {
    const key = name + sum(page).toString('hex')
    if (!against.has(key)) {
        const folder = mkdtempSync(tmpdir() + '/searchlike-')
        writeFileSync(folder + '/old', older.get(name))
        writeFileSync(folder + '/new', page)
        const body = execFileSync('brotli', ['-q', '5', '-w', '22', '-c', '-D', folder + '/old', folder + '/new'], { maxBuffer: 1e8 })
        rmSync(folder, { recursive: true })
        against.set(key, Buffer.concat([Buffer.from([0xff, 0x44, 0x43, 0x42]), sum(older.get(name)), body]))
    }
    return against.get(key)
}
const files = {
    '/': [packed(home), 'text/html; charset=utf-8'],
    '/x/one.js': [packed(from('newssite/news-next/dist/_next/static/chunks/pages/index-61e648f02ae686f6.js')), 'text/javascript'],
    '/x/two.js': [packed(from('react-stockcharts/build/static/js/2.8e539c84.chunk.js')), 'text/javascript'],
}
const say = what => console.log(JSON.stringify({ at: performance.timeOrigin + performance.now(), ...what }))
// So that no search waits for our own packing: these are packed before anybody asks.
const ready = new Map()
const answer_to = q => ready.get(q) ?? ready.set(q, (page => ({ page: Buffer.from(page), packed: packed(page) }))(results(q))).get(q)
for (const q of ['weather today', 'river walks']) answer_to(q)
for (const [a, b] of [['river walks', 'weather today'], ['weather today', 'river walks']]) {
    const page = answer_to(a).page, name = `:${sum(page).toString('base64')}:`
    older.set(name, page)
    by_dictionary(answer_to(b).page, name)
}
say({ what: 'sizes', home: [home.length, files['/'][0].length], results: [answer_to('weather today').page.length, answer_to('weather today').packed.length, by_dictionary(answer_to('weather today').page, [...older.keys()][0]).length], scripts: [files['/x/one.js'][0].length, files['/x/two.js'][0].length] })
const server = createSecureServer({ key: readFileSync(key), cert: readFileSync(cert), allowHTTP1: true }, (ask, answer) => {
    const u = new URL(ask.url, 'https://x'), q = (u.searchParams.get('q') ?? '').replace(/[<>"&]/g, '')
    const known = ask.headers['available-dictionary'], takes = ask.headers['accept-encoding'] ?? ''
    const note = { what: 'request', path: ask.url, purpose: ask.headers['sec-purpose'], dictionary: known }
    if (u.pathname === '/search') {
        const { page, packed } = answer_to(q), name = `:${sum(page).toString('base64')}:`
        const body = known && /\bdcb\b/.test(takes) && older.has(known) ? by_dictionary(page, known) : packed
        older.set(name, page)
        say({ ...note, bytes: body.length })
        // It thinks for as long as such a server does.
        return setTimeout(() => answer.writeHead(200, { 'content-type': 'text/html; charset=utf-8', 'content-encoding': body === packed ? 'br' : 'dcb', 'cache-control': 'private, max-age=3600', vary: 'accept-encoding, available-dictionary', 'use-as-dictionary': 'match="/search?*"', 'no-vary-search': 'key-order, params=("pf" "oq" "gs_lcrp" "sourceid" "source" "ie")' }).end(body), think)
    }
    say(note)
    // Chrome asks for it so that a results page finds its scripts there.
    if (u.pathname === '/search/warmup.html') return answer.writeHead(200, { 'content-type': 'text/html', 'cache-control': 'private, max-age=3600' }).end('<!doctype html><script src="/x/one.js" async></script><script src="/x/two.js" async></script>')
    // Words for what is typed so far. `phi` says which of them is likely enough to ask for its results already: 0 is the first.
    if (u.pathname.startsWith('/complete/s')) {
        const all = ['weather today', 'river walks'].filter(x => q && x.startsWith(q)), said = [q, all.length ? all : [q], all.map(() => ''), [], {
            'google:clientdata': { bpc: false, tlw: false, phi: q.length > 5 && all.length ? 0 : -1 }, 'google:suggesttype': (all.length ? all : [q]).map(() => 'QUERY'),
            'google:suggestrelevance': (all.length ? all : [q]).map((_, i) => 1300 - i), 'google:verbatimrelevance': 1301,
        }]
        return setTimeout(() => answer.writeHead(200, { 'content-type': 'text/javascript; charset=utf-8' }).end((u.searchParams.has('xssi') ? ")]}'\n" : '') + JSON.stringify(said)), 10)
    }
    const [body, kind] = files[u.pathname] ?? [null]
    if (!body) return answer.writeHead(404).end()
    setTimeout(() => answer.writeHead(200, { 'content-type': kind, 'content-encoding': 'br', 'cache-control': kind === 'text/javascript' ? 'public, max-age=31536000' : 'private, max-age=0' }).end(body), 20)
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
