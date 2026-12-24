"""Time from starting the process until the X server confirms the first full frame, on a private X server.
Usage: start.py BINARY [-n RUNS] [--gap SECONDS] [--display :0] [--under MS]"""
import argparse, os, statistics, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../tests"))
from x import Server

p = argparse.ArgumentParser()
p.add_argument("bin"); p.add_argument("-n", type=int, default=50)
p.add_argument("--gap", type=float, default=0, help="rest before each start; 0.15 lets the CPU go idle")
p.add_argument("--display", help="measure on this display, such as a real desktop, instead of a private one")
p.add_argument("--under", type=float, help="exit 1 when the median is not under this many ms")
a = p.parse_args()

def once(env):
    r, w = os.pipe()
    t0 = time.perf_counter_ns()
    pid = os.posix_spawn(a.bin, [a.bin], env, file_actions=[(os.POSIX_SPAWN_DUP2, w, 1)])
    os.close(w); got = os.read(r, 6); t1 = time.perf_counter_ns()
    os.close(r); os.waitpid(pid, 0)
    if got != b"shown\n": sys.exit(f"no first frame: {got}")
    return (t1 - t0) / 1e6

def measure(env):
    t = []
    for i in range(a.n + 3):  # three to warm up
        time.sleep(a.gap); t.append(once({**env, "BLOODBROWSER_ONCE": "1"}))
    return sorted(t[3:])

if a.display: t = measure({**os.environ, "DISPLAY": a.display})
else:
    with Server() as s: t = measure(s.env)
mid = statistics.median(t)
print(f"empty window, gap {a.gap}: median {mid:.2f} ms, p95 {t[int(len(t) * .95)]:.2f}, min {t[0]:.2f}, max {t[-1]:.2f}, runs {len(t)}")
sys.exit(a.under is not None and mid >= a.under)
