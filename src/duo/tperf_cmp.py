# Transition performance harness, part 4: two (or more) traces side by side, one line per transition and build, every occurrence of a transition pooled.
#   python3 tperf_cmp.py BEFORE AFTER [MORE...]
# frame = the main thread's whole share of one frame (script + style + layout + paint; without the Commit step, see tperf_report.py), thread time under the throttle.
# task  = main-thread work outside frames (timers: the background build; input handlers).   ui = style+layout+prepaint+paint per frame.   raster = off the main thread.
import sys, collections
src = open(__file__.replace('tperf_cmp.py', 'tperf_report.py')).read().replace('\nmain()\n', '\n')
ns = {}
sys_argv = sys.argv
sys.argv = ['x']
exec(compile(src, 'tperf_report', 'exec'), ns)
names = sys_argv[1:]
rows = collections.OrderedDict()
for name in names:
    T = ns['load'](name)
    pres = lambda t: sum(e.get('tdur', e['dur']) for e in t['ev'] if e['name'] == 'Commit')
    for label, tag, w in ns['windows'](T):
        ts = [t for t in T['tasks'] if w[0] <= t['ts'] < w[1]]
        r = rows.setdefault(label, {}).setdefault(name, dict(f=[], o=[], secs=0, ui=0, script=0, ras=0, paints=0, styles=0, n=0, gc=0))
        r['n'] += 1
        r['secs'] += (w[1] - w[0]) / 1e6
        for t in ts:
            (r['f'] if t['raf'] else r['o']).append((t['cpu'] - (pres(t) if t['raf'] else 0)) / 1000)
            r['ui'] += sum(t['self'].get(k, 0) for k in ('style', 'layout', 'prepaint', 'paint')) / 1000
            r['script'] += t['self'].get('script', 0) / 1000
            r['gc'] += t['self'].get('gc', 0) / 1000
            r['paints'] += sum(1 for e in t['ev'] if e['name'] == 'Paint')
            r['styles'] += sum(1 for e in t['ev'] if e['name'] == 'UpdateLayoutTree')
        r['ras'] += sum(e.get('tdur', e['dur']) for e in T['other'].get('RasterTask', []) if w[0] <= e['ts'] < w[1]) / 1000
pct = ns['pct']
print(f"{'transition':46s} {'build':6s} {'runs':>4s} {'frames':>6s} | frame ms: {'worst':>6s} {'p95':>5s} {'med':>5s} {'>16.7':>5s} {'>33':>4s} | tasks: {'worst':>6s} {'>16.7':>5s} {'>50':>4s} | {'ui/frame':>8s} {'script/frame':>12s} | {'raster ms/s':>11s} {'paints/s':>8s} {'styles/s':>8s}")
for label, d in rows.items():
    for name in names:
        r = d.get(name)
        if not r:
            continue
        f, o, n = r['f'], r['o'], max(1, len(r['f']))
        print(f"{label[:46]:46s} {name[:6]:6s} {r['n']:4d} {len(f):6d} |           {max(f, default=0):6.1f} {pct(f, .95):5.1f} {pct(f, .5):5.1f} {sum(x > 16.7 for x in f):5d} {sum(x > 33.3 for x in f):4d} |        {max(o, default=0):6.1f} {sum(x > 16.7 for x in o):5d} {sum(x > 50 for x in o):4d} | {r['ui'] / n:8.2f} {r['script'] / n:12.2f} | {r['ras'] / r['secs']:11.0f} {r['paints'] / r['secs']:8.0f} {r['styles'] / r['secs']:8.0f}")
