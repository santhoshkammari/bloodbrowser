#!/usr/bin/env python3
"""How fast browsers open and how much memory they take, in a real window, side by side. Linux, Python 3 and Xvfb, nothing else.

    sudo python3 bench/race.py --user $USER --out bench/results/laptop hemo=./hemo chrome=/usr/bin/google-chrome

Root is only for reading the memory of page processes, which is closed to others, and for emptying the disk cache (--cold).
The browsers run as --user. Every run gets a profile of its own. `--only start,headless,memory,tabs,moments,idle,scripts` does a part, `--runs` and `--tabs` say how many.
A program that isn't hemo or Chrome, such as window=./bloodbrowser, only gets its empty window measured.

The window is on a private X server that keeps its screen in a file. We look at that file all the time, so nobody has to tell us when something shows:
  window   the first pixel of the window is on the screen, whatever it shows
  drawn    the window has content: toolbar, text, icons (16 colours or more)
  page     the page is there: the middle of the window has the colour of the page
Memory is PSS over all processes of the browser: what several share counts once.
"""
import argparse, collections, http.server, json, mimetypes, mmap, os, platform, pwd, re, shutil, signal, statistics, struct, subprocess, sys, tempfile, threading, time

GREEN = 0x12c84b  # no toolbar has it
WIDTH, HEIGHT = 1920, 1080
STEP = 8  # we look at each eighth row


class Screen:
    """A private X server without a cursor and without a desktop."""
    def __init__(self):
        self.folder = tempfile.mkdtemp(prefix='race-screen-')
        read, write = os.pipe()
        self.server = subprocess.Popen(['Xvfb', '-displayfd', str(write), '-screen', '0', f'{WIDTH}x{HEIGHT}x24', '-nocursor', '-noreset', '-ac', '-nolisten', 'tcp', '-fbdir', self.folder],
                                       pass_fds=[write], stderr=subprocess.DEVNULL)
        os.close(write)
        self.name = ':' + os.read(read, 20).decode().strip()
        os.close(read)
        with open(self.folder + '/Xvfb_screen0', 'rb') as f:
            self.map = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        head = struct.unpack('>25I', self.map[:100])  # the header of an XWD file
        self.start, self.row = head[0] + head[19] * 12, head[12]
        assert (head[4], head[5], head[11]) == (WIDTH, HEIGHT, 32), head
        time.sleep(0.3)
        self.blank = self.look()

    def look(self):
        a, r = self.start, self.row
        return b''.join([self.map[a + y * r:a + y * r + WIDTH * 4] for y in range(0, HEIGHT, STEP)])

    def wait_blank(self, seconds):
        end = time.perf_counter() + seconds
        while self.look() != self.blank:
            if time.perf_counter() > end: return False
            time.sleep(0.01)
        return True

    def picture(self, path):
        """For a person to look at what we timed."""
        from zlib import compress, crc32
        rows = bytearray()
        for y in range(HEIGHT):
            at = self.start + y * self.row
            line = self.map[at:at + WIDTH * 4]
            rgb = bytearray(WIDTH * 3)
            rgb[0::3], rgb[1::3], rgb[2::3] = line[2::4], line[1::4], line[0::4]
            rows += b'\0' + rgb
        part = lambda kind, data: struct.pack('>I', len(data)) + kind + data + struct.pack('>I', crc32(kind + data))
        with open(path, 'wb') as f:
            f.write(b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>2I5B', WIDTH, HEIGHT, 8, 2, 0, 0, 0)) + part(b'IDAT', compress(bytes(rows), 6)) + part(b'IEND', b''))

    def close(self):
        self.server.terminate()
        self.server.wait()
        shutil.rmtree(self.folder, ignore_errors=True)


def colours(frame):
    return len(set(memoryview(frame).cast('I')[::3]))


def has_page(frame):
    """Three points near the middle of a row, in three rows near the middle of the screen, or of a window at its top left."""
    want, rows = GREEN, len(frame) // (WIDTH * 4)
    dots = memoryview(frame).cast('I')
    hits = sum(dots[y * WIDTH + x] & 0xffffff == want for y in (rows // 3, rows // 2) for x in (WIDTH // 4, WIDTH // 3, WIDTH // 2))
    return hits >= 3


ARTICLE = ''.join(f'<h2>Part {i}</h2><p>' + ' '.join(f'word{(i * 37 + k * k) % 997} and' for k in range(120)) + '.</p>' for i in range(25))


class Pages(http.server.BaseHTTPRequestHandler):
    """Three pages, from this computer: /green, /article/N with 30 KB of text, some style and a script that says when it has loaded, and /photos with 24 of 1600 by 1200 pixels, six in a row."""
    protocol_version = 'HTTP/1.1'
    loaded, sleep, slept = {}, 'later', None
    speedometer, score = None, None

    def do_GET(self):
        path, kind, status = self.path.split('?')[0], 'text/html; charset=utf-8', 200
        if path == '/green':
            body = f'<!doctype html><title>race-green</title><style>html{{background:#{GREEN:06x}}}</style><p>race-hello</p>'
        elif path.startswith('/article/'):
            n = path.split('/')[2]
            body = (f'<!doctype html><title>Article {n}</title><style>body{{font:16px sans-serif;max-width:44em;margin:2em auto;line-height:1.5}}h2{{color:#246}}</style>'
                    f'<h1>Article {n}</h1>{ARTICLE}<script>addEventListener("load",()=>fetch("/loaded/{n}"))</script>')
        elif path == '/photos':
            body = ('<!doctype html><title>Photos</title><style>body{display:grid;grid-template-columns:repeat(6,1fr);gap:8px}img{width:100%;aspect-ratio:4/3}</style>'
                    + ''.join(f'<img src=/photo/{n}.jpg>' for n in range(24)))
        elif path.startswith('/photo/'):
            kind = 'image/jpeg'
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photo.jpg'), 'rb') as f: body = f.read()
        elif path.startswith('/loaded/'):
            Pages.loaded.setdefault(path.split('/')[2], time.perf_counter())
            body, kind = 'ok', 'text/plain'
        elif path.startswith('/speedometer/') and Pages.speedometer:
            file = os.path.realpath(os.path.join(Pages.speedometer, path[len('/speedometer/'):] + ('index.html' if path.endswith('/') else '')))
            if not file.startswith(os.path.realpath(Pages.speedometer) + '/') or not os.path.isfile(file): return self.send_error(404)
            kind = mimetypes.guess_type(file)[0] or 'application/octet-stream'
            if file.endswith('.mjs'): kind = 'text/javascript'
            with open(file, 'rb') as f: body = f.read()
            if path == '/speedometer/index.html': body += b'<script>setInterval(() => { if (globalThis.benchmarkClient?._hasResults) fetch("/score/" + benchmarkClient.metrics.Score.mean) }, 1000)</script>'
        elif path.startswith('/score/'): body, kind, Pages.score = 'ok', 'text/plain', float(path.split('/')[2])
        elif path == '/sleep': body, kind = Pages.sleep, 'text/plain'
        elif path.startswith('/slept/'): body, kind, Pages.slept = 'ok', 'text/plain', int(path.split('/')[2])
        else: body, status = '', 404
        if isinstance(body, str): body = body.encode()
        self.send_response(status)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_): pass


class Browser:
    def __init__(self, name, path, user):
        self.name, self.path, self.user = name, os.path.realpath(path), user
        said = lambda: subprocess.run([path, '--version'], capture_output=True, text=True, timeout=20).stdout.strip()
        base = os.path.basename(path)
        self.kind = 'hemo' if 'hemo' in base else 'chrome' if 'chrom' in base else 'window'
        self.version = '' if self.kind == 'window' else said()

    def command(self, home, addresses=(), more=()):
        if self.kind == 'chrome':
            root = ['--no-sandbox'] if self.user.pw_uid == 0 else []
            return [self.path, f'--user-data-dir={home}/chrome', '--no-first-run', '--no-default-browser-check', '--password-store=basic', '--window-position=0,0', '--window-size=1280,860', *root, *more, *addresses]
        return [self.path, *more, *addresses]

    def headless(self, home, address):
        if self.kind == 'chrome': return self.command(home, [address], ['--headless', '--dump-dom'])
        return [self.path, '--once', 'open', address]

    def disk(self):
        """In MB. Hemoglobin is one file, Chrome a folder."""
        if self.kind != 'chrome': return os.path.getsize(self.path) / 1e6
        return sum(os.path.getsize(os.path.join(at, f)) for at, _, files in os.walk(os.path.dirname(self.path)) for f in files if not os.path.islink(os.path.join(at, f))) / 1e6


class Home:
    """An empty home for one browser."""
    def __init__(self, user):
        self.path, self.user = tempfile.mkdtemp(prefix='race-home-'), user
        os.mkdir(self.path + '/run', 0o700)
        for p in (self.path, self.path + '/run'): os.chown(p, user.pw_uid, user.pw_gid)

    def env(self, screen):
        h = self.path
        return {'HOME': h, 'USER': self.user.pw_name, 'PATH': '/usr/local/bin:/usr/bin:/bin', 'LANG': 'C.UTF-8', 'DISPLAY': screen.name if screen else '', 'XDG_RUNTIME_DIR': h + '/run',
                'XDG_CONFIG_HOME': h + '/.config', 'XDG_DATA_HOME': h + '/.local/share', 'XDG_CACHE_HOME': h + '/.cache', 'HEMO_X11': '1'}

    def close(self): shutil.rmtree(self.path, ignore_errors=True)


def launch(browser, home, command, screen, **more):
    user = browser.user
    drop = {} if os.getuid() == user.pw_uid else {'user': user.pw_uid, 'group': user.pw_gid, 'extra_groups': []}
    return subprocess.Popen(command, env=home.env(screen), cwd=home.path, stdin=subprocess.DEVNULL, start_new_session=True, **drop, **{'stdout': subprocess.DEVNULL, 'stderr': subprocess.DEVNULL, **more})


def family(home):
    """All processes that have this home in their environment, and all that they started: some leave their parents, and some wipe their environment."""
    mark, parents, ours = ('HOME=' + home.path).encode(), {}, set()
    for pid in filter(str.isdigit, os.listdir('/proc')):
        try:
            with open(f'/proc/{pid}/stat') as f: parents[int(pid)] = int(f.read().rsplit(') ', 1)[1].split()[1])
            with open(f'/proc/{pid}/environ', 'rb') as f: env = f.read()
            with open(f'/proc/{pid}/cmdline', 'rb') as f: words = f.read()
            if mark in env or home.path.encode() in words: ours.add(int(pid))
        except (OSError, IndexError): pass
    while True:
        more = {p for p, parent in parents.items() if parent in ours and p not in ours}
        if not more: return ours
        ours |= more


def end(browser, home, process, screen):
    try: os.kill(process.pid, signal.SIGTERM)
    except ProcessLookupError: pass
    until = time.perf_counter() + 10
    while time.perf_counter() < until and family(home): 
        process.poll()
        time.sleep(0.02)
    for _ in range(50):
        left = family(home)
        process.poll()
        if not left: break
        for pid in left:
            try: os.kill(pid, signal.SIGKILL)
            except ProcessLookupError: pass
        time.sleep(0.02)
    process.wait()
    if screen and not screen.wait_blank(5): raise SystemExit(f'{browser.name} left something on the screen')


def memory(home):
    total, kinds = collections.Counter(), collections.defaultdict(collections.Counter)
    for pid in family(home):
        try:
            with open(f'/proc/{pid}/smaps_rollup') as f: text = f.read()
            with open(f'/proc/{pid}/cmdline', 'rb') as f: words = f.read().replace(b'\0', b' ').decode(errors='replace')
        except PermissionError: raise SystemExit('Only root may read the memory of page processes. Run this with sudo and --user')
        except OSError: continue
        if '--extension-process' in words: continue  # `sleeper`
        kind = (re.search(r'--type=([\w-]+)', words) or re.search(r' (--(?:page(?=s?\b)|key|files|share|ways|place|serve))', words))
        kind = kind.group(1) if kind else 'main'
        numbers = {k: int(v) for k, v in re.findall(r'^(Pss|Pss_Anon|Pss_File|Pss_Shmem|Rss|Private_Dirty|AnonHugePages): +(\d+) kB', text, re.M)}
        for into in (total, kinds[kind]):
            into.update(numbers)
            into['processes'] += 1
    mb = lambda c: {k: v if k == 'processes' else round(v / 1024, 2) for k, v in c.items()}
    return {**mb(total), 'kinds': {k: mb(v) for k, v in kinds.items()}}


def watch(browser, home, command, screen, wants_page, limit=30.0, picture=None):
    """Starts it and answers the milliseconds until each thing was on the screen. We keep what changed and look at it afterwards, not to lose time."""
    frames, last, quiet = [], screen.blank, None
    begun = time.perf_counter()
    process = launch(browser, home, command, screen)
    while True:
        frame, now = screen.look(), time.perf_counter()
        if frame != last:
            frames.append((now - begun, frame))
            last = frame
            # A caret blinks for ever, so we don't wait until nothing changes any more.
            if wants_page:
                if quiet is None and has_page(frame): quiet = now + 0.3
            elif quiet is None: quiet = now + 1
        if now - begun > limit: break
        if quiet and now > quiet:
            if wants_page or browser.kind == 'window' or any(colours(f) >= 16 for _, f in frames): break
            quiet = now + 1
    if picture: screen.picture(picture)
    out = {'window': None, 'drawn': None, 'page': None}
    for at, frame in frames:
        if out['window'] is None: out['window'] = at * 1000
        if out['page'] is None and has_page(frame): out['page'] = at * 1000
        if out['drawn'] is None and colours(frame) >= 16: out['drawn'] = at * 1000
    out['last change'] = frames[-1][0] * 1000 if frames else None
    return process, out


def empty_cache():
    subprocess.run(['sync'])
    with open('/proc/sys/vm/drop_caches', 'w') as f: f.write('3')


def spread(numbers):
    numbers = sorted(n for n in numbers if n is not None)
    if not numbers: return None
    return {'median': round(statistics.median(numbers), 2), 'least': round(numbers[0], 2), 'most': round(numbers[-1], 2), 'runs': len(numbers)}


def race_starts(browsers, screen, base, args, out):
    """Browsers take turns, so that whatever else the computer does hits all of them."""
    cases = [('first start ever', False, False), ('later start', True, False), ('opened again', True, False)] + ([('later start, disk cache empty', True, True)] if args.cold else [])
    for case, warm, cold in cases:
        homes = {}
        for b in browsers:
            homes[b.name] = Home(b.user)
            if warm:
                process, _ = watch(b, homes[b.name], b.command(homes[b.name].path), screen, False)
                time.sleep(3)
                end(b, homes[b.name], process, screen)
        for what in ('empty tab', 'page'):
            runs = {b.name: [] for b in browsers}
            for i in range(-1, max(3, args.runs // 3) if cold else args.runs):  # the first round doesn't count
                for b in browsers:
                    if b.kind == 'window' and what == 'page': continue
                    home = homes[b.name] if warm else Home(b.user)
                    if cold: empty_cache()
                    time.sleep(args.gap)
                    # Ours leaves a process that waits when its last window is closed. Chrome on Linux does so only for some extensions.
                    waits = launch(b, home, [b.path, '--wait'], screen) if case == 'opened again' and b.kind == 'hemo' else None
                    if waits: time.sleep(1)
                    shot = f'{args.out}/{b.name}-{what}.png'.replace(' ', '-') if i == 0 and case == 'later start' else None
                    process, times = watch(b, home, b.command(home.path, [base + '/green'] if what == 'page' else []), screen, what == 'page', picture=shot)
                    if waits: process.wait()
                    end(b, home, waits or process, screen)
                    if not warm: home.close()
                    if i >= 0: runs[b.name].append(times)
            for b in browsers:
                if runs[b.name]:
                    out.append({'test': 'start', 'case': case, 'what': what, 'browser': b.name, 'raw': runs[b.name], **{k: spread([r[k] for r in runs[b.name]]) for k in ('window', 'drawn', 'page')}})
                    print(json.dumps({k: v for k, v in out[-1].items() if k != 'raw'}), flush=True)
        for h in homes.values(): h.close()


def race_headless(browsers, base, args, out):
    homes, runs = {b.name: Home(b.user) for b in browsers}, {b.name: [] for b in browsers}
    for i in range(-1, args.runs):
        for b in browsers:
            time.sleep(args.gap)
            begun = time.perf_counter()
            process = launch(b, homes[b.name], b.headless(homes[b.name].path, base + '/green'), None, stdout=subprocess.PIPE)
            text = process.communicate(timeout=60)[0]
            took = (time.perf_counter() - begun) * 1000
            if b'race-hello' not in text: raise SystemExit(f'{b.name} did not read the page: {text[:300]}')
            end(b, homes[b.name], process, None)
            if i >= 0: runs[b.name].append(took)
    for b in browsers:
        out.append({'test': 'headless', 'what': 'start, read a page, end', 'browser': b.name, 'raw': runs[b.name], 'ms': spread(runs[b.name])})
        print(json.dumps({k: v for k, v in out[-1].items() if k != 'raw'}), flush=True)
        homes[b.name].close()


def race_memory(browsers, screen, base, args, out):
    for what, addresses in (('empty tab', []), ('one page', [base + '/article/1']), ('24 photos', [base + '/photos']), ('no window', ['--wait'])):
        for b in browsers:
            if b.kind == 'window' and addresses or b.kind != 'hemo' and what == 'no window': continue
            got = []
            for _ in range(args.memory_runs):
                home = Home(b.user)
                process = launch(b, home, b.command(home.path, addresses), screen)
                time.sleep(args.settle)
                got.append(memory(home))
                end(b, home, process, screen)
                home.close()
            out.append({'test': 'memory', 'what': what, 'browser': b.name, 'raw': got, 'pss': spread([m['Pss'] for m in got]), 'rss': spread([m['Rss'] for m in got]), 'own': spread([m['Private_Dirty'] for m in got]), 'processes': got[0]['processes']})
            print(json.dumps({k: v for k, v in out[-1].items() if k != 'raw'}), flush=True)


def sleeper(home, base):
    """An extension that has Chrome discard all tabs but the one in front, as its memory saver does, once /sleep says so. Answers how to start Chrome with it."""
    folder = home.path + '/sleeper'
    os.mkdir(folder)
    with open(folder + '/manifest.json', 'w') as f: json.dump({'manifest_version': 3, 'name': 'sleeper', 'version': '1', 'permissions': ['tabs'], 'host_permissions': ['http://127.0.0.1/*'], 'background': {'service_worker': 'work.js'}}, f)
    with open(folder + '/work.js', 'w') as f: f.write("""(async () => {
        while (await (await fetch('%s/sleep')).text() !== 'now') await new Promise(done => setTimeout(done, 500))
        let n = 0
        for (const tab of await chrome.tabs.query({ active: false })) if (await chrome.tabs.discard(tab.id).catch(() => null)) n++
        await fetch('%s/slept/' + n)
    })()""" % (base, base))
    return [f'--load-extension={folder}', '--disable-features=DisableLoadExtensionCommandLineSwitch']


def race_tabs(browsers, screen, base, args, out):
    """Many tabs at once, awake, each from a website of its own. Then what is left when none but the one in front is loaded: Hemoglobin after a new start with its old tabs, Chrome after it discarded them."""
    for b in browsers:
        for _ in range(args.tab_runs):
            home, Pages.loaded = Home(b.user), {}
            begun = time.perf_counter()
            Pages.sleep, Pages.slept = 'later', None
            more = sleeper(home, base) if b.kind == 'chrome' else []
            process = launch(b, home, b.command(home.path, [f'{base}/article/{n}'.replace('127.0.0.1', f'site{n}.localhost') for n in range(args.tabs)], more), screen)
            until = begun + 180
            while len(Pages.loaded) < args.tabs and time.perf_counter() < until: time.sleep(0.05)
            row = {'test': 'tabs', 'tabs': args.tabs, 'browser': b.name, 'loaded': len(Pages.loaded), 'all loaded, ms': round((max(Pages.loaded.values()) - begun) * 1000) if Pages.loaded else None}
            time.sleep(args.settle)
            row['awake'] = memory(home)
            if args.later:
                time.sleep(args.later)
                row['later'] = memory(home)
            if b.kind == 'chrome':
                Pages.sleep = 'now'
                until = time.perf_counter() + 60
                while Pages.slept is None and time.perf_counter() < until: time.sleep(0.1)
                row['discarded'] = Pages.slept
            else:
                end(b, home, process, screen)
                process = launch(b, home, b.command(home.path, [], ['--again']), screen)
            time.sleep(args.settle)
            row['asleep'] = memory(home)
            screen.picture(f'{args.out}/{b.name}-asleep.png')
            end(b, home, process, screen)
            home.close()
            out.append(row)
            print(json.dumps({k: v['Pss'] if isinstance(v, dict) else v for k, v in row.items()}), flush=True)


def key(screen, *words):
    subprocess.run(['xdotool', *words], env={'DISPLAY': screen.name, 'PATH': '/usr/bin:/bin'}, check=True)


# The rows that a page has for itself: below the toolbar and the list under the address bar, above what a browser says at the bottom.
BODY = slice(460 // STEP * WIDTH * 4, 800 // STEP * WIDTH * 4)
BELOW_BAR = slice(160 // STEP * WIDTH * 4, None)


def until(screen, begun, colour, before, part, limit=15):
    """The milliseconds until the page is another one that has some pixels of the colour."""
    pixels = (colour.to_bytes(4, 'little'), (0xff000000 | colour).to_bytes(4, 'little'))
    last = None
    while time.perf_counter() < begun + limit:
        frame, now = screen.look()[part], time.perf_counter()
        if frame != last and frame != before and sum(map(frame.count, pixels)) >= 12: return (now - begun) * 1000
        last = frame
    return None


def race_search(browsers, screen, base, args, out):
    """A search engine: its front page as the first page of a new browser, and results for words typed into the address bar. `--engine` is its address up to the host,
    `--front` and `--hit` a colour that only its front page and only its results have."""
    front, hit, search = int(args.front, 16), int(args.hit, 16), args.engine + '/search?q=%s'
    if args.settings: more = {'chrome': ['--ignore-certificate-errors-spki-list=' + args.settings]}
    else: more = {'chrome': []}
    for what in args.searches.split(','):
        runs = {b.name: [] for b in browsers}
        for i in range(-1, args.runs):
            for b in browsers:
                home = Home(b.user)
                if b.kind == 'hemo':
                    folder = home.path + '/.local/share/hemo/default'
                    os.makedirs(folder)
                    if args.engine != 'https://www.google.com':
                        with open(folder + '/search', 'w') as f: f.write(search + '\n')
                    # "Offer words while I type": on unless told not to, as in Chrome.
                    if args.guess:
                        with open(folder + '/guess', 'w') as f: f.write(args.guess + '\n')
                    for at, _, files in os.walk(home.path + '/.local'):
                        for x in [at, *(os.path.join(at, y) for y in files)]: os.chown(x, b.user.pw_uid, b.user.pw_gid)
                time.sleep(args.gap)
                begun = time.perf_counter()
                process = launch(b, home, b.command(home.path, {'new': [], 'front': [args.engine + '/']}.get(what, [search.replace('%s', 'river+walks')]), more.get(b.kind, [])), screen)
                if what == 'front': took = until(screen, begun, front, None, BELOW_BAR)
                else:
                    # `new`: the engine wasn't visited yet. `again`: the results of another search are there.
                    time.sleep(args.settle)
                    key(screen, 'mousemove', '640', '700')
                    window = subprocess.run(['xdotool', 'search', '--onlyvisible', '--name', '.'], env={'DISPLAY': screen.name, 'PATH': '/usr/bin:/bin'}, capture_output=True, text=True).stdout.split()
                    for w in window[-1:]: key(screen, 'windowfocus', w)
                    key(screen, 'key', 'ctrl+l')
                    time.sleep(0.2)
                    # As somebody types who is good at it. Chrome gets the address for an engine that isn't its own.
                    is_known = b.kind == 'hemo' or args.engine == 'https://www.google.com'
                    key(screen, 'type', '--delay', '90', 'weather today' if is_known else search.replace('%s', 'weather+today'))
                    time.sleep(args.pause)
                    before, begun = screen.look()[BODY], time.perf_counter()
                    key(screen, 'key', 'Return')
                    took = until(screen, begun, hit, before, BODY)
                if i == 0: screen.picture(f'{args.out}/{b.name}-search-{what}.png')
                end(b, home, process, screen)
                home.close()
                if i >= 0: runs[b.name].append(took)
        for b in browsers:
            out.append({'test': 'search', 'what': what, 'browser': b.name, 'engine': args.engine, 'raw': runs[b.name], 'ms': spread(runs[b.name])})
            print(json.dumps({k: v for k, v in out[-1].items() if k != 'raw'}), flush=True)


def race_moments(browsers, screen, base, args, out):
    """What somebody does all day: from the key to the last picture that changes, with nothing new for 0.3 seconds after it, and to the first one."""
    steps = [('new tab', 'ctrl+t'), ('switch tabs', 'ctrl+1'), (None, 'ctrl+2'), (None, 'ctrl+w'), ('find on the page', 'ctrl+f'), (None, 'Escape'), ('page down', 'Next'), (None, 'ctrl+l'), ('open a page', '/article/2'), ('back', 'alt+Left'), (None, 'ctrl+l'), ('open 24 photos', '/photos')]
    runs = {b.name: {what: [] for what, _ in steps if what} for b in browsers}
    for i in range(-1, args.runs):
        for b in browsers:
            home = Home(b.user)
            process = launch(b, home, b.command(home.path, [base + '/article/1']), screen)
            time.sleep(args.settle)
            # One that is there already, as its start would count otherwise.
            hands = subprocess.Popen(['xdotool', '-'], stdin=subprocess.PIPE, env={'DISPLAY': screen.name, 'PATH': '/usr/bin:/bin'})
            for what, press in steps:
                if press.startswith('/'): key(screen, 'type', base + press)
                time.sleep(0.4)
                last, begun, seen = screen.look(), time.perf_counter(), []
                hands.stdin.write(f'key {"Return" if press.startswith("/") else press}\n'.encode())
                hands.stdin.flush()
                while time.perf_counter() < (seen[-1] + 0.3 if seen else begun + 1):
                    frame = screen.look()
                    if frame != last: seen.append(time.perf_counter())
                    last = frame
                if what and i >= 0 and seen: runs[b.name][what].append([(t - begun) * 1000 for t in (seen[0], seen[-1])])
            hands.stdin.close()
            hands.wait()
            end(b, home, process, screen)
            home.close()
    for b in browsers:
        for what, all in runs[b.name].items():
            out.append({'test': 'moments', 'what': what, 'browser': b.name, 'raw': all, 'first': spread([r[0] for r in all]), 'last': spread([r[1] for r in all])})
            print(json.dumps({k: v for k, v in out[-1].items() if k != 'raw'}), flush=True)


def worked(home):
    """The milliseconds that all threads of a browser had a processor so far."""
    ns = 0
    for pid in family(home):
        try:
            for thread in os.listdir(f'/proc/{pid}/task'):
                with open(f'/proc/{pid}/task/{thread}/schedstat') as f: ns += int(f.read().split()[0])
        except OSError: pass
    return ns / 1e6


def race_idle(browsers, screen, base, args, out):
    """What a browser does while somebody only reads, with two tabs that do nothing: that costs battery."""
    for b in browsers:
        got = []
        for _ in range(args.memory_runs):
            home = Home(b.user)
            process = launch(b, home, b.command(home.path, [base + '/article/1', base + '/article/2']), screen)
            time.sleep(args.settle + 5)
            before = worked(home)
            time.sleep(30)
            got.append((worked(home) - before) / 30)
            end(b, home, process, screen)
            home.close()
        out.append({'test': 'idle', 'what': 'milliseconds of each second', 'browser': b.name, 'raw': got, 'ms': spread(got)})
        print(json.dumps({k: v for k, v in out[-1].items() if k != 'raw'}), flush=True)


def race_scripts(browsers, screen, base, args, out):
    """Speedometer 3.1 from a folder: git clone --depth 1 -b release/3.1 https://github.com/WebKit/Speedometer"""
    if not args.speedometer: raise SystemExit('Where is Speedometer? --speedometer FOLDER')
    Pages.speedometer = args.speedometer
    for b in browsers:
        home, Pages.score = Home(b.user), None
        process = launch(b, home, b.command(home.path, [f'{base}/speedometer/index.html?startAutomatically&iterationCount={args.iterations}']), screen)
        until = time.perf_counter() + 900
        while Pages.score is None and time.perf_counter() < until: time.sleep(0.5)
        screen.picture(f'{args.out}/{b.name}-speedometer.png')
        end(b, home, process, screen)
        home.close()
        out.append({'test': 'scripts', 'what': f'Speedometer 3.1, {args.iterations} rounds', 'browser': b.name, 'score': Pages.score})
        print(json.dumps(out[-1]), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('browsers', nargs='+', metavar='NAME=PROGRAM')
    p.add_argument('--out', required=True)
    p.add_argument('--user', default=pwd.getpwuid(os.getuid()).pw_name)
    p.add_argument('--only', default='start,headless,memory,tabs')
    p.add_argument('--runs', type=int, default=15)
    p.add_argument('--memory-runs', type=int, default=3)
    p.add_argument('--tab-runs', type=int, default=1)
    p.add_argument('--tabs', type=int, default=100)
    p.add_argument('--later', type=float, default=0, help='seconds until the memory of the tabs is looked at once more, as those sleep that nobody looks at')
    p.add_argument('--gap', type=float, default=0.5, help='seconds of rest before each start')
    p.add_argument('--settle', type=float, default=10, help='seconds before the memory is read')
    p.add_argument('--speedometer', help='its folder, for --only scripts')
    p.add_argument('--engine', default='https://www.google.com')
    p.add_argument('--pause', type=float, default=0.3, help='seconds between the last letter of a search and Enter')
    p.add_argument('--guess', choices=['on', 'off'], help='whether bloodbrowser hears words from the search engine while somebody types; without this, as it is installed')
    p.add_argument('--front', default='4285f4')
    p.add_argument('--hit', default='1a0dab')
    p.add_argument('--searches', default='front,new,again')
    p.add_argument('--settings', help='the SHA-256 of a public key that Chrome shall trust, for searchlike.mjs')
    p.add_argument('--iterations', type=int, default=5)
    p.add_argument('--cold', action='store_true', help='also start with an empty disk cache (root)')
    args = p.parse_args()
    user = pwd.getpwnam(args.user)
    browsers = [Browser(*x.split('=', 1), user) for x in args.browsers]
    os.makedirs(args.out, exist_ok=True)
    # With room for only five that wait, some of 100 tabs try again after 1, 3 or 7 seconds.
    http.server.ThreadingHTTPServer.request_queue_size = 256
    # The loop that looks at the screen never rests, and Python lets the server have a turn only every 5 ms by itself. No browser shall wait for that.
    sys.setswitchinterval(0.0001)
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Pages)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base, screen, out = f'http://127.0.0.1:{server.server_port}', Screen(), []
    with open('/proc/cpuinfo') as f: cpu = re.search(r'model name\s*: (.*)', f.read())
    with open('/proc/meminfo') as f: ram = int(re.search(r'MemTotal: +(\d+)', f.read()).group(1)) // 1024
    about = {'command': sys.argv, 'when': time.strftime('%Y-%m-%d %H:%M:%S %z'), 'cpu': cpu.group(1) if cpu else platform.machine(), 'cores': os.cpu_count(), 'memory MB': ram, 'kernel': platform.release(),
             'screen': f'Xvfb {WIDTH}x{HEIGHT}', 'browsers': {b.name: {'version': b.version, 'disk MB': round(b.disk(), 1)} for b in browsers}}
    print(json.dumps(about), flush=True)
    real = [b for b in browsers if b.kind != 'window']
    try:
        for part in args.only.split(','):
            if part == 'start': race_starts(browsers, screen, base, args, out)
            elif part == 'headless': race_headless(real, base, args, out)
            elif part == 'memory': race_memory(browsers, screen, base, args, out)
            elif part == 'tabs': race_tabs(real, screen, base, args, out)
            elif part == 'search': race_search(real, screen, base, args, out)
            elif part == 'idle': race_idle(real, screen, base, args, out)
            elif part == 'moments': race_moments(real, screen, base, args, out)
            elif part == 'scripts': race_scripts(real, screen, base, args, out)
            else: raise SystemExit(f'There is no part {part}')
            with open(f'{args.out}/{part}.json', 'w') as f: json.dump({'about': about, 'results': [r for r in out if r['test'] == part]}, f, indent=1)
    finally: screen.close()


if __name__ == '__main__': main()
