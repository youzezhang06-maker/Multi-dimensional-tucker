"""Generate the experiment tables, the benchmark figure and the numbers quoted in the text from the result files.
  data/synth/stream_*.json          synthetic streams (stream_exp.py)
  data/bench_single*.json           single STITCH benchmark (bench_single.py); the copy in data/real is preferred
  data/real/q0_<name>_<variant>.json, data/real/q1_<name>_<T>_<D1>.json   real data (mdexp.py)
Writes sec/gen_*.tex. Missing results become dashes in tables and red TODO marks in the text."""
import json, glob, os, math
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA, SEC = os.path.join(ROOT, 'data'), os.path.join(ROOT, 'sec')
NAMES = ['AirQuality', 'Traffic', 'USStock', 'KRStock']
TODO, DASH = r'\todo{?}', '--'
NARROW = 16                                                      # a query range of at most this many indices is "narrow"

def load(p):
    try: return json.load(open(p))
    except (OSError, ValueError): return None

def num(x, unit=1.0):
    """3 significant digits at most, no exponent"""
    x = x * unit
    if x >= 100: return '%.0f' % x
    if x >= 10: return '%.1f' % x
    if x >= 1: return '%.2f' % x
    return '%.3f' % x

def sci(x):
    if x == 0: return '0'
    e = int(math.floor(math.log10(abs(x)))); m = x / 10 ** e
    return r'%.1f\times10^{%d}' % (m, e)

def spd(a, b): return '%.1f' % (a / b)
def spd2(a, b): return '%.2f' % (a / b)
def rng(vals, f):
    vals = [v for v in vals if v is not None]
    if not vals: return TODO
    lo, hi = min(vals), max(vals)
    return f(lo) if f(lo) == f(hi) else f(lo) + '--' + f(hi)

macros = {}
def macro(name, val): macros[name] = val

# ------------------------------------------------------------------ single STITCH benchmark (figure)
bench = load(os.path.join(DATA, 'real', 'bench_single.json')) or load(os.path.join(DATA, 'bench_single_cloud.json')) or []
colors = ['blue', 'red!80!black', 'green!50!black']
panels = []
for (p, r) in [(4, 5), (3, 8)]:
    rows = [b for b in bench if b['p'] == p and b['r'] == r]
    Ds = sorted({b['D'] for b in rows}); plots = []
    for c, D in zip(colors, Ds):
        pts = sorted((2 ** b['h'], b['orig'] * 1e3, b['restr'] * 1e3) for b in rows if b['D'] == D)
        plots.append(r'\addplot[%s,mark=*,mark size=1.2pt] coordinates {%s};' % (c, ' '.join('(%d,%.3f)' % (x, o) for x, o, _ in pts)))
        plots.append(r'\addlegendentry{$D=%d$}' % D)
        plots.append(r'\addplot[%s,dashed,mark=o,mark size=1.2pt,forget plot] coordinates {%s};' % (c, ' '.join('(%d,%.3f)' % (x, s) for x, _, s in pts)))
    panels.append(r"""\begin{tikzpicture}
\begin{axis}[width=0.56\columnwidth,height=0.5\columnwidth,xmode=log,log basis x=2,ymode=log,
  xlabel={time length},ylabel={ms},title={$p=%d$, $r=%d$},title style={font=\footnotesize},
  tick label style={font=\scriptsize},label style={font=\scriptsize},legend style={font=\tiny,at={(0.03,0.97)},anchor=north west},
  legend cell align=left,ymin=2,ymax=1000]
%s
\end{axis}
\end{tikzpicture}""" % (p, r, '\n'.join(plots)))
open(os.path.join(SEC, 'gen_bench.tex'), 'w').write('%\n'.join(panels) + '\n')
if bench:
    macro('bsSpeedup', rng([b['orig'] / b['restr'] for b in bench], lambda v: '%.1f' % v))
    macro('bsRestr', rng([b['restr'] * 1e3 for b in bench], lambda v: '%.0f' % v))
    big = [b for b in bench if b['h'] == max(x['h'] for x in bench)]
    macro('bsMax', '%.0f' % max(b['orig'] / b['restr'] for b in bench))
    macro('bsSpeedupLong', rng([b['orig'] / b['restr'] for b in big], lambda v: '%.0f' % v))
    macro('bsLongest', str(2 ** max(x['h'] for x in bench)))
    macro('bsSource', 'device' if load(os.path.join(DATA, 'real', 'bench_single.json')) else 'cloud')

# ------------------------------------------------------------------ synthetic streams
syn = []
for f in sorted(glob.glob(os.path.join(DATA, 'synth', 'stream_*.json'))):
    d = load(f); kind = os.path.basename(f).split('_')[1]
    if kind == 'tucket': o, s, q = d['orig_stitch_s'], d['restr_stitch_s'], 0
    else: o, s, q = d['orig']['static_s'] + d['orig']['time_s'], d['restr']['static_s'] + d['restr']['time_s'], 1
    e = d['errors']
    syn.append(dict(q=q, p=d['p'], D=d['D'], r=d['r'], T=d['T'], o=o, s=s, leaf=d['leaf_als_s'],
                    err=float(np.mean([x['orig'] for x in e])), als=float(np.mean([x['als'] for x in e if x['als'] is not None])),
                    diff=max(abs(x['restr'] - x['orig']) for x in e)))
syn.sort(key=lambda z: (z['q'], z['D'], z['T']))
lines = []
for z in syn:
    lines.append(r'%d & %d & %d & %d & %s & %s & %s & %.3f & %.3f \\' % (
        z['q'], z['D'], z['r'], z['T'], num(z['o']), num(z['s']), spd(z['o'], z['s']), z['err'], z['als']))
open(os.path.join(SEC, 'gen_synth.tex'), 'w').write('\n'.join(lines) + '\n\\bottomrule\n')
if syn:
    macro('syDiff', '$' + sci(max(z['diff'] for z in syn)) + '$')
    q0 = [z for z in syn if z['q'] == 0]; q1 = [z for z in syn if z['q'] == 1]
    macro('syTucketSpeedup', rng([z['o'] / z['s'] for z in q0], lambda v: '%.1f' % v))
    macro('syNestedSpeedup', rng([z['o'] / z['s'] for z in q1], lambda v: '%.2f' % v))
    macro('syGap', rng([100 * (z['err'] / z['als'] - 1) for z in syn], lambda v: '%.0f' % v))
    if q0:
        a = q0[-1]
        macro('syTucketTotal', '%s~s to %s~s' % (num(a['leaf'] + a['o']), num(a['leaf'] + a['s'])))
        macro('syTucketPerOrig', rng([1e3 * z['o'] / (z['T'] - 1) for z in q0], lambda v: '%.1f' % v))
        macro('syTucketPerSub', rng([1e3 * z['s'] / (z['T'] - 1) for z in q0], lambda v: '%.1f' % v))
        macro('syTucketT', '%d to %d' % (min(z['T'] for z in q0), max(z['T'] for z in q0)))
    if q1:
        Tfix = 64                                                   # compare the sizes D at one stream length
        byD = {z['D']: z['o'] / z['s'] for z in q1 if z['T'] == Tfix}
        macro('syNestedByD', ', '.join(r'%.2f$\times$ for $D=%d$' % (v, D) for D, v in sorted(byD.items())))
        macro('syNestedT', str(Tfix))

# ------------------------------------------------------------------ real data, q = 0 on the full streams
q0rows, sp_st, sp_ins, sp_max, ndiff, leaf_share = [], [], [], [], [], []
for n in NAMES:
    o = load(os.path.join(DATA, 'real', 'q0_%s_orig.json' % n)); s = load(os.path.join(DATA, 'real', 'q0_%s_restr.json' % n))
    if not (o and s):
        q0rows.append(r'%s & %s \\' % (n, ' & '.join([DASH] * 10))); continue
    sp_st.append(o['stitch_s'] / s['stitch_s']); sp_ins.append(o['insert_total_s'] / s['insert_total_s'])
    sp_max.append(o['insert_max_s'] / s['insert_max_s'])
    ndiff.append(max(abs(a['rel_err'] - b['rel_err']) for a, b in zip(o['node_errors'], s['node_errors'])))
    leaf_share.append(o['leaf_als_s'] / o['insert_total_s'])
    q0rows.append(r'%s & %d & %s & %s & %s & %s & %s & %s & %s & %s & %s \\' % (
        n, o['T'], num(o['stitch_s']), num(s['stitch_s']), spd(o['stitch_s'], s['stitch_s']),
        num(o['insert_total_s']), num(s['insert_total_s']), spd(o['insert_total_s'], s['insert_total_s']),
        num(o['insert_max_s'], 1e3), num(s['insert_max_s'], 1e3), spd(o['insert_max_s'], s['insert_max_s'])))
open(os.path.join(SEC, 'gen_q0.tex'), 'w').write('\n'.join(q0rows) + '\n\\bottomrule\n')
macro('qzStitch', rng(sp_st, lambda v: '%.1f' % v)); macro('qzInsert', rng(sp_ins, lambda v: '%.2f' % v))
macro('qzWorst', rng(sp_max, lambda v: '%.1f' % v))
macro('qzDiff', ('$' + sci(max(ndiff)) + '$') if ndiff else TODO)
macro('qzLeafShare', rng([100 * v for v in leaf_share], lambda v: '%.0f' % v))

# ------------------------------------------------------------------ real data, q = 1: earlier small slices (256 x 64)
sm = [load(os.path.join(DATA, 'real', 'q1_%s_256_64.json' % n)) for n in NAMES]; sm = [d for d in sm if d]
if sm:
    macro('smBuild', rng([(d['build_orig']['static_s'] + d['build_orig']['time_s']) / (d['build_restr']['static_s'] + d['build_restr']['time_s']) for d in sm], lambda v: '%.2f' % v))

# ------------------------------------------------------------------ real data, q = 1 on long slices (whole stream x 64)
def full(n):
    fs = sorted(glob.glob(os.path.join(DATA, 'real', 'q1full_%s_*_64_als20.json' % n))) or \
         sorted(glob.glob(os.path.join(DATA, 'real', 'q1full_%s_*_64.json' % n)))
    return load(fs[-1]) if fs else None
def tals(x): return x['time_als']      # latency baseline: the reference Tucker-ALS, timed in the same run as the other methods
def ok(x): return all(np.isfinite(x[k]) for k in ('err_als', 'err_ours', 'err_tucket_cut')) and x['err_als'] > 0
brows, qrows, sp_s, sp_t, sp_b, sp_m, qd, med_o, med_c, wins, nq, lat, bo_tot, tk_tot, Ts, skipped, a20, a20n = \
    [], [], [], [], [], [], [], [], [], [], [], {}, [], [], [], 0, [], []
for n in NAMES:
    d = full(n)
    if not d:
        brows.append(r'%s & %s \\' % (n, ' & '.join([DASH] * 11))); qrows.append(r'%s & %s \\' % (n, ' & '.join([DASH] * 10))); continue
    bo, bs = d['build_orig'], d['build_restr']; to, ts = bo['static_s'] + bo['time_s'], bs['static_s'] + bs['time_s']
    sp_s.append(bo['static_s'] / bs['static_s']); sp_t.append(bo['time_s'] / bs['time_s']); sp_b.append(to / ts)
    sp_m.append(bo['insert_max_s'] / bs['insert_max_s']); bo_tot.append(to); tk_tot.append(d['build_tucket_stitch_s']); Ts.append(d['T'])
    brows.append(r'%s & %d & %s & %s & %s & %s & %s & %s & %s & %s & %s & %s \\' % (
        n, d['T'], num(bo['static_s']), num(bs['static_s']), spd2(bo['static_s'], bs['static_s']),
        num(bo['time_s']), num(bs['time_s']), spd2(bo['time_s'], bs['time_s']), spd2(to, ts),
        num(bo['insert_max_s'], 1e3), num(bs['insert_max_s'], 1e3), spd(bo['insert_max_s'], bs['insert_max_s'])))
    allrows = d['query_rows']; R = [x for x in allrows if x['set'] == 'random' and ok(x)]
    skipped += sum(1 for x in allrows if not ok(x))
    ea = np.array([x['err_als'] for x in R]); eo = np.array([x['err_ours'] for x in R]); ec = np.array([x['err_tucket_cut'] for x in R])
    xo, xc = 100 * (eo / ea - 1), 100 * (ec / ea - 1)
    med_o.append(float(np.median(xo))); med_c.append(float(np.median(xc))); wins.append(int((eo < ec).sum())); nq.append(len(R))
    qd.append(max(x['diff_orig_restr'] for x in allrows))
    for k in ('time_ours', 'time_ours_restr', 'time_tucket_cut'):
        lat.setdefault(k, []).append(1e3 * float(np.mean([x[k] for x in R])))
    lat.setdefault('time_als', []).append(1e3 * float(np.mean([tals(x) for x in R])))
    lat.setdefault('time_als_tight', []).append(1e3 * float(np.mean([x['time_als'] for x in R])))
    if all('err_als20' in x for x in R):
        a20.extend(100 * (x['err_als20'] / x['err_als'] - 1) for x in R); a20n.append(n)
    qrows.append(r'%s & %.3f & %.3f & %.3f & %.1f & %.1f & %d/%d & %s & %s & %s & %s \\' % (
        n, ea.mean(), eo.mean(), ec.mean(), np.median(xo), np.median(xc), (eo < ec).sum(), len(R),
        num(lat['time_ours'][-1]), num(lat['time_ours_restr'][-1]), num(lat['time_tucket_cut'][-1]), num(lat['time_als'][-1])))
open(os.path.join(SEC, 'gen_q1build.tex'), 'w').write('\n'.join(brows) + '\n\\bottomrule\n')
open(os.path.join(SEC, 'gen_q1query.tex'), 'w').write('\n'.join(qrows) + '\n\\bottomrule\n')
macro('qoBuildStatic', rng(sp_s, lambda v: '%.2f' % v)); macro('qoBuildTime', rng(sp_t, lambda v: '%.2f' % v))
macro('qoBuild', rng(sp_b, lambda v: '%.2f' % v)); macro('qoInsMax', rng(sp_m, lambda v: '%.1f' % v))
macro('qoBuildOurs', rng([v / 60 for v in bo_tot], lambda v: '%.0f' % v)); macro('qoBuildTucket', rng(tk_tot, lambda v: '%.0f' % v))
macro('qoLeafFull', rng([full(n)['leaf_single_pos_als_s'] for n in NAMES if full(n)], lambda v: '%.0f' % v))
macro('qoDiff', ('$' + sci(max(qd)) + '$') if qd else TODO)
macro('qoMedOurs', rng(med_o, lambda v: '%.1f' % v)); macro('qoMedCut', rng(med_c, lambda v: '%.1f' % v))
macro('qoWins', ('%d of %d' % (sum(wins), sum(nq))) if nq else TODO)
for k, m in (('time_ours', 'qoLatOurs'), ('time_ours_restr', 'qoLatOursSub'), ('time_tucket_cut', 'qoLatCut'), ('time_als', 'qoLatALS')):
    macro(m, rng(lat.get(k, []), lambda v: num(v)))
if lat.get('time_als'):
    names_ok = [n for n in NAMES if full(n)]
    flo = lambda v: '%d' % int(math.floor(v))
    macro('qoLatRatio', rng([a / b for a, b in zip(lat['time_als'], lat['time_ours_restr'])], flo))
    macro('qoLatRatioBig', rng([a / b for n, a, b in zip(names_ok, lat['time_als'], lat['time_ours_restr']) if n != 'AirQuality'], flo))
    meds = []
    for n in names_ok:
        if n == 'AirQuality': continue
        R_ = [x for x in full(n)['query_rows'] if x['set'] == 'random' and ok(x)]
        meds.append(float(np.median([tals(x) / x['time_ours_restr'] for x in R_])))
    macro('qoLatRatioMedBig', rng(meds, flo))
else: macro('qoLatRatio', TODO); macro('qoLatRatioBig', TODO); macro('qoLatRatioMedBig', TODO)
macro('qoSkipped', str(skipped))
macro('alsTwentyGap', ('%.2f' % float(np.median(a20))) if a20 else TODO)
macro('alsTwentySets', ', '.join(a20n[:-1]) + ' and ' + a20n[-1] if len(a20n) > 1 else (a20n[0] if a20n else TODO))
macro('alsTwentyMax', ('%.1f' % float(np.max(a20))) if a20 else TODO)
if lat.get('time_als_tight'):
    macro('qoLatALSTight', rng(lat['time_als_tight'], lambda v: num(v)))

# ------------------------------------------------------------------ same, width set (20 queries per width M)
dcol = dict(zip(NAMES, ['blue', 'red!80!black', 'green!50!black', 'orange!90!black']))
plots, m2o, m2c, wideo, widec, wins_s, nq_s, fullw, midw = [], [], [], [], [], [], [], [], {}
for n in NAMES:
    d = full(n)
    if not d: continue
    R = [x for x in d['query_rows'] if x['set'] == 'width' and ok(x)]
    Ms = sorted({x['M'] for x in R}); po, pc = [], []
    for M in Ms:
        rs = [x for x in R if x['M'] == M]
        ro = [x['err_ours'] / x['err_als'] for x in rs]; rc = [x['err_tucket_cut'] / x['err_als'] for x in rs]
        po.append((M, float(np.median(ro)))); pc.append((M, float(np.median(rc))))
        if M == Ms[0]: m2o.append(100 * (po[-1][1] - 1)); m2c.append(100 * (pc[-1][1] - 1))
        if M == Ms[-1]:
            wideo.append(100 * (po[-1][1] - 1)); widec.append(100 * (pc[-1][1] - 1))
            fullw.append((1e3 * np.mean([tals(x) for x in rs]), 1e3 * np.mean([x['time_ours_restr'] for x in rs])))
    for M in (16, 32):
        rs = [x for x in R if x['M'] == M]
        if rs:
            midw.setdefault(M, []).append((100 * (float(np.median([x['err_ours'] / x['err_als'] for x in rs])) - 1),
                                           100 * (float(np.median([x['err_tucket_cut'] / x['err_als'] for x in rs])) - 1)))
    sub_ = [x for x in R if x['M'] < max(Ms)]
    wins_s.append(sum(x['err_ours'] < x['err_tucket_cut'] for x in sub_)); nq_s.append(len(sub_))
    plots.append(r'\addplot[%s,mark=*,mark size=1.2pt] coordinates {%s};' % (dcol[n], ' '.join('(%d,%.5g)' % (M, v) for M, v in po)))
    plots.append(r'\addlegendentry{%s}' % n)
    plots.append(r'\addplot[%s,dashed,mark=o,mark size=1.2pt,forget plot] coordinates {%s};' % (dcol[n], ' '.join('(%d,%.5g)' % (M, v) for M, v in pc)))
fig = r"""\begin{tikzpicture}
\begin{axis}[width=\columnwidth,height=0.6\columnwidth,xmode=log,log basis x=2,ymode=log,
  xlabel={width $M$ of the range of mode 2},ylabel={error / error of Tucker-ALS},xtick={2,4,8,16,32,64},
  xticklabels={2,4,8,16,32,64},tick label style={font=\scriptsize},label style={font=\scriptsize},
  legend style={font=\tiny,at={(0.98,0.95)},anchor=north east,row sep=-1pt},legend cell align=left]
%s
\addlegendimage{black,mark=*,mark size=1.2pt}\addlegendentry{\ours{} (ours)}
\addlegendimage{black,dashed,mark=o,mark size=1.2pt}\addlegendentry{TUCKET-cut}
\end{axis}
\end{tikzpicture}
""" % '\n'.join(plots)
open(os.path.join(SEC, 'gen_width.tex'), 'w').write(fig if plots else '\\todo{width figure}\n')
macro('wdTwoOurs', rng(m2o, lambda v: '%.1f' % v)); macro('wdTwoCut', rng(m2c, lambda v: '%.0f' % v))
macro('wdFullOurs', rng(wideo, lambda v: '%.1f' % v)); macro('wdFullCut', rng(widec, lambda v: '%.1f' % v))
macro('wdWins', ('%d of %d' % (sum(wins_s), sum(nq_s))) if nq_s else TODO)
macro('wdLatALSFull', rng([a for a, b in fullw], lambda v: num(v))); macro('wdLatOursFull', rng([b for a, b in fullw], lambda v: num(v)))
macro('wdLatRatioFull', rng([a / b for a, b in fullw], lambda v: '%d' % int(math.floor(v))))
macro('wdSkipped', str(skipped))
for M, name in ((16, 'Sixteen'), (32, 'ThirtyTwo')):
    if M in midw:
        macro('wd%sOurs' % name, rng([a for a, b in midw[M]], lambda v: '%.1f' % v))
        macro('wd%sCut' % name, rng([b for a, b in midw[M]], lambda v: '%.0f' % v))

# ------------------------------------------------------------------ final MD-TUCKET (v2) on the long slices
# data/real/q1v2_<name>_<T>_64.json: subspace Multi-Stitch with the HOSVD start for queries and STITCH along time, static
# nodes of time leaves decomposed directly; baselines as before. Overrides the query table, the build table, Figure 1 and
# the query macros of the earlier version.
def v2(n):
    fs = sorted(glob.glob(os.path.join(DATA, 'real', 'q1v2_%s_*_64.json' % n)))
    return load(fs[-1]) if fs else None
def v3(n):
    # data/real/q1v3_<name>_<T>_64.json: batched build (same decompositions), insert latency of MD-TUCKET and TUCKET in the
    # same run, and all queries (incl. full width) answered from that build; supersedes the query rows of q1v2
    fs = sorted(glob.glob(os.path.join(DATA, 'real', 'q1v3_%s_*_64.json' % n)))
    return load(fs[-1]) if fs else None
def qsrc(n): return v3(n) or v2(n)
if all(v2(n) for n in NAMES):
    rbs, rms, rleaf = [], [], []
    qrows, brows, med_o, med_c, wins, fast, nq, lo_, lc_, la_, rb, rm, flo = [], [], [], [], [], [], [], [], [], [], [], [], (lambda v: '%d' % int(math.floor(v)))
    for n in NAMES:
        d = v2(n); old = full(n); R = [x for x in qsrc(n)['query_rows'] if x['set'] == 'random' and ok(x)]
        ea = np.array([x['err_als'] for x in R]); eo = np.array([x['err_ours'] for x in R]); ec = np.array([x['err_tucket_cut'] for x in R])
        to = np.array([x['time_ours'] for x in R]) * 1e3; tc = np.array([x['time_tucket_cut'] for x in R]) * 1e3; ta = np.array([x['time_als'] for x in R]) * 1e3
        xo, xc = 100 * (eo / ea - 1), 100 * (ec / ea - 1)
        med_o.append(float(np.median(xo))); med_c.append(float(np.median(xc))); wins.append(int((eo < ec).sum())); fast.append(int((to < tc).sum())); nq.append(len(R))
        lo_.append(float(to.mean())); lc_.append(float(tc.mean())); la_.append(float(ta.mean()))
        qrows.append(r'%s & %.3f & %.3f & %.3f & %.1f & %.1f & %d/%d & %s & %s & %s & %d/%d \\' % (
            n, ea.mean(), eo.mean(), ec.mean(), np.median(xo), np.median(xc), (eo < ec).sum(), len(R),
            num(to.mean()), num(tc.mean()), num(ta.mean()), (to < tc).sum(), len(R)))
        b = d['build']; bo = old['build_orig']; bs = old['build_restr']; li = old['leaf_single_pos_als_s']
        tot_i = li + bo['static_s'] + bo['time_s']; tot_s = li + bs['static_s'] + bs['time_s']; tot_f = b['leaf_s'] + b['time_s']
        rb.append(tot_i / tot_f); rm.append(bo['insert_max_s'] / b['insert_max_s'])
        rbs.append(tot_s / tot_f); rms.append(bs['insert_max_s'] / b['insert_max_s']); rleaf.append(b['leaf_s'] / li)
        # final design | static nodes by STITCH (usual, subspace): totals include the Tucker-ALS of the single-index leaves
        brows.append(r'%s & %d & %s & %s & %s & %s & %s & %s & %s & %s \\' % (
            n, d['T'], num(b['leaf_s']), num(b['time_s']), num(tot_f), num(b['insert_max_s'], 1e3),
            num(tot_i), num(tot_s), num(bo['insert_max_s'], 1e3), num(bs['insert_max_s'], 1e3)))
    open(os.path.join(SEC, 'gen_q1query.tex'), 'w').write('\n'.join(qrows) + '\n\\bottomrule\n')
    if all(v3(n) for n in NAMES):
        irows, rat, ratf, perdec, brk, unb, mxo, mxt, mo, mt = [], [], [], [], [], [], [], [], [], []
        ncomb = 2 * 64 - 1
        for n, lo, la in zip(NAMES, lo_, la_):
            I = v3(n)['insert']; m, t, f = I['md'], I['tucket'], I['tucket_fast']
            irows.append(r'%s & %d & %s & %s & %s & %s & %s & %s & %s & %s & %s & %s \\' % (
                n, v3(n)['T'], num(m['mean_ms']), num(m['p99_ms']), num(m['max_ms']), num(m['total_s']),
                num(t['mean_ms']), num(t['p99_ms']), num(t['max_ms']), num(t['total_s']), num(f['mean_ms']), num(f['max_ms'])))
            rat.append(m['mean_ms'] / t['mean_ms']); ratf.append(m['mean_ms'] / f['mean_ms'])
            perdec.append(t['mean_ms'] / (m['mean_ms'] / ncomb)); brk.append((la - lo) / m['mean_ms'])
            unb.append(v2(n)['build']['insert_mean_s'] * 1e3 / m['mean_ms']); mxo.append(m['max_ms']); mxt.append(t['max_ms'])
            mo.append(m['mean_ms']); mt.append(t['mean_ms'])
        open(os.path.join(SEC, 'gen_q1build.tex'), 'w').write('\n'.join(irows) + '\n\\bottomrule\n')
        f1 = lambda v: '%.1f' % v
        macro('inRatio', rng(rat, f1)); macro('inRatioFast', rng(ratf, f1)); macro('inPerDec', rng(perdec, flo))
        macro('inBreak', rng(brk, flo)); macro('inUnbatched', rng(unb, f1)); macro('inMaxOurs', rng(mxo, num))
        macro('inMaxTk', rng(mxt, num)); macro('inMeanOurs', rng(mo, num)); macro('inMeanTk', rng(mt, num))
    else:
        open(os.path.join(SEC, 'gen_q1build.tex'), 'w').write('\n'.join(brows) + '\n\\bottomrule\n')
    macro('qoMedOurs', rng(med_o, lambda v: '%.1f' % v)); macro('qoMedCut', rng(med_c, lambda v: '%.1f' % v))
    macro('qoWins', '%d of %d' % (sum(wins), sum(nq))); macro('qoFaster', '%d of %d' % (sum(fast), sum(nq)))
    macro('qoLatOurs', rng(lo_, num)); macro('qoLatCut', rng(lc_, num)); macro('qoLatALS', rng(la_, num))
    macro('qoCutRatio', rng([c / o for c, o in zip(lc_, lo_)], lambda v: '%.1f' % (math.floor(10 * v) / 10)))
    macro('qoLatRatio', rng([a / o for a, o in zip(la_, lo_)], flo))
    macro('qoLatRatioBig', rng([a / o for n, a, o in zip(NAMES, la_, lo_) if n != 'AirQuality'], flo))
    meds = []
    for n in NAMES:
        if n == 'AirQuality': continue
        R = [x for x in qsrc(n)['query_rows'] if x['set'] == 'random' and ok(x)]
        meds.append(float(np.median([x['time_als'] / x['time_ours'] for x in R])))
    macro('qoLatRatioMedBig', rng(meds, flo))
    macro('qbTotal', rng(rb, lambda v: '%.2f' % v)); macro('qbMax', rng(rm, lambda v: '%.1f' % v))
    macro('qbTotalSub', rng(rbs, lambda v: '%.2f' % v)); macro('qbMaxSub', rng(rms, lambda v: '%.2f' % v))
    macro('qbLeafRatio', rng(rleaf, lambda v: '%.1f' % v))
    macro('qbTucketTotal', rng([full(n)['leaf_slice_als_s'] + full(n)['build_tucket_stitch_s'] for n in NAMES], lambda v: '%.0f' % v))
    macro('qbFinalMin', rng([(v2(n)['build']['leaf_s'] + v2(n)['build']['time_s']) / 60 for n in NAMES], lambda v: '%.0f' % v))
    # width set
    plots, m2o, m2c, wideo, widec, ws, wn, fw_w, fw_n, midw, fwl = [], [], [], [], [], [], [], [], [], {}, []
    for n in NAMES:
        R = [x for x in qsrc(n)['query_rows'] if x['set'] == 'width' and ok(x)]
        Ms = sorted({x['M'] for x in R}); po, pc = [], []
        for M in Ms:
            rs = [x for x in R if x['M'] == M]
            po.append((M, float(np.median([x['err_ours'] / x['err_als'] for x in rs]))))
            pc.append((M, float(np.median([x['err_tucket_cut'] / x['err_als'] for x in rs]))))
            if M == Ms[0]: m2o.append(100 * (po[-1][1] - 1)); m2c.append(100 * (pc[-1][1] - 1))
            if M == Ms[-1]:
                wideo.append(100 * (po[-1][1] - 1)); widec.append(100 * (pc[-1][1] - 1))
                fw_w.append(sum(x['err_ours'] < x['err_tucket_cut'] for x in rs)); fw_n.append(len(rs))
                fwl.append((1e3 * np.mean([x['time_ours'] for x in rs]), 1e3 * np.mean([x['time_tucket_cut'] for x in rs])))
            if M in (16, 32): midw.setdefault(M, []).append((100 * (po[-1][1] - 1), 100 * (pc[-1][1] - 1)))
        sub_ = [x for x in R if x['M'] < max(Ms)]; ws.append(sum(x['err_ours'] < x['err_tucket_cut'] for x in sub_)); wn.append(len(sub_))
        plots.append(r'\addplot[%s,mark=*,mark size=1.2pt] coordinates {%s};' % (dcol[n], ' '.join('(%d,%.5g)' % (M, v) for M, v in po)))
        plots.append(r'\addlegendentry{%s}' % n)
        plots.append(r'\addplot[%s,dashed,mark=o,mark size=1.2pt,forget plot] coordinates {%s};' % (dcol[n], ' '.join('(%d,%.5g)' % (M, v) for M, v in pc)))
    fig = r"""\begin{tikzpicture}
\begin{axis}[width=\columnwidth,height=0.6\columnwidth,xmode=log,log basis x=2,ymode=log,
  xlabel={width $M$ of the range of mode 2},ylabel={error / error of Tucker-ALS},xtick={2,4,8,16,32,64},
  xticklabels={2,4,8,16,32,64},tick label style={font=\scriptsize},label style={font=\scriptsize},
  legend style={font=\tiny,at={(0.98,0.95)},anchor=north east,row sep=-1pt},legend cell align=left]
%s
\addlegendimage{black,mark=*,mark size=1.2pt}\addlegendentry{\ours{} (ours)}
\addlegendimage{black,dashed,mark=o,mark size=1.2pt}\addlegendentry{TUCKET-cut}
\end{axis}
\end{tikzpicture}
""" % '\n'.join(plots)
    open(os.path.join(SEC, 'gen_width.tex'), 'w').write(fig)
    macro('wdTwoOurs', rng(m2o, lambda v: '%.1f' % v)); macro('wdTwoCut', rng(m2c, lambda v: '%.0f' % v))
    macro('wdFullOurs', rng(wideo, lambda v: '%.1f' % v)); macro('wdFullCut', rng(widec, lambda v: '%.1f' % v))
    macro('wdWins', '%d of %d' % (sum(ws), sum(wn))); macro('wdFullWins', '%d of %d' % (sum(fw_w), sum(fw_n)))
    macro('wdLatOursFull', rng([a for a, b in fwl], num)); macro('wdLatCutFull', rng([b for a, b in fwl], num))
    for M, name in ((16, 'Sixteen'), (32, 'ThirtyTwo')):
        macro('wd%sOurs' % name, rng([a for a, b in midw[M]], lambda v: '%.1f' % v))
        macro('wd%sCut' % name, rng([b for a, b in midw[M]], lambda v: '%.0f' % v))
    sd = [load(os.path.join(DATA, 'real', 'subms_%s.json' % n)) for n in ('Traffic', 'AirQuality')]
    if all(sd): macro('subDiff', '$' + sci(max(x['diff'] for z in sd for x in z)) + '$')
    if all(sd): macro('subSpeed', rng([np.mean([x['t_ms'] for x in z]) / np.mean([x['t_sub'] for x in z]) for z in sd], lambda v: '%.1f' % v))
    if all(sd): macro('subN', str(len(sd[0])))

with open(os.path.join(SEC, 'gen_numbers.tex'), 'w') as f:
    f.write('% generated by tools/make_tables.py\n')
    for k, v in sorted(macros.items()): f.write('\\newcommand{\\%s}{%s}\n' % (k, v))
print('\n'.join('%s = %s' % kv for kv in sorted(macros.items())))
