#!/bin/sh
# Uses the hemo of this folder the way agents and test suites do, and leaves pictures in out/.
set -eux
sw_vers
csrutil status
mkdir -p out site
cat > site/index.html <<'PAGE'
<!doctype html><html lang=en><title>Tasks</title><style>body { font: 16px system-ui; margin: 24px } p { margin: 6px 0 }</style>
<h1>Tasks</h1><form onsubmit="event.preventDefault(); list.insertAdjacentHTML('beforeend', '<li>' + n.value); n.value = ''"><input id=n aria-label=New> <button>Add</button></form><ul id=list></ul>
<p style="font-family: sans-serif">sans-serif: Helvetica AVAWA fi</p><p style="font-family: serif">serif: Times fi</p><p style="font-family: monospace">monospace: Menlo 0O</p>
<p>العربية عربي، עברית, Русский, Ελληνικά, 中文字体, 日本語の文字, 한국어, ไทยน้ำ, हिन्दी क्षत्रिय, বাংলা, தமிழ், తెలుగు, ಕನ್ನಡ, മലയാളം, ქართული, Հայերեն</p>
<p style="font-size: 32px">😀 👍🏽 👩‍👩‍👧 🇸🇪 ❤️ 1️⃣ ∑ ∫ ≠ → ★</p>
<canvas id=c width=200 height=40></canvas><script>c.getContext('2d').fillRect(0, 0, 200, 40)</script>
PAGE
python3 -m http.server 8765 --bind 127.0.0.1 --directory site > /dev/null 2>&1 &
server=$!
trap 'kill $server; ./hemo quit || true' EXIT
# It looks up its own name before it listens, which takes ten seconds at times, and until then macOS answers nobody who knocks.
until curl -s -o /dev/null http://127.0.0.1:8765/; do sleep 0.2; done
./hemo --once open http://127.0.0.1:8765/ then fill '#n' 'Buy bread' then press Enter then screenshot out/once.png | tee out/once.txt
grep -q 'Buy bread' out/once.txt
for i in 1 2 3; do time ./hemo --once open http://127.0.0.1:8765/ > /dev/null; done
./hemo --size 800x600@2 open http://127.0.0.1:8765/ then screenshot out/session.png then pdf out/page.pdf
for i in 1 2 3; do time ./hemo reload > /dev/null; done
./hemo open https://example.com/ then screenshot out/example.png
./hemo open https://en.wikipedia.org/wiki/Hemoglobin then screenshot out/wikipedia.png | tail -2
./hemo open https://news.ycombinator.com/ then screenshot out/news.png | tail -2
sleep 6
# Its processes with their memory, as the system counts it: what is in use, and what is packed.
top -l 1 -stats pid,ppid,mem,cmprs,command | grep hemo | tee out/processes.txt
# A page with large fonts is behind them. What is free again doesn't count as theirs.
awk '$3 ~ /G/ || $3 ~ /M/ && $3 + 0 > 250 { print "too much memory"; bad = 1 } END { exit bad }' out/processes.txt
# Films are unpacked by several threads, inside of the locked process.
curl -fsSo site/film.mp4 https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4
cat > site/film.html <<'PAGE'
<!doctype html><title>Film</title><video id=v src=film.mp4 muted autoplay width=400></video><canvas id=c width=400 height=225></canvas><p id=p>waiting
<script>v.ontimeupdate = () => { if (!v.currentTime) return; const x = c.getContext('2d'); x.drawImage(v, 0, 0, 400, 225); const d = x.getImageData(0, 0, 400, 225).data; let n = 0; for (let i = 0; i < d.length; i += 4) n += d[i] > 60; p.textContent = `film ${v.videoWidth}x${v.videoHeight}, ${n > 9000 ? 'there is something to see' : 'dark'}` }</script>
PAGE
./hemo open http://127.0.0.1:8765/film.html then wait 'there is something to see' 15000 then screenshot out/film.png | tail -3
./hemo quit
sleep 1
nothing_left() { if ps -axo pid,ppid,command | grep '[h]emo --'; then echo 'something stays behind'; exit 1; fi; }
nothing_left
# A page that never listens again ends all the same when its browser dies.
echo '<title>Busy</title><script>setTimeout(() => { for (;;); }, 300)</script>' > site/busy.html
./hemo open http://127.0.0.1:8765/busy.html || true
ps -axo pid,ppid,%cpu,command | grep '[h]emo --'
pkill -9 -f 'hemo --serve'
sleep 2
nothing_left
# An update puts another file in the place of a browser that runs. Its next pages still come from its own.
mkdir updated
cp hemo updated/hemo
updated/hemo open http://127.0.0.1:8765/ > /dev/null
cp /usr/bin/true updated/new
mv updated/new updated/hemo
ps -axo pid,command | grep '[h]emo --'
./hemo open http://localhost:8765/ | grep 'button "Add"'
./hemo quit
{ echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"try","version":"1"}}}'; echo '{"jsonrpc":"2.0","method":"notifications/initialized"}'
  echo '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"open","arguments":{"url":"http://127.0.0.1:8765/"}}}'; sleep 5; } | ./hemo mcp | cut -c1-600 | tee out/mcp.txt
grep -q 'Tasks' out/mcp.txt
npm install --no-save --ignore-scripts --silent puppeteer-core@26.3.0 playwright-core
cat > suite.mjs <<'SUITE'
import puppeteer from 'puppeteer-core'
import { firefox } from 'playwright-core'
const at = 'http://127.0.0.1:8765/', executablePath = process.cwd() + '/hemo'
const b = await puppeteer.launch({ browser: 'firefox', executablePath })
const p = await b.newPage()
await p.goto(at)
await p.type('#n', 'Milk')
await p.click('button')
console.log('Puppeteer:', await b.version(), await p.$eval('#list', x => x.innerText), await p.evaluate(() => navigator.platform + ' ' + navigator.userAgent))
await b.close()
const f = await firefox.launch({ executablePath, channel: 'moz-firefox' })
const q = await f.newPage()
await q.goto(at)
await q.getByLabel('New').fill('Tea and more')
await q.getByLabel('New').press('ControlOrMeta+a')
await q.keyboard.type('Tea')
await q.getByRole('button', { name: 'Add' }).click()
console.log('Playwright:', await q.locator('#list').innerText())
await q.screenshot({ path: 'out/playwright.png' })
await f.close()
SUITE
node suite.mjs | tee out/suites.txt
grep -q 'Milk MacIntel' out/suites.txt && grep -q 'Playwright: Tea$' out/suites.txt
