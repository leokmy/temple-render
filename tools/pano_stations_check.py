# בדיקת player/tour/pano_stations.json ו-PANO_STATIONS.md (קריאה בלבד). מדפיס בעיות ויוצא 1 אם יש.
# שימוש: python -X utf8 -I tools/pano_stations_check.py [נתיב-ל-json]
import json, math, os, re, sys

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'player', 'tour')
jpath = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, 'pano_stations.json')
mpath = os.path.join(os.path.dirname(os.path.abspath(jpath)), 'PANO_STATIONS.md')
problems = []
P = problems.append

d = json.load(open(jpath, encoding='utf8'))
st = d['stations']
ids = [s['id'] for s in st]
byid = {s['id']: s for s in st}
if len(ids) != len(byid):
    P('מזהים כפולים: ' + ', '.join(sorted({i for i in ids if ids.count(i) > 1})))

def yaw_ok(v):
    return isinstance(v, (int, float)) and 0 <= v < 360

for s in st:
    i = s['id']
    if not yaw_ok(s.get('yaw_deg')):
        P(f'{i}: yaw_deg מחוץ ל-[0,360): {s.get("yaw_deg")}')
    else:  # התאמה ל-loc/target
        dx, dy = s['target'][0] - s['loc'][0], s['target'][1] - s['loc'][1]
        calc = math.degrees(math.atan2(dx, dy)) % 360
        if min(abs(calc - s['yaw_deg']), 360 - abs(calc - s['yaw_deg'])) > 0.5:
            P(f'{i}: yaw_deg {s["yaw_deg"]} לא תואם loc->target ({calc:.1f})')
    nb = s.get('neighbours') or []
    if not nb:
        P(f'{i}: אין neighbours')
    for n in nb:
        j = n['id']
        if j not in byid:
            P(f'{i}: שכן לא קיים {j}'); continue
        if not yaw_ok(n.get('yaw_deg')):
            P(f'{i}->{j}: yaw_deg של שכן מחוץ ל-[0,360): {n.get("yaw_deg")}')
        if not (0 <= n.get('u', 0) <= 1 and 0 <= n.get('v', 0) <= 1):
            P(f'{i}->{j}: u/v מחוץ ל-[0,1]')
        back = [m for m in byid[j].get('neighbours') or [] if m['id'] == i]
        if not back:
            P(f'{i}->{j}: אין חזרה {j}->{i} (לא הדדי)')
        elif yaw_ok(n.get('yaw_deg')) and yaw_ok(back[0].get('yaw_deg')):
            diff = abs(((n['yaw_deg'] - back[0]['yaw_deg']) % 360) - 180)
            if diff > 1.0:
                P(f'{i}<->{j}: yaw הלוך/חזור אינם הפוכים (סטייה {diff:.1f})')
    # סטטוס מול קבצים
    stt, f, m = s.get('status'), s.get('file'), s.get('model')
    if stt == 'passed':
        if not f or not m:
            P(f'{i}: passed בלי file/model')
        else:
            mm = re.fullmatch(r'pano_(TP\d+)[a-z]?_[a-z0-9_]+?_(v\d+)\.jpg', f)
            if not mm:
                P(f'{i}: שם קובץ לא תקני: {f}')
            else:
                if mm.group(1) != i: P(f'{i}: הקובץ {f} שייך לתחנה {mm.group(1)}')
                if mm.group(2) != m: P(f'{i}: model={m} אך הקובץ {f}')
    else:
        if f or m:
            P(f'{i}: סטטוס {stt} אך יש file/model ({f}, {m})')
        if not s.get('pending_shot'):
            P(f'{i}: סטטוס {stt} בלי pending_shot')

files = [s['file'] for s in st if s.get('file')]
for f in {x for x in files if files.count(x) > 1}:
    P(f'קובץ מאושר מופיע יותר מפעם אחת: {f}')

# PANO_STATIONS.md
if os.path.exists(mpath):
    md = open(mpath, encoding='utf8').read()
    for f in sorted(set(re.findall(r'pano_TP\d+[a-z]?_[A-Za-z0-9_]+\.jpg', md))):
        if f not in files:
            P(f'MD מזכיר קובץ שאינו מאושר ב-JSON: {f}')
    mx = max(int(re.sub(r'\D', '', i)) for i in ids)
    m = re.search(r'TP01…TP(\d+)', md)
    if m and int(m.group(1)) != mx:
        P(f'MD אומר TP01…TP{m.group(1)} אך ב-JSON עד TP{mx}')
    passed = {s['id'] for s in st if s['status'] == 'passed'}
    # פיסקה על pending_shot נוסף: תחנה שכבר passed עם הווריאנט החדש
    # (סבב 15.12 20:35) תחנה passed עם pending_shot מותרת לפי הפורמט: קובץ מאושר + שדרוג שבדרך. רק pending_shot בלי shot ובלי reason הוא בעיה.
    for s in st:
        ps = s.get('pending_shot')
        if ps and not (ps.get('shot') or ps.get('reason')):
            P(f'{s["id"]}: pending_shot ריק')
    for mm in re.finditer(r'ב-TP04, TP07, TP10 יש `pending_shot` נוסף[^\n]*', md):
        bad = [i for i in ('TP04', 'TP07', 'TP10') if byid.get(i) and not byid[i].get('pending_shot')]
        if bad:
            P('MD טוען ש-' + ', '.join(bad) + ' עם pending_shot נוסף, אך ב-JSON אין')
        for i in ('TP04', 'TP07'):
            if byid.get(i) and byid[i].get('file') and not byid[i]['file'].endswith('_v87.jpg') and 'נשאר v87' in mm.group(0):
                P(f'MD: "הקובץ המאושר נשאר v87" אך {i} מאושר כ-{byid[i]["file"]}')
                break
else:
    P('PANO_STATIONS.md לא נמצא')

for p in problems:
    print(p)
print(f'{len(st)} תחנות, {len(problems)} בעיות')
sys.exit(1 if problems else 0)
