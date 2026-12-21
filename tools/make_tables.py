"""Generate the experiment tables, the figures and the numbers quoted in the text from the result files.
  data/synth/stream_*.json          synthetic streams (stream_exp.py)
  data/bench_single*.json           single STITCH benchmark (bench_single.py); the copy in data/real is preferred
  data/real/q0_<name>_<variant>.json   TUCKET on the full streams, usual vs subspace STITCH (mdexp.py)
  data/grid/grid_<name>_<T>.json    (L, M) grid of multi-dimensional range queries, inserts and space (q1run/grid.py)
  data/grid/vabl_<name>_<T>.json    materialization threshold V (q1run/vabl.py)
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


# ------------------------------------------------------------------ (L, M) grid of multi-dimensional range queries
# data/grid/grid_<name>_<T>.json: 20 random queries per cell (L, M); all methods answer the same queries in a random order;
# latency = median of 3 runs per query (Tucker-ALS with TUCKET's settings); error reference = tight Tucker-ALS.
GM = [('ours', r'\ours{} (ours)', 'cOurs', '*', 'solid'),
      ('tucket_cut', 'TUCKET-cut', 'cCut', 'square*', 'dashed'),
      ('zoom_cut', 'Zoom-Tucker-cut', 'cZoom', 'triangle*', 'densely dotted'),
      ('dtucker_cut', 'D-Tucker-cut', 'cDT', 'diamond*', 'dashdotted'),
      ('als20', 'Tucker-ALS', 'cALS', 'pentagon*', 'densely dashed')]
BASE = ['tucket_cut', 'zoom_cut', 'dtucker_cut']
def gridload(n, kind='grid'):
    fs = sorted(glob.glob(os.path.join(DATA, 'grid', '%s_%s_*.json' % (kind, n))))
    return load(fs[-1]) if fs else None
def glat(r, k): return 1e3 * r['time_' + k]
def gexc(r, k): return 100.0 * (r['err_' + k] / r['err_als'] - 1.0) if r['err_als'] > 0 else None
def gboot(v, f, B=2000, seed=0):
    v = np.asarray([x for x in v if x is not None], float)
    idx = np.random.default_rng(seed).integers(0, len(v), (B, len(v))); bs = f(v[idx], axis=1)
    return float(f(v)), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))
def kfmt(x): return ('%dK' % (x // 1024)) if x >= 1024 else str(x)
def pct(a): return '%.0f' % a
GD = {n: gridload(n) for n in NAMES}
if all(GD.values()):
    TT = {n: GD[n]['T'] for n in NAMES}
    # ---- figure: latency and error against L (all M pooled), TUCKET-style, bootstrap 95% CIs
    def panel(n, metric, first):
        o = GD[n]; rows = o['query_rows']; Ls = o['grid_L']; out = []
        tick = Ls[::2]
        opts = [r'title={%s}' % n, r'xtick={%s}' % ','.join(map(str, tick)), r'xticklabels={%s}' % ','.join(kfmt(x) for x in tick)]
        if metric == 'lat':
            if first: opts += [r'ylabel={latency (ms), mean}',
                               r'legend to name=gridlegend,legend columns=5,legend style={font=\scriptsize,draw=none,column sep=6pt}']
        else:
            opts.append(r'xlabel={time range length $L$}')
            if first: opts.append(r'ylabel={rel.\ error (\%), median}')
        out.append(r'\nextgroupplot[%s]' % ','.join(opts))
        for j, (k, lab, col, mk, ds) in enumerate(GM):
            if metric == 'err' and k == 'als20': continue
            pts = []
            for L in Ls:
                rs = [r for r in rows if r['L'] == L]
                if metric == 'lat': c, lo, hi = gboot([glat(r, k) for r in rs], np.mean)
                else: c, lo, hi = gboot([gexc(r, k) for r in rs], np.median); c, lo, hi = max(c, 1e-2), max(lo, 1e-2), max(hi, 1e-2)
                pts.append((L, c, lo, hi))
            nm = '%s%s%d' % (n[:2], metric, j)
            out.append(r'\addplot[name path=%su,draw=none,forget plot] coordinates {%s};' % (nm, ' '.join('(%d,%.4g)' % (L, hi) for L, c, lo, hi in pts)))
            out.append(r'\addplot[name path=%sl,draw=none,forget plot] coordinates {%s};' % (nm, ' '.join('(%d,%.4g)' % (L, lo) for L, c, lo, hi in pts)))
            out.append(r'\addplot[%s,fill opacity=0.16,draw=none,forget plot] fill between[of=%su and %sl];' % (col, nm, nm))
            out.append(r'\addplot[%s,%s,mark=%s,mark options={solid,fill=%s,draw=white,line width=0.25pt}] coordinates {%s};' % (
                col, ds, mk, col, ' '.join('(%d,%.4g)' % (L, c) for L, c, lo, hi in pts)))
            if metric == 'lat' and first: out.append(r'\addlegendentry{%s}' % lab)
        return out
    body = []
    for metric in ('lat', 'err'):
        for i, n in enumerate(NAMES): body += panel(n, metric, i == 0)
    fig = r"""\begin{tikzpicture}
\begin{groupplot}[group style={group size=4 by 2,horizontal sep=0.85cm,vertical sep=0.95cm},
  width=0.28\textwidth,height=0.185\textwidth,xmode=log,log basis x=2,ymode=log,
  tick label style={font=\scriptsize},label style={font=\scriptsize},title style={font=\footnotesize,yshift=-3pt},
  every axis plot/.append style={line width=0.75pt,mark size=1.25pt},
  ymajorgrids,xmajorgrids,grid style={gray!20},axis line style={gray!60},tick style={gray!60}]
%s
\end{groupplot}
\end{tikzpicture}
""" % '\n'.join(body)
    open(os.path.join(SEC, 'gen_fig_query.tex'), 'w').write(fig)

    # ---- figure: every (L, M) cell, ratio of MD-TUCKET to the best baseline (latency: mean; error: median reconstruction error)
    def cellfmt(v):
        if v < 0.01: return r'$<$.01'
        if v < 1: return ('%.2f' % v)[1:]
        if v < 10: return '%.1f' % v
        return '%.0f' % v
    body = []; cstat = {}
    for metric in ('lat', 'err'):
        for i, n in enumerate(NAMES):
            o = GD[n]; rows = o['query_rows']; Ls = o['grid_L']; Ms = o['grid_M']
            opts = [r'title={%s}' % n, r'xtick={0,...,%d}' % (len(Ms) - 1), r'xticklabels={%s}' % ','.join(map(str, Ms)),
                    r'ytick={0,...,%d}' % (len(Ls) - 1), r'yticklabels={%s}' % ','.join(kfmt(x) for x in Ls)]
            if i == 0: opts.append(r'ylabel={%s\\$L$}' % ('latency' if metric == 'lat' else 'error'))
            if metric == 'err': opts.append(r'xlabel={index range length $M$}')
            body.append(r'\nextgroupplot[%s]' % ','.join(opts))
            coords, labels = [], []; nb = 0; ncell = 0
            for yi, L in enumerate(Ls):
                for xi, M in enumerate(Ms):
                    rs = [r for r in rows if r['L'] == L and r['M'] == M]
                    if metric == 'lat':
                        ours = np.mean([glat(r, 'ours') for r in rs]); best = min(np.mean([glat(r, k) for r in rs]) for k in BASE + ['als20'])
                    else:
                        ours = np.median([r['err_ours'] for r in rs]); best = min(np.median([r['err_' + k] for r in rs]) for k in BASE)
                    v = ours / best; nb += v < 1; ncell += 1
                    coords.append('(%d,%d) [%.3f]' % (xi, yi, max(-2.0, min(2.0, math.log2(max(v, 1e-9))))))
                    labels.append(r'\node[font=\fontsize{4.6}{5}\selectfont] at (axis cs:%d,%d) {%s};' % (xi, yi, cellfmt(v)))
            cstat[(metric, n)] = (nb, ncell)
            body.append(r'\addplot[matrix plot*,mesh/cols=%d,point meta=explicit] coordinates {%s};' % (len(Ms), ' '.join(coords)))
            body += labels
    fig = r"""\begin{tikzpicture}
\begin{groupplot}[group style={group size=4 by 2,horizontal sep=0.7cm,vertical sep=0.95cm},
  width=0.27\textwidth,height=0.185\textwidth,enlargelimits=false,axis on top,
  colormap={div}{rgb255(0)=(35,112,205); rgb255(1)=(239,239,239); rgb255(2)=(236,70,71)},point meta min=-2,point meta max=2,
  tick label style={font=\tiny},label style={font=\scriptsize,align=center},title style={font=\footnotesize,yshift=-3pt},
  tick style={draw=none},axis line style={gray!60}]
%s
\end{groupplot}
\end{tikzpicture}
""" % '\n'.join(body)
    open(os.path.join(SEC, 'gen_fig_cells.tex'), 'w').write(fig)
    macro('gCellsFast', '%d of %d' % (sum(cstat[('lat', n)][0] for n in NAMES), sum(cstat[('lat', n)][1] for n in NAMES)))
    macro('gCellsAcc', '%d of %d' % (sum(cstat[('err', n)][0] for n in NAMES), sum(cstat[('err', n)][1] for n in NAMES)))
    for n in NAMES:
        macro('gCellsFast' + n, '%d of %d' % cstat[('lat', n)]); macro('gCellsAcc' + n, '%d of %d' % cstat[('err', n)])

    # ---- summary table and macros
    rowsT, S = [], {}
    for n in NAMES:
        rows = GD[n]['query_rows']; N = len(rows)
        L_ = {k: float(np.mean([glat(r, k) for r in rows])) for k, *_ in GM}
        E_ = {k: float(np.median([x for x in (gexc(r, k) for r in rows) if x is not None])) for k, *_ in GM}
        F_ = {k: 100.0 * sum(r['time_ours'] < r['time_' + k] for r in rows) / N for k in BASE + ['als20']}
        A_ = {k: 100.0 * sum(r['err_ours'] < r['err_' + k] for r in rows) / N for k in BASE}
        S[n] = dict(L=L_, E=E_, F=F_, A=A_, N=N)
        rowsT.append(r'%s & %s & %s & %s & %s & %s & %s & %s & %s & %s & %s & %s & %s & %s & %s & %s \\' % (
            n, num(L_['ours']), num(L_['tucket_cut']), num(L_['zoom_cut']), num(L_['dtucker_cut']), num(L_['als20']),
            num(E_['ours']), num(E_['tucket_cut']), num(E_['zoom_cut']), num(E_['dtucker_cut']),
            pct(F_['tucket_cut']), pct(F_['zoom_cut']), pct(F_['dtucker_cut']), pct(A_['tucket_cut']), pct(A_['zoom_cut']), pct(A_['dtucker_cut'])))
    open(os.path.join(SEC, 'gen_grid.tex'), 'w').write('\n'.join(rowsT) + '\n\\bottomrule\n')
    f0 = lambda v: '%.0f' % v
    macro('gTotal', str(sum(S[n]['N'] for n in NAMES))); macro('gPerCell', str(GD[NAMES[0]]['n_per_cell']))
    macro('gLatOurs', rng([S[n]['L']['ours'] for n in NAMES], num))
    macro('gLatALS', rng([S[n]['L']['als20'] for n in NAMES], num))
    macro('gLatBase', rng([min(S[n]['L'][k] for k in BASE) for n in NAMES], num))
    macro('gSpeedBase', rng([min(S[n]['L'][k] for k in BASE) / S[n]['L']['ours'] for n in NAMES], lambda v: '%.1f' % (math.floor(10 * v) / 10)))
    macro('gSpeedALS', rng([S[n]['L']['als20'] / S[n]['L']['ours'] for n in NAMES], lambda v: '%d' % int(math.floor(v))))
    for k, nm in (('tucket_cut', 'Cut'), ('zoom_cut', 'Zoom'), ('dtucker_cut', 'DT')):
        macro('gFast' + nm, rng([S[n]['F'][k] for n in NAMES], f0)); macro('gAcc' + nm, rng([S[n]['A'][k] for n in NAMES], f0))
        macro('gMed' + nm, rng([S[n]['E'][k] for n in NAMES], lambda v: num(v)))
        macro('gLat' + nm, rng([S[n]['L'][k] for n in NAMES], num))
    macro('gFastMin', f0(min(S[n]['F'][k] for n in NAMES for k in BASE)))
    macro('gFastMax', f0(max(S[n]['F'][k] for n in NAMES for k in BASE)))
    macro('gFastALS', rng([S[n]['F']['als20'] for n in NAMES], f0))
    macro('gMedOurs', rng([S[n]['E']['ours'] for n in NAMES], lambda v: '%.1f' % v))
    macro('gMedALSTwenty', rng([S[n]['E']['als20'] for n in NAMES], lambda v: '%.2f' % v))
    for n in NAMES:
        macro('gAccDT' + n, f0(S[n]['A']['dtucker_cut'])); macro('gMedDT' + n, num(S[n]['E']['dtucker_cut'])); macro('gMedOurs' + n, num(S[n]['E']['ours']))
    # D-Tucker-cut against L on the data sets where its slices keep mode 2 exact
    dl = {}
    for n in NAMES:
        rows = GD[n]['query_rows']; Ls = GD[n]['grid_L']
        dl[n] = {L: (float(np.median([x for x in (gexc(r, 'dtucker_cut') for r in rows if r['L'] == L) if x is not None])),
                     float(np.median([x for x in (gexc(r, 'ours') for r in rows if r['L'] == L) if x is not None]))) for L in Ls}
    big = [n for n in NAMES if GD[n]['dtucker_perm'][1] != 1]          # slices span time and mode 3
    macro('gDTSets', ', '.join(big[:-1]) + ' and ' + big[-1])
    macro('gDTshort', rng([dl[n][16][0] for n in big], f0)); macro('gOursShort', rng([dl[n][16][1] for n in big], lambda v: '%.1f' % v))
    macro('gDTlong', rng([dl[n][1024][0] for n in big], lambda v: '%.1f' % v)); macro('gOursLong', rng([dl[n][1024][1] for n in big], lambda v: '%.1f' % v))
    cross = []
    for n in big:
        c = [L for L in GD[n]['grid_L'] if dl[n][L][0] < dl[n][L][1]]
        cross.append(min(c) if c else None)
    macro('gDTcross', rng([c for c in cross if c], lambda v: '%d' % v))
    macro('gDTmaxLat', rng([max(float(np.mean([glat(r, 'dtucker_cut') for r in GD[n]['query_rows'] if r['L'] == max(GD[n]['grid_L']) and r['M'] == 64])) for _ in [0]) for n in big], num))
    macro('gOursMaxLat', rng([float(np.mean([glat(r, 'ours') for r in GD[n]['query_rows'] if r['L'] == max(GD[n]['grid_L']) and r['M'] == 64])) for n in big], num))
    macro('gZoomB', ', '.join('%d' % GD[n]['zoom_b'] for n in NAMES))
    macro('gDirect', rng([100.0 * np.mean([r['info_ours'].get('direct', 0) for r in GD[n]['query_rows']]) for n in NAMES], f0))
    macro('gNearExact', str(sum(1 for r in GD['AirQuality']['query_rows'] if r['err_als'] < 1e-4)))
    macro('gExactZero', str(sum(1 for n in NAMES for r in GD[n]['query_rows'] if r['err_als'] <= 0)))

    # ---- inserts and space (same runs)
    irows, rat, ratf, mxo, mxt, mxf, so, st, sraw, sz, sdt, qmax = [], [], [], [], [], [], [], [], [], [], [], []
    MB = 8 / 2 ** 20
    for n in NAMES:
        o = GD[n]; I = o['insert']; m, t, f = I['ours'], I['tucket'], I['tucket_fast']; s = o['space_floats']
        blocks = (s['ours'][-1] - s['raw']) * MB
        irows.append(r'%s & %d & %s & %s & %s & %s & %s & %s & %s & %s & %s \\' % (
            n, o['T'], num(m['mean_ms']), num(t['mean_ms']), num(f['mean_ms']), num(m['max_ms']), num(t['max_ms']), num(f['max_ms']),
            '%.0f' % blocks, '%.0f' % (s['raw'] * MB), '%.0f' % (s['tucket'][-1] * MB)))
        rat.append(t['mean_ms'] / m['mean_ms']); ratf.append(f['mean_ms'] / m['mean_ms']); mxo.append(m['max_ms']); mxt.append(t['max_ms']); mxf.append(f['max_ms'])
        so.append(blocks); st.append(s['tucket'][-1] * MB); sraw.append(s['raw'] * MB); sz.append(s['zoom'] * MB); sdt.append(s['dtucker'] * MB)
        qmax.append(o['md_info']['max_queue'])
    open(os.path.join(SEC, 'gen_insert.tex'), 'w').write('\n'.join(irows) + '\n\\bottomrule\n')
    f1 = lambda v: '%.1f' % v
    macro('inMeanOurs', rng([GD[n]['insert']['ours']['mean_ms'] for n in NAMES], num)); macro('inMeanTk', rng([GD[n]['insert']['tucket']['mean_ms'] for n in NAMES], num))
    macro('inMeanTkFast', rng([GD[n]['insert']['tucket_fast']['mean_ms'] for n in NAMES], num))
    macro('inSpeedTk', rng(rat, lambda v: '%.1f' % (math.floor(10 * v) / 10))); macro('inRatioFast', rng(ratf, lambda v: '%.2f' % v))
    macro('inMaxOurs', rng(mxo, num)); macro('inMaxTk', rng(mxt, num)); macro('inMaxTkFast', rng(mxf, num))
    macro('inQueue', rng(qmax, lambda v: '%d' % v))
    macro('spOurs', rng(so, f0)); macro('spTk', rng(st, f0)); macro('spRaw', rng(sraw, f0)); macro('spZoom', rng(sz, f1)); macro('spDT', rng(sdt, f1))
    macro('spRatio', rng([a / b for a, b in zip(so, st)], f1))
    for n, a, b in zip(NAMES, so, st): macro('spRatio' + n, f1(a / b))

    # ---- planner ablation (same runs)
    prows, pg = [], []
    for n in NAMES:
        rows = GD[n]['query_rows']
        lv = [float(np.mean([glat(r, k) for r in rows])) for k in ('ours_v1', 'ours_exact', 'ours')]
        ev = [float(np.median([x for x in (gexc(r, k) for r in rows) if x is not None])) for k in ('ours_v1', 'ours_exact', 'ours')]
        prows.append(r'%s & %s & %s & %s & %s & %s & %s \\' % (n, num(lv[0]), num(lv[1]), num(lv[2]), num(ev[0]), num(ev[1]), num(ev[2])))
        pg.append((lv, ev))
    open(os.path.join(SEC, 'gen_planner.tex'), 'w').write('\n'.join(prows) + '\n\\bottomrule\n')
    # lv/ev: [no planner (canonical pieces, exact HOSVD of every raw block), planner with canonical pieces, planner with partial pieces]
    macro('plGain', rng([100 * (1 - lv[1] / lv[0]) for lv, ev in pg], f0))
    macro('plGainAll', rng([100 * (1 - lv[2] / lv[0]) for lv, ev in pg], f0))
    macro('plExactLat', rng([100 * (1 - lv[2] / lv[1]) for lv, ev in pg], f0))
    macro('plNoPlanErr', rng([ev[0] for lv, ev in pg], f1)); macro('plCanonErr', rng([ev[1] for lv, ev in pg], f1))
    macro('plExactErr', rng([ev[2] - ev[1] for lv, ev in pg], lambda v: '%.1f' % v))

    # ---- threshold V (first 5 queries of every cell)
    VA = {n: gridload(n, 'vabl') for n in NAMES}
    if all(VA.values()):
        vrows = []
        for run in VA['Traffic']['runs']:
            T = VA['Traffic']['T']; q = run['queries']
            work = 1e3 * (run['insert']['total_s'] + run['info'].get('flush_s', 0)) / T
            vrows.append(r'%d & %.2f & %s & %s & %d & %.0f & %s & %s \\' % (
                run['V'], run['builds_per_insert'], num(work), num(run['insert']['max_ms']), run['info']['max_queue'],
                (run['space_floats'] - run['raw_floats']) * MB, num(1e3 * np.mean([x['time'] for x in q])),
                num(float(np.median([100 * (x['err'] / x['err_als'] - 1) for x in q if x['err_als'] > 0])))))
        open(os.path.join(SEC, 'gen_vabl.tex'), 'w').write('\n'.join(vrows) + '\n\\bottomrule\n')
        def vget(V, fn):
            out = []
            for n in NAMES:
                rr = [r for r in VA[n]['runs'] if r['V'] == V]
                if rr: out.append(fn(VA[n], rr[0]))
            return out
        wk = lambda d, r: 1e3 * (r['insert']['total_s'] + r['info'].get('flush_s', 0)) / d['T']
        ql = lambda d, r: 1e3 * np.mean([x['time'] for x in r['queries']])
        me = lambda d, r: float(np.median([100 * (x['err'] / x['err_als'] - 1) for x in r['queries'] if x['err_als'] > 0]))
        sp = lambda d, r: (r['space_floats'] - r['raw_floats']) * MB
        macro('vInsRatio', rng([a / b for a, b in zip(vget(256, wk), vget(1024, wk))], f1))
        macro('vSpRatio', rng([a / b for a, b in zip(vget(256, sp), vget(1024, sp))], f1))
        macro('vLatRatio', rng([100 * (b / a - 1) for a, b in zip(vget(256, ql), vget(1024, ql))], f0))
        macro('vErrA', rng(vget(256, me), lambda v: '%.1f' % v)); macro('vErrB', rng(vget(1024, me), lambda v: '%.1f' % v))
        macro('vBuilds', rng(vget(256, lambda d, r: r['builds_per_insert']), lambda v: '%.1f' % v))
        macro('vQueueSmall', rng(vget(64, lambda d, r: r['info']['max_queue']), lambda v: '%d' % v))

    # ---- cells where MD-TUCKET is not the fastest: largest gap; lowest mean latency at every L?
    gaps, everyL = [], True
    for n in NAMES:
        rows = GD[n]['query_rows']
        for L in GD[n]['grid_L']:
            rl = [r for r in rows if r['L'] == L]
            if np.mean([glat(r, 'ours') for r in rl]) > min(np.mean([glat(r, k) for r in rl]) for k in BASE + ['als20']): everyL = False
            for M in GD[n]['grid_M']:
                rs = [r for r in rl if r['M'] == M]
                o_ = np.mean([glat(r, 'ours') for r in rs]); b_ = min(np.mean([glat(r, k) for r in rs]) for k in BASE + ['als20'])
                if o_ > b_: gaps.append((o_ - b_, o_ / b_))
    macro('gLoseMaxMs', '%.1f' % max(g[0] for g in gaps)); macro('gLoseMaxRatio', '%.1f' % max(g[1] for g in gaps))
    macro('gEveryL', 'yes' if everyL else 'no')
    # ---- space with nested time factors (analytic, same structure)
    spn = []
    for n in NAMES:
        o = GD[n]; T, D1, D2, rk, V = o['T'], o['D1'], o['D2'], o['ranks'], o['V']; Hh = {int(k): v for k, v in o['md_info']['H'].items()}
        def caprank(rr):
            rr = list(rr); ch = True
            while ch:
                ch = False
                for k in range(3):
                    c = int(np.prod([rr[m] for m in range(3) if m != k]))
                    if rr[k] > c: rr[k] = c; ch = True
            return rr
        nest = 0
        for h in range(int(math.ceil(math.log2(T))) + 1):
            for ln, Hl in Hh.items():
                if h < Hl: continue
                nv = caprank([min(rk[0], 1 << h), min(rk[1], ln), min(rk[2], D2)])
                tf = (1 << h) * nv[0] if h == Hl else 2 * nv[0] * nv[0]
                nest += (T >> h) * (D1 // ln) * (int(np.prod(nv)) + ln * nv[1] + D2 * nv[2] + tf)
        spn.append(nest * MB)
    macro('spNested', rng(spn, f0))
    # ---- exactness of subspace Multi-Stitch (data/real/subms_<name>.json)
    sd = [load(os.path.join(DATA, 'real', 'subms_%s.json' % n)) for n in ('Traffic', 'AirQuality')]
    if all(sd):
        macro('subDiff', '$' + sci(max(x['diff'] for z in sd for x in z)) + '$'); macro('subN', str(len(sd[0])))
        macro('subSpeed', rng([np.mean([x['t_ms'] for x in z]) / np.mean([x['t_sub'] for x in z]) for z in sd], lambda v: '%.1f' % v))
    # ---- Figure 1: error relative to Tucker-ALS against M (all L pooled), MD-TUCKET vs TUCKET-cut
    # color = method (as in Figure 4), marker = data set
    dmk = dict(zip(NAMES, ['*', 'square*', 'triangle*', 'diamond*']))
    plots, m2c, m2o = [], [], []
    for n in NAMES:
        rows = [r for r in GD[n]['query_rows'] if r['err_als'] > 0]; Ms = GD[n]['grid_M']; po, pc = [], []
        for M in Ms:
            rs = [r for r in rows if r['M'] == M]
            po.append((M, float(np.median([r['err_ours'] / r['err_als'] for r in rs])))); pc.append((M, float(np.median([r['err_tucket_cut'] / r['err_als'] for r in rs]))))
        m2o.append(100 * (po[0][1] - 1)); m2c.append(100 * (pc[0][1] - 1))
        for col, ds, pts in (('cCut', 'dashed', pc), ('cOurs', 'solid', po)):
            plots.append(r'\addplot[%s,%s,mark=%s,mark size=1.3pt,mark options={solid,draw=white,line width=0.2pt,fill=%s},forget plot] coordinates {%s};' % (
                col, ds, dmk[n], col, ' '.join('(%d,%.5g)' % (M, v) for M, v in pts)))
    leg = [r'\addlegendimage{cOurs,solid,line width=0.8pt}\addlegendentry{\ours{} (ours)}',
           r'\addlegendimage{cCut,dashed,line width=0.8pt}\addlegendentry{TUCKET-cut}']
    leg += [r'\addlegendimage{only marks,mark=%s,mark size=1.4pt,black!70}\addlegendentry{%s}' % (dmk[n], n) for n in NAMES]
    fig = r'''\begin{tikzpicture}
\begin{axis}[width=\columnwidth,height=0.5\columnwidth,xmode=log,log basis x=2,ymode=log,
  xlabel={length $M$ of the range of mode 2},ylabel={error / error of Tucker-ALS},xtick={2,4,8,16,32,64},
  xticklabels={2,4,8,16,32,64},tick label style={font=\scriptsize},label style={font=\scriptsize},
  every axis plot/.append style={line width=0.8pt},ymajorgrids,grid style={gray!20},axis line style={gray!60},tick style={gray!60},
  legend columns=2,legend style={font=\tiny,at={(0.98,0.96)},anchor=north east,draw=none,fill=white,fill opacity=0.85,
  text opacity=1,row sep=-1.5pt,column sep=4pt},legend cell align=left]
%s
%s
\end{axis}
\end{tikzpicture}
''' % ('\n'.join(plots), '\n'.join(leg))
    open(os.path.join(SEC, 'gen_width.tex'), 'w').write(fig)

with open(os.path.join(SEC, 'gen_numbers.tex'), 'w') as f:
    f.write('% generated by tools/make_tables.py\n')
    for k, v in sorted(macros.items()): f.write('\\newcommand{\\%s}{%s}\n' % (k, v))
print('\n'.join('%s = %s' % kv for kv in sorted(macros.items())))
