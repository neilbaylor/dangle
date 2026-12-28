# Transition performance harness, part 2: reads the trace(s) written by tperf.py and prints, per transition, what the main thread did.
#   python3 tperf_report.py NAME [NAME2 ...] [-v] [-anim] [-json]
# For each window (a transition, from its mark to a fixed time after it):
#   frames  = main-thread tasks that ran an animation frame (script + style + layout + paint + commit of that frame); cpu = thread time
#             (with the throttle, thread time is what a slower core would spend; time spent waiting on this machine's software GL is NOT in it),
#             wall = clock time of the task (includes waiting on the GPU process: do not trust on this machine)
#             The frame's Commit step is left out of the frame numbers: on this machine it is where the WebGL canvas is copied for the (software)
#             compositor, 6-10 ms a frame at 4x, which a phone does not do.
#   tasks   = every other main-thread task (timers, the background build's slices, input)
#   split   = self time by kind: script, gc, style, layout, prepaint, paint, layerize+commit, other; and what ran off the main thread (raster, compositor)
# -anim lists every CSS/Web animation Chromium started, and whether it ran on the compositor (and if not, why).
import sys, json, gzip, bisect, collections

ARGS = [x for x in sys.argv[1:] if not x.startswith('-')]
V = '-v' in sys.argv
ANIM = '-anim' in sys.argv
JS = '-json' in sys.argv
KIND = {
    'script': ['FunctionCall', 'EvaluateScript', 'v8.compile', 'v8.run', 'FireAnimationFrame', 'TimerFire', 'EventDispatch', 'RunMicrotasks', 'v8.callFunction', 'V8.DeoptimizeCode', 'v8.produceCache', 'v8.compileModule', 'FireIdleCallback', 'XHRReadyStateChange', 'v8.parseOnBackground', 'V8.CompileCode', 'V8.OptimizeCode', 'v8.wasm.compiledModule', 'ParseHTML', 'V8.FinalizeDeserialization', 'v8.callModuleMethodSafe'],
    'gc': ['MinorGC', 'MajorGC', 'V8.GCScavenger', 'V8.GCCompactor', 'V8.GCFinalizeMC', 'V8.GCIncrementalMarking', 'V8.GCIncrementalMarkingStart', 'V8.GCIncrementalMarkingFinalize', 'BlinkGC.AtomicPhase', 'V8.GC_MC_BACKGROUND_MARKING', 'V8.GC_TIME_TO_SAFEPOINT', 'V8.GCDeoptMarkedAllocationSites', 'CppGC.IncrementalSweep', 'V8.GC_MARK_COMPACTOR', 'V8.GC_SCAVENGER', 'V8.GC_MC_INCREMENTAL', 'V8.GC_MC_COMPLETE_SWEEPING'],
    'style': ['UpdateLayoutTree', 'RecalculateStyles', 'ScheduleStyleRecalculation', 'ParseAuthorStyleSheet', 'StyleInvalidatorInvalidationTracking', 'UpdateStyle'],
    'layout': ['Layout', 'UpdateLayerTree', 'HitTest', 'IntersectionObserverController::computeIntersections'],
    'prepaint': ['PrePaint'],
    'paint': ['Paint', 'PaintImage', 'Decode Image', 'Decode LazyPixelRef', 'ImageDecodeTask', 'Draw LazyPixelRef'],
    'commit': ['Layerize', 'Commit', 'CompositeLayers', 'UpdateLayer', 'Layerize'],
    'anim': ['Animation', 'BeginMainThreadFrame', 'AnimationFrame', 'Animate'],
}
K = {n: k for k, ns in KIND.items() for n in ns}
WIN = [  # (label, from-mark prefix, seconds or to-mark, which occurrences)
    ('1 open: build first rink', 'NAV', 'hold-:', None),
    ('2 home entrance (live +2.4s)', 'hold-:', 2.4, [0]),
    ('2b other rink building', 'hold-:', 'two', [0]),
    ('2c home idle', 'idle:home', 'idle:home-end', None),
    ('3 tap to start (+2.6s)', 'tap:start', 2.6, None),
    ('3 tap to start, 2nd time, other look (+2.6s)', 'tap:start2', 2.6, None),
    ('3e tap to start, other rink still building', 'tap:start-early', 2.6, None),
    ('rush (pickup to shot)', 'picked:', 'shot:', None),
    ('4 shot -> letters -> wait screen (+2.2s)', 'shot:', 2.2, None),
    ('4b lamp show (+2.2..6s after shot)', 'shot:', (2.2, 6.0), None),
    ('4c between shots idle', 'idle:wait', 'idle:wait-end', None),
    ('4d goal lamp show on demand (+5.6s)', 'lamp:', 5.6, None),
    ('5 tap for next shot (+1.5s)', 'tap:next', 1.5, None),
    ('6b look switch between shots (+1.6s)', 'tap:era-wait', 1.6, None),
    ('6c hand switch between shots (+1.5s)', 'tap:hand-wait', 1.5, None),
    ('7 home via corner logo (+1s)', 'tap:home', 1.0, None),
    ('6a look switch at home (+1.2s)', 'tap:era-home', 1.2, None),
    ('6d hand switch at home (+0.7s)', 'tap:hand-home', 0.7, None),
    ('play idle (mid rush)', 'idle:play', 'idle:play-end', None),
]


def pct(xs, q):
    if not xs:
        return 0
    s = sorted(xs)
    return s[min(len(s) - 1, int(q * len(s)))]


def load(name):
    f = name if '/' in name else f'/tmp/m2/{name}.trace.json.gz'
    d = json.load(gzip.open(f))
    ev = d['traceEvents'] if isinstance(d, dict) else d
    marks = [(e['ts'], e['args']['data']['message'][2:], e['pid'], e['tid']) for e in ev if e.get('name') == 'TimeStamp' and e['args']['data']['message'].startswith('T:')]
    marks.sort()
    pid, tid = marks[0][2], marks[0][3]
    names = {(e['pid'], e['tid']): e['args']['name'] for e in ev if e.get('ph') == 'M' and e.get('name') == 'thread_name'}
    nav = min(e['ts'] for e in ev if e.get('pid') == pid and e.get('tid') == tid and e.get('ph') == 'X')
    main = sorted((e for e in ev if e.get('pid') == pid and e.get('tid') == tid and e.get('ph') == 'X' and 'dur' in e), key=lambda e: (e['ts'], -e['dur']))
    # self time by kind, per top-level task
    tasks = []
    stack = []
    cur = None
    for e in main:
        ts, du = e['ts'], e['dur']
        while stack and stack[-1][0] <= ts:
            stack.pop()
        if not stack:
            cur = {'ts': ts, 'dur': du, 'cpu': e.get('tdur', du), 'name': e['name'], 'self': collections.Counter(), 'raf': False, 'ev': [], 'fn': collections.Counter()}
            tasks.append(cur)
        else:
            # take this event's time out of its parent's self time
            par = stack[-1]
            par[1]['self'][par[2]] -= e.get('tdur', du)
        k = K.get(e['name'], 'other' if not stack else stack[-1][2])  # unknown events count as their parent's kind
        cur['self'][k] += e.get('tdur', du)
        if e['name'] in ('FireAnimationFrame', 'BeginMainThreadFrame'):
            cur['raf'] = True
        if e['name'] in ('Paint', 'UpdateLayoutTree', 'Layout', 'MinorGC', 'MajorGC', 'TimerFire', 'EventDispatch', 'PrePaint', 'Layerize', 'Commit', 'V8.GCScavenger'):
            cur['ev'].append(e)
        if e['name'] == 'FunctionCall':
            dd = e['args'].get('data', {})
            cur['fn'][f"{dd.get('functionName','?')}@{dd.get('url','').split('/')[-1]}:{dd.get('lineNumber','')}"] += e.get('tdur', du)
        stack.append((ts + du, cur, k))
    other = collections.defaultdict(list)
    for e in ev:
        if e.get('ph') == 'X' and 'dur' in e and (e['pid'], e['tid']) != (pid, tid):
            n = names.get((e['pid'], e['tid']), '')
            if e['name'] in ('RasterTask', 'ImageDecodeTask') or (n.startswith('Compositor') and e['name'] in ('DrawFrame', 'ActivateLayerTree', 'RunTask')):
                other[e['name']].append(e)
    anims = [e for e in ev if e.get('name') == 'Animation' and e.get('cat', '').find('blink.animations') >= 0]
    draws = sorted(e['ts'] for e in ev if e.get('name') == 'DrawFrame' and e.get('pid') == pid)
    return dict(marks=marks, nav=nav, tasks=tasks, other=other, anims=anims, draws=draws, ev=ev)


def windows(T):
    m = T['marks']
    out = []
    for label, a, b, pick in WIN:
        hit = lambda s, a: s.startswith(a) if a.endswith(':') else s == a
        starts = [T['nav']] if a == 'NAV' else [t for t, s, *_ in m if hit(s, a)]
        n = 0
        for i, t in enumerate(starts):
            if pick is not None and i not in pick:
                continue
            tag = '' if a == 'NAV' else next(s for tt, s, *_ in m if tt == t and hit(s, a))
            if isinstance(b, str):
                e = next((tt for tt, s, *_ in m if tt > t and hit(s, b)), None)
                if e is None:
                    continue
                w = (t, e)
            elif isinstance(b, tuple):
                w = (t + b[0] * 1e6, t + b[1] * 1e6)
            else:
                w = (t, t + b * 1e6)
            n += 1
            out.append((label, tag, w))
    return out


def stat(T, w):
    a, b = w
    ts = [t for t in T['tasks'] if a <= t['ts'] < b]
    fr = [t for t in ts if t['raf']]
    ot = [t for t in ts if not t['raf']]
    split = collections.Counter()
    for t in ts:
        split.update(t['self'])
    iv = [(fr[i + 1]['ts'] - fr[i]['ts']) / 1000 for i in range(len(fr) - 1)]
    ras = sum(e.get('tdur', e['dur']) for e in T['other'].get('RasterTask', []) if a <= e['ts'] < b) / 1000
    nras = sum(1 for e in T['other'].get('RasterTask', []) if a <= e['ts'] < b)
    evs = collections.Counter()
    area = 0
    for t in ts:
        for e in t['ev']:
            evs[e['name']] += 1
            if e['name'] == 'Paint':
                c = e['args'].get('data', {}).get('clip')
                if c:
                    area += abs((c[2] - c[0]) * (c[5] - c[1]))
    pres = lambda t: sum(e.get('tdur', e['dur']) for e in t['ev'] if e['name'] == 'Commit')  # handing the WebGL canvas to the compositor: a copy on this machine, nothing on a phone
    fc = [(t['cpu'] - pres(t)) / 1000 for t in fr]
    fw = [t['dur'] / 1000 for t in fr]
    oc = [t['cpu'] / 1000 for t in ot]
    fn = collections.Counter()
    for t in ts:
        fn.update(t['fn'])
    return dict(
        secs=(b - a) / 1e6, frames=len(fr), cpu_worst=max(fc, default=0), cpu_p95=pct(fc, 0.95), cpu_med=pct(fc, 0.5), over16=sum(x > 16.7 for x in fc), over33=sum(x > 33.3 for x in fc), over8=sum(x > 8.3 for x in fc),
        wall_worst=max(fw, default=0), wall_p95=pct(fw, 0.95), iv_worst=max(iv, default=0), iv_med=pct(iv, 0.5),
        task_worst=max(oc, default=0), task_p95=pct(oc, 0.95), task_over8=sum(x > 8.3 for x in oc), task_over16=sum(x > 16.7 for x in oc), task_over50=sum(x > 50 for x in oc), tasks=len(ot), task_sum=sum(oc),
        split={k: v / 1000 for k, v in split.items()}, raster_ms=ras, raster_n=nras, evs=dict(evs), paint_area=area, fn=fn.most_common(6),
        worst=sorted(ts, key=lambda t: -(t['cpu'] - pres(t)))[:3], a=a, present=sum(pres(t) for t in fr) / 1000,
    )


def main():
    R = {}
    for name in ARGS:
        T = load(name)
        print(f'==== {name}: marks ' + ' '.join(f"{s}@{(t-T['nav'])/1e6:.1f}" for t, s, *_ in T['marks'] if not s.startswith('idle')) if V else f'==== {name}')
        print(f"{'transition':52s} {'s':>5s} {'frm':>4s} | frame cpu ms: {'worst':>6s} {'p95':>6s} {'med':>5s} {'>8':>3s} {'>16':>3s} {'>33':>3s} | other tasks: {'worst':>6s} {'>8':>3s} {'>16':>3s} {'>50':>3s} | per frame: script  gc style layout prepaint paint commit | raster ms  paints  styles")
        for label, tag, w in windows(T):
            s = stat(T, w)
            R[(name, label, tag)] = s
            n = max(1, s['frames'])
            sp = s['split']
            print(
                f"{(label+' ['+tag.split(':')[-1]+']')[:52]:52s} {s['secs']:5.1f} {s['frames']:4d} |               {s['cpu_worst']:6.1f} {s['cpu_p95']:6.1f} {s['cpu_med']:5.1f} {s['over8']:3d} {s['over16']:3d} {s['over33']:3d} |              {s['task_worst']:6.1f} {s['task_over8']:3d} {s['task_over16']:3d} {s['task_over50']:3d} |"
                f"           {sp.get('script',0)/n:6.2f} {sp.get('gc',0)/n:4.2f} {sp.get('style',0)/n:5.2f} {sp.get('layout',0)/n:5.2f} {sp.get('prepaint',0)/n:7.2f} {sp.get('paint',0)/n:6.2f} {(sp.get('commit',0)+sp.get('anim',0)+sp.get('other',0)-s['present'])/n:6.2f} | {s['raster_ms']:8.0f} {s['evs'].get('Paint',0):6d} {s['evs'].get('UpdateLayoutTree',0):6d}"
            )
            if V:
                for t in s['worst']:
                    top = ', '.join(f'{k} {v/1000:.1f}' for k, v in t['self'].most_common(4) if v > 300)
                    fnn = ', '.join(f'{k} {v/1000:.1f}' for k, v in t['fn'].most_common(2))
                    print(f"      worst: +{(t['ts']-s['a'])/1e6:5.2f}s cpu {(t['cpu']-sum(e.get('tdur', e['dur']) for e in t['ev'] if e['name'] == 'Commit'))/1000:6.1f} wall {t['dur']/1000:6.1f} {'frame' if t['raf'] else t['name']}: {top} | {fnn}")
        if ANIM:
            seen = {}
            for e in T['anims']:
                d = e.get('args', {}).get('data', {})
                if e.get('ph') == 'b':
                    seen[e.get('id2', {}).get('local', e.get('id'))] = dict(ts=e['ts'], **d)
                elif e.get('ph') == 'n' and d:
                    seen.setdefault(e.get('id2', {}).get('local', e.get('id')), {}).update(d)
            agg = collections.Counter()
            for i, d in seen.items():
                agg[(d.get('displayName') or d.get('name') or '?', d.get('compositeFailed'), ','.join(d.get('unsupportedProperties', []) or []))] += 1
            print('animations started: name, compositeFailed mask (0 = on the compositor), unsupported properties, count')
            for (n, cf, up), k in sorted(agg.items(), key=lambda x: str(x)):
                print(f'   {n:14s} failed={cf} {up:30s} x{k}')
    if JS:
        json.dump({'|'.join(k): {x: y for x, y in v.items() if x not in ('worst', 'fn')} for k, v in R.items()}, open(f'/tmp/m2/{ARGS[0]}.report.json', 'w'))


main()
