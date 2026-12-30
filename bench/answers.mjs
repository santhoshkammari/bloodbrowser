// What pages cost agents: how much one reads from `hemo mcp`, from Playwright MCP with Chrome, and as HTML, for a first look at a page and
// after a click, and how many of the words on the page it got for that. In tokens (o200k_base). Needs Chrome and the internet, and gets the
// newest Playwright MCP by itself:
//
//     npm install gpt-tokenizer
//     node answers.mjs ../hemo [a folder that keeps all that was read]
import { spawn } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { encode } from 'gpt-tokenizer'

// The first 20 of a list of 36 well-known pages that let both browsers in, and on ten of them something to click that opens a menu or a tab.
const PAGES = [
    ['https://en.wikipedia.org/wiki/Coffee', 'button', 'Tools'],
    ['https://news.ycombinator.com/'],
    ['https://github.com/microsoft/playwright', 'button', 'Code'],
    ['https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/button', 'button', 'Switch color theme'],
    ['https://www.bbc.com/news'],
    ['https://www.theguardian.com/international'],
    ['https://www.gov.uk/', 'button', 'Show navigation menu'],
    ['https://www.python.org/'],
    ['https://react.dev/learn'],
    ['https://pypi.org/project/requests/', 'tab', 'Release history. Focus will be moved to the release history panel.'],
    ['https://www.w3.org/', 'button', 'Standards & groups'],
    ['https://www.nasa.gov/', 'button', 'Explore'],
    ['https://www.apple.com/'],
    ['https://arxiv.org/abs/1706.03762', 'tab', 'Code, Data, Media'],
    ['https://www.booking.com/'],
    ['https://www.openstreetmap.org/'],
    ['https://www.mozilla.org/en-US/'],
    ['https://www.who.int/', 'button', 'Health topics'],
    ['https://docs.python.org/3/library/json.html'],
    ['https://getbootstrap.com/', 'button', 'Toggle theme (auto)'],
]

const [hemo = './hemo', folder = fs.mkdtempSync(path.join(os.tmpdir(), 'look-'))] = process.argv.slice(2)
const size = text => encode(text, { allowedSpecial: 'all' }).length

/** Starts an MCP server, with its default settings, and gives a function that calls its tools. */
async function connect(command, args) {
    const child = spawn(command, args, { cwd: fs.mkdtempSync(path.join(os.tmpdir(), 'mcp-')), stdio: ['pipe', 'pipe', 'ignore'] }), waiting = new Map
    let id = 0, rest = ''
    child.stdout.setEncoding('utf8').on('data', data => {
        const lines = (rest + data).split('\n')
        rest = lines.pop()
        for (const line of lines) if (line.startsWith('{')) { const m = JSON.parse(line); waiting.get(m.id)?.(m) }
    })
    const send = m => child.stdin.write(JSON.stringify({ jsonrpc: '2.0', ...m }) + '\n')
    const ask = (method, params) => new Promise(done => { waiting.set(++id, done); send({ id, method, params }) })
    const hello = await ask('initialize', { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'look', version: '1' } })
    send({ method: 'notifications/initialized' })
    const tools = JSON.stringify((await ask('tools/list', {})).result.tools)
    const call = async (name, args = {}) => {
        const { result, error } = await ask('tools/call', { name, arguments: args })
        return error?.message ?? result.content.map(x => x.text ?? '').join('\n')
    }
    return { call, tools, name: Object.values(hello.result.serverInfo).join(' '), end: () => child.stdin.end() }
}

const words = text => new Set(text.toLowerCase().match(/[\p{L}\p{N}]{2,}/gu))
/** How many of the different words on a page an answer has, in per cent. */
const share = (all, text) => { const has = words(text); return Math.round([...all].filter(x => has.has(x)).length / (all.size || 1) * 100) }

const ours = await connect(path.resolve(hemo), ['--session', `look-${process.pid}`, 'mcp'])
const chrome = await connect('npx', ['-y', '@playwright/mcp@latest', '--headless', ...process.getuid?.() ? [] : ['--no-sandbox']])
const looks = [], clicks = []
for (const [url, role, name] of PAGES) {
    const file = url.replace(/^https?:\/\/(www\.)?|\/$/g, '').replace(/[^\w.]+/g, '-')
    const keep = (what, text) => { fs.writeFileSync(path.join(folder, `${file}.${what}.txt`), text); return text }, count = (what, text) => size(keep(what, text))
    const [a, went] = await Promise.all([ours.call('open', { url }), chrome.call('browser_navigate', { url })])
    // That comes before most of some pages does, and only names a file with what there is. The snapshot is what an agent reads.
    await new Promise(done => setTimeout(done, 3000))
    const b = went + '\n' + await chrome.call('browser_snapshot')
    const get = async what => JSON.parse((await chrome.call('browser_evaluate', { function: `() => ${what}` })).match(/### Result\n(.*)/)?.[1] ?? '""')
    const all = words(keep('words', await get('document.body.innerText')))
    looks.push([url, count('hemo', a), count('playwright', b), count('html', await get('document.documentElement.outerHTML')), share(all, a), share(all, b), /^\((\d+ more lines|cut after)/m.test(a)])
    console.error(...looks.at(-1))
    if (!role) continue
    const target = `${role} "${name}"`
    const c = await ours.call('do', { steps: [['click', target]] })
    const d = await chrome.call('browser_click', { element: name, target: `role=${role}[name=${JSON.stringify(name)}] >> nth=0` })
    // Changes of more than 4,000 characters it leaves out, and only a snapshot has them.
    const again = d.includes('### Snapshot changes') ? '' : await chrome.call('browser_snapshot')
    clicks.push([`${target}, ${url}`, count('click.hemo', c), count('click.playwright', d), again && count('click.playwright.snapshot', again)])
    console.error(...clicks.at(-1))
}

const n = x => x.toLocaleString('en'), sum = (rows, i) => rows.reduce((s, r) => s + (r[i] || 0), 0)
console.log(`| Tokens | ${ours.name} | ${chrome.name} | HTML | Words of the page: hemo | Playwright |\n|---|--:|--:|--:|--:|--:|`)
for (const [url, a, b, h, x, y, cut] of looks) console.log(`| ${url}${cut ? ' (1)' : ''} | ${n(a)} | ${n(b)} | ${n(h)} | ${x}% | ${y}% |`)
for (const [what, rows] of [['All', looks], ['Without those with (1),', looks.filter(r => !r[6])]]) {
    const all = [1, 2, 3].map(i => `**${n(sum(rows, i))}**`), means = [4, 5].map(i => `**${Math.round(sum(rows, i) / rows.length)}%**`)
    console.log(`| **${what} ${rows.length} pages** | ${[...all, ...means].join(' | ')} |`)
}
for (const [what, a, b, more] of clicks) console.log(`| Click ${what}${more ? ' (2)' : ''} | ${n(a)} | ${n(b)}${more ? ` + ${n(more)}` : ''} | | | |`)
console.log(`| **All ${clicks.length} clicks** | **${n(sum(clicks, 1))}** | **${n(sum(clicks, 2))} + ${n(sum(clicks, 3))}** | | | |`)
console.log(`| The tools, once | ${n(size(ours.tools))} | ${n(size(chrome.tools))} | | | |`)
console.log('\n1. hemo stopped after 600 lines or 50,000 bytes, and said so.\n2. Playwright MCP left out what changed. The second number is the snapshot that has it.')
console.error(`What was counted is in ${folder}`)
ours.end()
chrome.end()
