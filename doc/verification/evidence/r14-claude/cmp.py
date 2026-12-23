import json, sys, os
new, old = sys.argv[1], sys.argv[2]
a, b = json.load(open(new)), json.load(open(old))
def strip(d):
    if isinstance(d, dict): return {k: strip(v) for k, v in d.items() if k not in ('timestamp', 'created_at', 'git_sha', 'image', 'host', 'run_at', 'started_at', 'provenance', 'environment', 'wall_s', 'elapsed_s')}
    if isinstance(d, list): return [strip(x) for x in d]
    return d
sa, sb = strip(a), strip(b)
diffs = []
def walk(x, y, p):
    if type(x) != type(y): diffs.append((p, str(x)[:60], str(y)[:60])); return
    if isinstance(x, dict):
        for k in set(x) | set(y): walk(x.get(k), y.get(k), p + '.' + str(k))
    elif isinstance(x, list):
        if len(x) != len(y): diffs.append((p, f'len {len(x)}', f'len {len(y)}')); return
        for i, (u, v) in enumerate(zip(x, y)): walk(u, v, f'{p}[{i}]')
    elif x != y:
        if isinstance(x, float) and isinstance(y, float) and abs(x - y) <= 1e-9 * max(1, abs(y)): return
        diffs.append((p, str(x)[:60], str(y)[:60]))
walk(sa, sb, '')
print(os.path.basename(new), 'top keys', sorted(a)[:12], 'verdict/new', a.get('verdict', a.get('pass')), 'old', b.get('verdict', b.get('pass')), 'ndiff', len(diffs))
for d in diffs[:12]: print('  ', d)
