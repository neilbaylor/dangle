# Transition performance harness, part 3: where the script time of the heaviest frames went. Needs a trace recorded with `prof` (tperf.py ... prof).
#   python3 tperf_prof.py NAME MARK-PREFIX SECONDS [how many tasks=3] [occurrence=0]
# For the window that starts at the mark, takes the main-thread tasks with the most thread time and prints the sampled call stacks (innermost functions by self time,
# and by the game's own top-level callers), so a hitch can be named: a function, a line.
import sys, json, gzip, collections, bisect
name, mark, secs = sys.argv[1], sys.argv[2], float(sys.argv[3]); K = int((sys.argv[4:] or [3])[0]); OCC = int((sys.argv[5:] or [0])[0])
d = json.load(gzip.open(f'/tmp/m2/{name}.trace.json.gz')); ev = d['traceEvents'] if isinstance(d, dict) else d
marks = sorted((e['ts'], e['args']['data']['message'][2:], e['pid'], e['tid']) for e in ev if e.get('name') == 'TimeStamp' and e['args']['data']['message'].startswith('T:'))
pid, tid = marks[0][2], marks[0][3]
t0 = [t for t, s, *_ in marks if s.startswith(mark)][OCC]; t1 = t0 + secs * 1e6
nodes = {}; samples = []
for e in sorted((e for e in ev if e.get('name') == 'ProfileChunk' and e.get('pid') == pid), key=lambda e: e['ts']):
    cp = e['args']['data'].get('cpuProfile', {})
    for n in cp.get('nodes', []): nodes[n['id']] = n
start = {e['id']: e['args']['data']['startTime'] for e in ev if e.get('name') == 'Profile' and e.get('pid') == pid}
for e in sorted((e for e in ev if e.get('name') == 'ProfileChunk' and e.get('pid') == pid), key=lambda e: e['ts']):
    cp = e['args']['data'].get('cpuProfile', {}); t = start.setdefault(e['id'], e['ts'])
    for sid, dt in zip(cp.get('samples', []), e['args']['data'].get('timeDeltas', [])):
        t += dt; samples.append((t, sid, dt))
    start[e['id']] = t
samples.sort(); ST = [s[0] for s in samples]
def stack(i):
    out = []
    while i in nodes:
        c = nodes[i]['callFrame']; out.append(f"{c.get('functionName') or '(anon)'}@{c.get('url','').split('/')[-1]}:{c.get('lineNumber',0)+1}"); i = nodes[i].get('parent')
    return out
tasks = [e for e in ev if e.get('pid') == pid and e.get('tid') == tid and e.get('ph') == 'X' and e.get('name') == 'RunTask' and t0 <= e['ts'] < t1]
for t in sorted(tasks, key=lambda e: -e.get('tdur', e['dur']))[:K]:
    a, b = bisect.bisect_left(ST, t['ts']), bisect.bisect_right(ST, t['ts'] + t['dur'])
    selfc = collections.Counter(); top = collections.Counter(); n = 0
    for ts, sid, dt in samples[a:b]:
        st = stack(sid)
        if not st: continue
        selfc[st[0]] += dt; n += dt
        own = [f for f in st if 'game.js' in f or 'shell.js' in f or 'counter.js' in f]
        top[' < '.join(own[:3]) or st[0]] += dt
    print(f"task +{(t['ts']-t0)/1e6:.2f}s cpu {t.get('tdur',t['dur'])/1000:.1f} ms wall {t['dur']/1000:.1f} ms, sampled {n/1000:.1f} ms")
    for k, v in selfc.most_common(7): print(f'     self {v/1000:6.1f}  {k}')
    for k, v in top.most_common(7): print(f'     in   {v/1000:6.1f}  {k}')
