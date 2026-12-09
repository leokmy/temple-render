import json, base64, sys, re
src, dst = sys.argv[1], sys.argv[2]
d = json.load(open(src))
DROP = lambda n: re.match(r'^eye_[lr]_', n.get('name', ''))
keep_n = [i for i, n in enumerate(d['nodes']) if not DROP(n)]
nmap = {o: k for k, o in enumerate(keep_n)}
drop_mesh = {n['mesh'] for n in d['nodes'] if DROP(n) and 'mesh' in n}
keep_m = [i for i in range(len(d['meshes'])) if i not in drop_mesh]
mmap = {o: k for k, o in enumerate(keep_m)}
nodes = []
for i in keep_n:
    n = dict(d['nodes'][i])
    if 'children' in n: n['children'] = [nmap[c] for c in n['children'] if c in nmap]
    if 'mesh' in n: n['mesh'] = mmap[n['mesh']]
    nodes.append(n)
meshes = [d['meshes'][i] for i in keep_m]
used_mat = sorted({p['material'] for m in meshes for p in m['primitives'] if 'material' in p})
matmap = {o: k for k, o in enumerate(used_mat)}
for m in meshes:
    for p in m['primitives']:
        if 'material' in p: p['material'] = matmap[p['material']]
used_acc = sorted({a for m in meshes for p in m['primitives'] for a in list(p['attributes'].values()) + ([p['indices']] if 'indices' in p else [])})
amap = {o: k for k, o in enumerate(used_acc)}
for m in meshes:
    for p in m['primitives']:
        p['attributes'] = {k: amap[v] for k, v in p['attributes'].items()}
        if 'indices' in p: p['indices'] = amap[p['indices']]
accs = [dict(d['accessors'][i]) for i in used_acc]
used_bv = sorted({a['bufferView'] for a in accs})
bvmap = {o: k for k, o in enumerate(used_bv)}
uri = d['buffers'][0]['uri']; raw = base64.b64decode(uri.split(',', 1)[1])
out = bytearray(); bvs = []
for i in used_bv:
    bv = dict(d['bufferViews'][i]); s = bv.get('byteOffset', 0); chunk = raw[s:s + bv['byteLength']]
    while len(out) % 4: out.append(0)
    bv['byteOffset'] = len(out); out += chunk; bvs.append(bv)
for a in accs: a['bufferView'] = bvmap[a['bufferView']]
d.update(nodes=nodes, meshes=meshes, materials=[d['materials'][i] for i in used_mat], accessors=accs, bufferViews=bvs,
         buffers=[dict(byteLength=len(out), uri='data:application/octet-stream;base64,' + base64.b64encode(bytes(out)).decode())])
d['scenes'] = [dict(s, nodes=[nmap[x] for x in s['nodes']]) for s in d['scenes']]
assert not any('eye' in json.dumps(n) for n in d['nodes'] + d['meshes'] + d['materials'])
json.dump(d, open(dst, 'w'), separators=(',', ':'))
print('nodes', len(nodes), 'meshes', len(meshes), 'materials', [m['name'] for m in d['materials']], 'bytes', len(open(dst).read()))
