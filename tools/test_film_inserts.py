# -*- coding: utf-8 -*-
"""T-1119 / T-1154 (סוכן ה, תחנה 3, 12.12.2026): בדיקת שוטי הביניים של v76 ברצף הסרט וסדר שוט הנגר בטיזר.
בלי bpy. python3 -I tools/test_film_inserts.py"""
import os, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(os.path.join(ROOT, p), encoding='utf-8'))
ins = J('data/film_inserts_v76.json')
plan = {r['shot']: r for r in J(ins['plan'])['rows']}
cues = {c['id']: c for c in J(ins['cues'])['cues']}
shots76 = {s['name'] for s in J('shots/v76_station2_a.json')}
I = {x['id']: x for x in ins['inserts']}
n = 0
EPS = 0.011


def ok(cond, msg):
    global n
    n += 1
    assert cond, msg


ok(len(I) == len(ins['inserts']), 'מזהי שוטי ביניים כפולים')
ok(not set(ins['qa_passed']) & set(ins['qa_failed']), 'פריים גם עבר וגם נכשל')
ok(set(ins['qa_passed']) | set(ins['qa_failed']) == shots76, 'רשימות ה-QA אינן מכסות את shots/v76_station2_a.json')
for x in ins['inserts']:
    f = x['frame']
    ok(f in ins['qa_passed'], '%s: הפריים %s לא עבר visual_qa בחווה' % (x['id'], f))
    ok(f not in ins['not_for_use'], '%s: הפריים %s מסומן "לא לשימוש"' % (x['id'], f))
    ok(not f.startswith('V75_pishpash'), '%s: פריים פשפש של v75' % x['id'])
    r = plan.get(x['over_shot'])
    ok(r is not None, '%s: אין שוט %s בתכנית' % (x['id'], x['over_shot']))
    ok(r['station_n'] == x['station_n'], '%s: מספר תחנה' % x['id'])
    ok(r['start'] - EPS <= x['at'] and x['at'] + x['dur'] <= r['end'] + EPS, '%s: חורג מחלון השוט %s' % (x['id'], x['over_shot']))
    ok(x['dur'] >= 1.0, '%s: קצר משנייה' % x['id'])
    ok(x['refs'] and x.get('source'), '%s: בלי מראה מקום' % x['id'])
    ok(len(x['line'].split()) <= 25, '%s: כרטיס ארוך מ-25 מילים' % x['id'])
    ok('דם' not in x['line'].replace('אדם', '').replace('קודם', '').split(), '%s: "דם" בכרטיס' % x['id'])
    if x.get('sound_cue'):
        c = cues[x['sound_cue']]
        ok(c['t0'] - EPS <= x['at'] and x['at'] + x['dur'] <= c['t1'] + EPS, '%s: מחוץ לחלון הרמז %s' % (x['id'], x['sound_cue']))
# אין חפיפה בין שוטי ביניים
S = sorted(ins['inserts'], key=lambda x: x['at'])
for a, b in zip(S, S[1:]):
    ok(a['at'] + a['dur'] <= b['at'] + EPS, 'חפיפה: %s / %s' % (a['id'], b['id']))
# כללי הסדר
for o in ins['order']:
    for i in o['inserts']:
        end = I[i]['at'] + I[i]['dur']
        if o.get('before_cue'):
            ok(end <= cues[o['before_cue']]['t0'] + EPS, '%s אינו לפני הרמז %s' % (i, o['before_cue']))
        if o.get('before_shot'):
            ok(end <= plan[o['before_shot']]['start'] + EPS, '%s אינו לפני השוט %s' % (i, o['before_shot']))
        if o.get('within_cue'):
            c = cues[o['within_cue']]
            ok(c['t0'] - EPS <= I[i]['at'] and end <= c['t1'] + EPS, '%s אינו בתוך הרמז %s' % (i, o['within_cue']))
# כל פריימי הפשפש של v75 מוחלפים או מסומנים
for k in 'abc':
    ok('V75_pishpash_' + k in ins['not_for_use'], 'V75_pishpash_%s אינו מסומן "לא לשימוש"' % k)

# T-1154: בנתוני הבנייה המלאה של הטיזר – הפשפש ← הנגר ← פתיחת השער וקולו (תמיד ג,ז)
t = J('shots/gpt_teaser_v31_live.json')['shots']
names = [s['img'] for s in t]
neger = [i for i, s in enumerate(t) if 'נגר – בריח' in s.get('title', '')]
gate = [i for i, s in enumerate(t) if s.get('sfx') == 'gate_gadol']
ok(len(neger) == 1 and len(gate) == 1, 'שוט נגר אחד ושוט קול שער אחד')
ok(neger[0] < gate[0], 'שוט הנגר אחרי קול השער הגדול')
ok(names.index('K61_gpt') < neger[0], 'הפשפש (K61) אחרי הנגר')
ok(len(names) == len(set(names)), 'שוט כפול בטיזר')
ok(not any(x in names for x in ('K65_gem', 'K68_gem')), 'K65/K68 חזרו לטיזר')
ok(all('at' not in s for s in t), 'שדה at בנתוני בנייה מלאה')
v30 = J('shots/gpt_teaser_v30_live.json')['shots']
ok(sorted(names) == sorted(s['img'] for s in v30), 'v31 שונה מ-v30 ביותר מן הסדר')
ok({s['img']: (s['title'], s['src']) for s in t} == {s['img']: (s['title'], s['src']) for s in v30}, 'כותרת או מקור השתנו')
print('test_film_inserts: %d/%d PASS' % (n, n))
