"""Has Chrome discard all tabs but the one in front, as its memory saver does, by the page chrome://discards. For `race.py`."""
import base64, json, os, socket, struct, time, urllib.request

LIST = """(async () => {
    const m = await import('chrome://discards/discards.mojom-webui.js')
    const from = m.DetailsProvider.getRemote()
    const { infos } = await from.getTabDiscardsInfo()
    let n = 0
    for (const tab of infos) if (tab.tabUrl.includes('/article/') && !tab.isActive) { await from.discardById(tab.id, REASON); n++ }
    return n
})()"""


class Wire:
    """As much of WebSocket as this takes."""
    def __init__(self, address):
        host, path = address.removeprefix('ws://').split('/', 1)
        name, port = host.split(':')
        self.s = socket.create_connection((name, int(port)), 60)
        self.s.sendall(f'GET /{path} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\nSec-WebSocket-Version: 13\r\n\r\n'.encode())
        self.f = self.s.makefile('rb')
        assert b' 101 ' in self.f.readline()
        while self.f.readline().strip(): pass
        self.id = 0

    def ask(self, method, **params):
        self.id += 1
        data, key = json.dumps({'id': self.id, 'method': method, 'params': params}).encode(), os.urandom(4)
        size = bytes([0x80 | len(data)]) if len(data) < 126 else b'\xfe' + struct.pack('>H', len(data))
        self.s.sendall(b'\x81' + size + key + bytes(b ^ key[i % 4] for i, b in enumerate(data)))
        while True:
            _, n = self.f.read(2)
            n = struct.unpack('>H', self.f.read(2))[0] if n == 126 else struct.unpack('>Q', self.f.read(8))[0] if n == 127 else n
            answer = json.loads(self.f.read(n))
            if answer.get('id') == self.id: return answer


def discard(profile):
    """Answers how many tabs it gave up. `profile`: the --user-data-dir of a Chrome with --remote-debugging-port=0."""
    with open(profile + '/DevToolsActivePort') as f: port = f.readline().strip()
    at = f'http://127.0.0.1:{port}/json'
    tab = json.load(urllib.request.urlopen(urllib.request.Request(at + '/new?chrome://discards', method='PUT')))
    time.sleep(2)
    wire = Wire(tab['webSocketDebuggerUrl'])
    answer = wire.ask('Runtime.evaluate', expression=LIST.replace('REASON', '0'), awaitPromise=True, returnByValue=True)
    urllib.request.urlopen(f'{at}/close/{tab["id"]}').read()
    n = answer.get('result', {}).get('result', {}).get('value')
    if n is None: raise SystemExit(f'Chrome did not discard its tabs: {answer}')
    return n
