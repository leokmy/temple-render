#!/usr/bin/env python3
# drawlib.py – עזרים משותפים לשרטוטי המידה האוטומטיים (T-185–T-187): קטלוג המידות, קריאת המודל ב-bpy (קריאה בלבד),
# בדיקות עם סף, ובונה SVG פשוט שמומר ל-PNG ב-rsvg-convert (או cairosvg). טקסט עברי נכתב בסדר לוגי ו-direction="rtl"
# – המרנדר עושה את הדו-כיווניות. גופן: BA Vilna אם מותקן אצל המשתמש (פרטי – לא במאגר!), אחרת גופן מערכת עם עברית.
import os, sys, json, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------- קטלוג ----------------
class Catalog:
    def __init__(self, path=None):
        path = path or os.path.join(ROOT, 'data', 'measures.json')
        self.m = {x['id']: x for x in json.load(open(path, encoding='utf-8'))}
    def v(self, i): return float(self.m[i]['value_amot'])
    def src(self, i):
        m = self.m[i]; s = m.get('source') or ''
        if m.get('rambam') and m['rambam'] not in s: s += '; רמב"ם ' + m['rambam']
        return s
    def name(self, i): return self.m[i]['component']

def model_version():
    p = os.path.join(ROOT, 'models', 'VERSION')
    return open(p).read().strip() if os.path.exists(p) else '?'

# ---------------- קריאת המודל ----------------
class Model:
    """פותח את קובץ ה-blend לקריאה בלבד. אין save בשום מקום."""
    def __init__(self, path):
        import bpy
        from mathutils import Vector
        self.bpy, self.V = bpy, Vector
        bpy.ops.wm.open_mainfile(filepath=path)
        self.dg = bpy.context.evaluated_depsgraph_get(); self.sc = bpy.context.scene
    def box(self, name):
        o = self.bpy.data.objects.get(name)
        if o is None or o.hide_render: return None
        bb = [o.matrix_world @ self.V(c) for c in o.bound_box]
        return [[min(v[i] for v in bb) for i in range(3)], [max(v[i] for v in bb) for i in range(3)]]
    def find(self, prefix, contains=''):
        """אובייקט גלוי ראשון ששמו מתחיל ב-prefix (אובייקטים בארכיון archv* וחבויים – מדולגים)."""
        for o in sorted(self.bpy.data.objects, key=lambda o: o.name):
            if o.type == 'MESH' and not o.hide_render and o.name.startswith(prefix) and contains in o.name: return o.name
        return None
    def ray(self, origin, direction, skip=()):
        """רשימת פגיעות (שם, נקודה) לאורך הקרן, מדלג על אובייקטים חבויים ברינדור."""
        o = self.V(origin); d = self.V(direction).normalized(); out = []
        for _ in range(40):
            ok, loc, n, i, ob, m = self.sc.ray_cast(self.dg, o, d)
            if not ok: break
            if not ob.hide_render and not any(ob.name.startswith(s) for s in skip): out.append((ob.name, tuple(loc)))
            o = loc + d * 1e-4
        return out

class Objects:
    """חלופה בלי bpy: קובץ JSON {"שם": [[min],[max]]} (למשל מ- --dump-objects)."""
    def __init__(self, d): self.d = d
    def box(self, name): b = self.d.get(name); return None if b is None or (len(b) > 2 and b[2]) else [b[0], b[1]]
    def find(self, prefix, contains=''):
        for k in sorted(self.d):
            if k.startswith(prefix) and contains in k and not (len(self.d[k]) > 2 and self.d[k][2]): return k
        return None
    def ray(self, *a, **k): return []

# ---------------- בדיקות ----------------
def f2(x):
    if x is None: return '—'
    return ('%d' % round(x)) if abs(x - round(x)) < 0.005 else ('%.2f' % x).rstrip('0').rstrip('.')
def tef(x): return f2(x * 6) + ' טפחים'

class Checks:
    def __init__(self, tool): self.tool, self.items = tool, []
    def measure(self, cid, name, got, want, tol, mid=None, src=None, unit='אמה', note=''):
        """מידה מול ערך: PASS אם |הפרש| <= tol, אחרת FAIL. got=None → MISSING."""
        if got is None: st = 'MISSING'
        else: st = 'PASS' if abs(got - want) <= tol + 1e-9 else 'FAIL'
        it = dict(id=cid, name=name, status=st, measured=None if got is None else round(got, 4), expected=round(want, 4),
                  deviation=None if got is None else round(got - want, 4), tolerance=tol, measure_id=mid, source=src, unit=unit, note=note)
        self.items.append(it); return it
    def flag(self, cid, name, ok, detail, mid=None, src=None, status=None, note=''):
        it = dict(id=cid, name=name, status=status or ('PASS' if ok else 'FAIL'), detail=detail, measure_id=mid, source=src, note=note)
        self.items.append(it); return it
    def summary(self):
        s = {}
        for c in self.items: s[c['status']] = s.get(c['status'], 0) + 1
        return s
    def printout(self):
        for c in self.items:
            d = c.get('detail') or ('נמדד %s, נדרש %s (סטייה %s, סף %s)' % (f2(c['measured']), f2(c['expected']), f2(c['deviation']), f2(c['tolerance'])))
            print('%-7s %s | %s | %s %s' % (c['status'], c['name'], d, c.get('measure_id') or '', c.get('source') or ''))

# ---------------- SVG ----------------
COL = dict(bg='#ece3cf', paper='#f6f0e2', ink='#34281c', stone='#b9a98a', stone2='#d6c9ad', gold='#c4962a', gold2='#e8c45a',
           red='#b02a1e', green='#2a7a3c', blue='#2a4a8c', warn='#b0751a', grey='#8a7d68', bronze='#9c7a3c')

def font_family():
    for d in [os.path.join(ROOT, 'work', 'fonts'), os.path.expanduser('~/.fonts'), os.path.expanduser('~/.local/share/fonts')]:
        if os.path.isdir(d) and any('vilna' in f.lower() for f in os.listdir(d)): return "'BAW Vilna', 'BA Vilna', 'FreeSerif', 'DejaVu Sans'", True
    return "'FreeSerif', 'DejaVu Sans', serif", False

def esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.el = w, h, []
        self.ff, self.vilna = font_family()
    def add(self, s): self.el.append(s)
    def rect(self, x, y, w, h, fill='none', stroke=None, sw=1, dash=None, op=None):
        if w < 0: x, w = x + w, -w
        if h < 0: y, h = y + h, -h
        self.add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"%s%s%s/>' % (x, y, w, h, fill,
                 (' stroke="%s" stroke-width="%s"' % (stroke, sw)) if stroke else '', (' stroke-dasharray="%s"' % dash) if dash else '',
                 (' fill-opacity="%s"' % op) if op is not None else ''))
    def line(self, x1, y1, x2, y2, stroke=None, sw=1.5, dash=None):
        self.add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%s"%s/>' % (x1, y1, x2, y2, stroke or COL['ink'], sw,
                 (' stroke-dasharray="%s"' % dash) if dash else ''))
    def circle(self, x, y, r, fill, stroke=None):
        self.add('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"%s/>' % (x, y, r, fill, (' stroke="%s"' % stroke) if stroke else ''))
    def poly(self, pts, fill, stroke=None, sw=1):
        self.add('<polygon points="%s" fill="%s"%s/>' % (' '.join('%.2f,%.2f' % p for p in pts), fill, (' stroke="%s" stroke-width="%s"' % (stroke, sw)) if stroke else ''))
    def text(self, x, y, s, size=16, fill=None, anchor='end', weight='normal', title=False, rot=None):
        """anchor: 'end' = מיושר לימין (בכיוון rtl 'start' הוא ימין) – כאן משתמשים במונחים פיזיים: right/left/middle."""
        a = {'right': 'start', 'left': 'end', 'middle': 'middle', 'end': 'start', 'start': 'end'}[anchor]
        ls = ' letter-spacing="0.02em"' if title else ''
        tr = (' transform="rotate(%s %.2f %.2f)"' % (rot, x, y)) if rot else ''
        self.add('<text x="%.2f" y="%.2f" font-size="%.1f" fill="%s" text-anchor="%s" direction="rtl" font-weight="%s"%s%s>%s</text>' % (
            x, y, size, fill or COL['ink'], a, weight, ls, tr, esc(s)))
    def dim(self, x1, y1, x2, y2, label, sub=None, col=None, side=1, size=17, off=10, ly=None):
        """קו מידה עם חיצים ותוויות. side: לאיזה צד של הקו התווית (+1/-1)."""
        col = col or COL['ink']; self.line(x1, y1, x2, y2, col, 1.6)
        import math
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L; nx, ny = -uy, ux
        for (px, py, s) in [(x1, y1, 1), (x2, y2, -1)]:
            self.poly([(px, py), (px + s * ux * 9 + nx * 3.5, py + s * uy * 9 + ny * 3.5), (px + s * ux * 9 - nx * 3.5, py + s * uy * 9 - ny * 3.5)], col)
            self.line(px - nx * 7, py - ny * 7, px + nx * 7, py + ny * 7, col, 1.2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if ly is not None: my = ly
        if abs(dx) >= abs(dy):   # אופקי
            y0 = my - off if side > 0 else my + off + size
            self.text(mx, y0 - (size + 2 if sub and side > 0 else 0), label, size, col, 'middle', 'bold')
            if sub: self.text(mx, y0 + (0 if side > 0 else size + 2), sub, size * 0.78, col, 'middle')
        else:                    # אנכי
            x0 = mx + side * off; anc = 'left' if side > 0 else 'right'
            self.text(x0, my - 2, label, size, col, anc, 'bold')
            if sub: self.text(x0, my + size * 0.95, sub, size * 0.78, col, anc)
    def save(self, svg_path, png_path=None):
        body = '\n'.join(self.el)
        s = ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
             'font-family="%s">\n<rect width="100%%" height="100%%" fill="%s"/>\n%s\n</svg>\n') % (self.w, self.h, self.w, self.h, esc(self.ff), COL['bg'], body)
        os.makedirs(os.path.dirname(os.path.abspath(svg_path)), exist_ok=True)
        open(svg_path, 'w', encoding='utf-8').write(s)
        if png_path: return to_png(svg_path, png_path)
        return None

def font_env():
    """rsvg-convert מוצא גופנים רק דרך fontconfig – מוסיפים את work/fonts (BA Vilna פרטי, לא במאגר; שם המשפחה בקובץ: "BAW Vilna"). לילה יא."""
    env = dict(os.environ)
    fd = os.path.join(ROOT, 'work', 'fonts')
    if os.path.isdir(fd) and any('vilna' in f.lower() for f in os.listdir(fd)):
        conf = os.path.join(ROOT, 'work', 'fonts.conf')
        open(conf, 'w').write('<?xml version="1.0"?>\n<!DOCTYPE fontconfig SYSTEM "fonts.dtd">\n<fontconfig><include ignore_missing="yes">/etc/fonts/fonts.conf</include>'
                              '<dir>%s</dir></fontconfig>\n' % fd)
        env['FONTCONFIG_FILE'] = conf
    return env

def to_png(svg_path, png_path):
    rs = shutil.which('rsvg-convert')
    if rs:
        subprocess.run([rs, '-f', 'png', '-o', png_path, svg_path], check=True, env=font_env()); return png_path
    try:
        import cairosvg; cairosvg.svg2png(url=svg_path, write_to=png_path); return png_path
    except Exception as e:
        print('אזהרה: אין rsvg-convert/cairosvg – נשמר SVG בלבד (%s)' % e, file=sys.stderr); return None

def legend_checks(svg, checks, x_right, y, width, size=15, cols=1):
    """לוח בדיקות: עיגול צבע + שורה. מחזיר y סופי."""
    colmap = {'PASS': COL['green'], 'FAIL': COL['red'], 'MISSING': COL['warn'], 'WARN': COL['warn'], 'INFO': COL['blue']}
    cw = width / cols; row = size * 1.55
    for i, c in enumerate(checks):
        cx = x_right - (i % cols) * cw; cy = y + (i // cols) * row
        svg.circle(cx - 8, cy - size * 0.35, 7, colmap.get(c['status'], COL['grey']))
        mark = {'PASS': '✓', 'FAIL': '✗'}.get(c['status'], '!')
        svg.add('<text x="%.1f" y="%.1f" font-size="11" fill="#fff" text-anchor="middle" font-family="DejaVu Sans">%s</text>' % (cx - 8, cy - size * 0.35 + 4, mark))
        d = c.get('detail') or ('%s (נדרש %s, סטייה %s)' % (f2(c['measured']), f2(c['expected']), f2(c['deviation'])))
        ref = ' · '.join(x for x in [c.get('measure_id'), c.get('source')] if x)
        s = '%s %s – %s%s' % (c['status'], c['name'], d, (' · ' + ref) if ref else '')
        maxch = int(cw / (size * 0.48))
        if len(s) > maxch: s = s[:maxch - 1] + '…'
        svg.text(cx - 22, cy, s, size, colmap.get(c['status']) if c['status'] == 'FAIL' else COL['ink'], 'right')
    return y + ((len(checks) + cols - 1) // cols) * row

def open_model(blend=None, objects=None):
    if blend: return Model(blend), 'model'
    if objects: return Objects(json.load(open(objects, encoding='utf-8'))), 'objects-json'
    return None, 'none'

def argv_get(a, k, d=None): return a[a.index(k) + 1] if k in a else d
