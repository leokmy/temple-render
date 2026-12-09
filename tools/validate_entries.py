#!/usr/bin/env python3
"""T-176: בודק את ערכי המחלקה העיונית (entries/*.json).

בדיקות:
 1. סכמה (entries/schema.json) – ב-jsonschema אם מותקן, אחרת בדיקה מובנית של שדות חובה וערכים.
 2. id זהה לשם הקובץ.
 3. כל מפתח ב-measures קיים ב-data/measures.json.
 4. כל מספר בתקציר מופיע באחת המידות שהערך מפנה אליהן (ערך, ציר/סוג או הערה ב-measures.json).
 5. כל related מצביע על ערך קיים, או מסומן {"status":"מתוכנן"}; כל halachot.entry_id ו-parent – ערך קיים.
 6. כל ציטוט (quote_short) – עד 25 מילים.
 7. תקציר – עד 5 שורות.
 8. (T-324) direction: כל מזהה Dxx קיים ב-data/directions.json, ו-binding/other זהים לרשם;
    אזהרה כשעובדה ברשם מפנה לערך (entry) וחסרה בו, או כשהערך מפנה לעובדה של ערך אחר.
    T-396: entry ברשם יכול להיות מזהה אחד או רשימת מזהים (עובדה אחת לכמה ערכים, למשל D30: duchan ו-chatzotzrot);
    כל מזהה ברשימה חייב להיות ערך קיים.
יציאה בקוד 1 על כל שגיאה.
שימוש: python3 tools/validate_entries.py [entries_dir]
"""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ED = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'entries'
SKIP = {'schema.json', 'bundle.json'}
MAX_QUOTE_WORDS = 25
NUM = re.compile(r'(?<![A-Za-z])\d+(?:\.\d+)?')

directions = {f['id']: f for f in json.load(open(ROOT / 'data' / 'directions.json', encoding='utf-8')).get('facts', [])}
measures = {m['id']: m for m in json.load(open(ROOT / 'data' / 'measures.json', encoding='utf-8'))}
schema = json.load(open(ED / 'schema.json', encoding='utf-8'))
files = sorted(p for p in ED.glob('*.json') if p.name not in SKIP)
entries = {}
errors, warns = [], []

def err(f, msg): errors.append(f'{f}: {msg}')

for p in files:
    try:
        entries[p.stem] = json.load(open(p, encoding='utf-8'))
    except Exception as e:
        err(p.name, f'JSON לא תקין: {e}')

try:
    import jsonschema
    V = jsonschema.Draft202012Validator(schema)
    def schema_errors(d):
        return [f"{'/'.join(map(str, e.absolute_path)) or '(שורש)'}: {e.message}" for e in V.iter_errors(d)]
except ImportError:
    warns.append('jsonschema לא מותקן – בדיקת סכמה מובנית מצומצמת')
    def schema_errors(d):
        out = [f'חסר שדה חובה {k}' for k in schema['required'] if k not in d]
        out += [f'שדה לא מוכר {k}' for k in d if k not in schema['properties']]
        if d.get('status') not in schema['properties']['status']['enum']: out.append('status לא חוקי')
        lv = schema['properties']['chain']['items']['properties']['level']['enum']
        out += [f'chain/{i}: level לא חוקי' for i, c in enumerate(d.get('chain', [])) if c.get('level') not in lv]
        return out

def norm(x):
    x = float(x); return round(x, 4)

def allowed_numbers(keys):
    s = set()
    for k in keys:
        m = measures.get(k)
        if not m: continue
        if isinstance(m.get('value_amot'), (int, float)): s.add(norm(m['value_amot']))
        for fld in ('axis_or_kind', 'note', 'component'):
            for n in NUM.findall(m.get(fld) or ''): s.add(norm(n))
    return s

def quotes(d):
    for i, c in enumerate(d.get('chain', [])):
        yield f'chain/{i}', c.get('quote_short')
    for i, s in enumerate((d.get('segula') or {}).get('items', [])):
        yield f'segula/{i}', s.get('quote_short')

for eid, d in entries.items():
    f = eid + '.json'
    for e in schema_errors(d): err(f, 'סכמה: ' + e)
    if d.get('id') != eid: err(f, f"id '{d.get('id')}' שונה משם הקובץ")
    keys = d.get('measures', [])
    for k in keys:
        if k not in measures: err(f, f'מפתח מידה {k} אינו קיים ב-data/measures.json')
    summ = d.get('summary', '')
    if len(summ.split('\n')) > 5: err(f, 'התקציר ארוך מ-5 שורות')
    ok = allowed_numbers(keys)
    for n in NUM.findall(summ):
        if norm(n) not in ok:
            err(f, f'המספר {n} בתקציר אינו מופיע באף מידה של הערך ({", ".join(keys) or "אין מידות"})')
    for r in d.get('related', []):
        rid = r if isinstance(r, str) else r.get('id')
        if isinstance(r, str) and rid not in entries:
            err(f, f"related '{rid}' אינו ערך קיים (אם הוא עתידי – סמן {{'id':..,'status':'מתוכנן'}})")
        if isinstance(r, dict) and rid in entries:
            warns.append(f"{f}: related '{rid}' כבר קיים – אפשר להסיר את הסימון 'מתוכנן'")
    for h in d.get('halachot', []):
        if 'entry_id' in h and h['entry_id'] not in entries: err(f, f"halachot → '{h['entry_id']}' אינו ערך קיים")
    if d.get('parent') and d['parent'] not in entries: err(f, f"parent '{d['parent']}' אינו ערך קיים")
    for where, q in quotes(d):
        if q and len(q.split()) > MAX_QUOTE_WORDS:
            err(f, f'{where}: ציטוט של {len(q.split())} מילים (מרב {MAX_QUOTE_WORDS})')
    for i, c in enumerate(d.get('chain', [])):
        if c.get('quote_short') and not c.get('url'): err(f, f'chain/{i}: ציטוט בלי קישור')
    for i, s in enumerate((d.get('segula') or {}).get('items', [])):
        if not s.get('url'): err(f, f'segula/{i}: בלי url')

def fact_entries(fact):
    """T-396: entry – מחרוזת או רשימה"""
    e = fact.get('entry')
    return [e] if isinstance(e, str) else list(e or [])

for fid, fact in directions.items():
    for e in fact_entries(fact):
        if e not in entries: errors.append(f'data/directions.json: {fid} – entry \'{e}\' אינו ערך קיים')

def as_set(b):
    return frozenset([b] if isinstance(b, str) else (b or []))

for eid, d in entries.items():
    f = eid + '.json'
    have = set()
    for i, it in enumerate(d.get('direction') or []):
        fid = it.get('id'); have.add(fid)
        fact = directions.get(fid)
        if not fact:
            err(f, f'direction/{i}: {fid} אינו קיים ב-data/directions.json'); continue
        if as_set(it.get('binding')) != as_set(fact.get('binding')):
            err(f, f"direction/{i}: {fid} – binding {it.get('binding')} שונה מן הרשם ({fact.get('binding')})")
        mine = {(o.get('dir'), o.get('by')) for o in it.get('other') or []}
        theirs = {(o.get('dir'), o.get('by')) for o in fact.get('other') or []}
        if {x[0] for x in mine} != {x[0] for x in theirs}:
            err(f, f'direction/{i}: {fid} – הדעה האחרת ({sorted(x[0] for x in mine)}) שונה מן הרשם ({sorted(x[0] for x in theirs)})')
        if fact.get('axis') == 'facing':   # T-365: כיוון פנים – axis, bearing ו-phrase זהים לרשם
            exp_b = {'צפון': 0, 'מזרח': 90, 'דרום': 180, 'מערב': 270}.get(fact.get('binding'))
            if it.get('axis') != 'facing':
                err(f, f'direction/{i}: {fid} – כיוון פנים בלי axis "facing" (יוצג כמקום)')
            if exp_b is not None and it.get('bearing') != exp_b:
                err(f, f"direction/{i}: {fid} – bearing {it.get('bearing')} במקום {exp_b} ({fact.get('phrase') or fact.get('binding')})")
            if fact.get('phrase') and it.get('phrase') != fact['phrase']:
                err(f, f"direction/{i}: {fid} – phrase \"{it.get('phrase')}\" שונה מן הרשם (\"{fact['phrase']}\")")
        if fact_entries(fact) and eid not in fact_entries(fact):
            warns.append(f"{f}: direction {fid} שייך ברשם לערך {', '.join(fact_entries(fact))}")
    for fid, fact in directions.items():
        if eid in fact_entries(fact) and fid not in have:
            warns.append(f'{f}: ברשם הכיוונים {fid} ({fact.get("subject")}) מפנה לערך – חסר בשדה direction')

for w in warns: print('אזהרה:', w)
for e in errors: print('שגיאה:', e)
print(f'{len(entries)} ערכים, {len(errors)} שגיאות')
sys.exit(1 if errors else 0)
