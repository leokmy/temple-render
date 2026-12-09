#!/usr/bin/env python3
# rambam_order.py – "סדר הרמב"ם" לתמיד של שחר (הממציא, סבב לילה כ, 9.12.2026).
#
# המטרה הגדולה: הסרט לפי סדר הרמב"ם – הטבת חמש הנרות אחרי הזריקה (רמב"ם תמידין ומוספין ו,ג;
# data/decision_lamps_order.md). הכלי בודק את אילוצי הסדר שב-data/rambam_order_tamid.json (כל אחד עם מראה מקום
# שלשונו אומתה ב-data/lashon_verified.json) מול חמישה מקורות סדר בפרויקט, כל אחד בנפרד:
#   path      data/avoda_path.json – מספר התחנה n
#   plan      data/tamid_film_plan.json – תחילת השורה הראשונה של התחנה
#   clock     data/animatic_t407_timeline.json (או t377) – film_start
#   narration data/narration_schedule_tamid_v1.json – תחילת המשפט הראשון
#   sound     data/sound_map_cues.json – t0 של הרמז הראשון
# תחנה בלי זמן במקור (הזריקה – טקסט בלבד, אין דם) נמדדת לפי proxies (סוף השחיטה).
# אילוץ שהופר ויש לו other_view – מדווח עם הדעה האחרת (סדר אביי), כדי שהתיקון לא ימחק את ההערה.
# בנוסף: "סדר היעד" – מיון טופולוגי יציב של סדר avoda_path לפי האילוצים (התחנות זזות רק כמה שצריך),
# ודף HTML (work/out/rambam_order.html) – שני הסדרים זה מול זה, עם הפריים האחרון של כל תחנה (director_board).
# הכלי אינו משנה שום קובץ נתונים; קוד יציאה 0, או 1 עם --strict כשיש הפרה (לסוכן א אחרי T-440).
# שימוש: python3 -I tools/rambam_order.py [--frames work/frames_board] [--out work/out] [--strict]
import os, sys, json, html, argparse, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import lashon_audit as la  # noqa: E402

RULES = 'data/rambam_order_tamid.json'
TIMELINES = ['data/animatic_t407_timeline.json', 'data/animatic_t377_timeline.json']


def load(root, rel):
    try:
        return json.load(open(os.path.join(root, rel), encoding='utf-8'))
    except Exception:
        return None


def _first(pairs):
    """[(key, t0, t1)] → {key: (min t0, max t1)}"""
    out = {}
    for k, a, b in pairs:
        if not k or not isinstance(a, (int, float)):
            continue
        b = b if isinstance(b, (int, float)) else a
        if k in out:
            out[k] = (min(out[k][0], a), max(out[k][1], b))
        else:
            out[k] = (a, b)
    return out


def sources(root):
    path = load(root, 'data/avoda_path.json') or {}
    plan = load(root, 'data/tamid_film_plan.json') or {}
    tlr = next((t for t in TIMELINES if os.path.exists(os.path.join(root, t))), None)
    tl = load(root, tlr) if tlr else {}
    sched = (load(root, 'data/narration_schedule_tamid_v1.json') or {}).get('schedule') or []
    cues = (load(root, 'data/sound_map_cues.json') or {}).get('cues') or []
    return {
        'path': ('data/avoda_path.json', _first((s.get('key'), s.get('n'), s.get('n')) for s in path.get('stations') or [])),
        'plan': ('data/tamid_film_plan.json', _first((r.get('station_key'), r.get('start'), r.get('end')) for r in plan.get('rows') or [])),
        'clock': (tlr or '—', _first((s.get('key'), s.get('film_start'), s.get('film_end')) for s in (tl or {}).get('stations') or [])),
        'narration': ('data/narration_schedule_tamid_v1.json', _first((x.get('key'), x.get('start'), x.get('end')) for x in sched)),
        'sound': ('data/sound_map_cues.json', _first((c.get('station'), c.get('t0'), c.get('t1')) for c in cues)),
    }


def pos(key, tab, proxies, edge='start'):
    """זמן התחנה במקור; דרך proxy כשאין לה זמן. (ערך, הערה)"""
    if key in tab:
        return (tab[key][0] if edge == 'start' else tab[key][1]), None
    p = proxies.get(key)
    if p and p.get('station') in tab:
        v = tab[p['station']]
        return (v[1] if p.get('edge') == 'end' else v[0]), 'לפי %s (%s)' % (p['station'], 'סוף' if p.get('edge') == 'end' else 'תחילה')
    return None, None


def target_order(keys, cons):
    """מיון טופולוגי יציב: בכל צעד – התחנה המוקדמת ביותר בסדר הנוכחי שכל קודמותיה כבר הוצבו."""
    preds = {k: set() for k in keys}
    for c in cons:
        if c['before'] in preds and c['after'] in preds:
            preds[c['after']].add(c['before'])
    out, left = [], list(keys)
    while left:
        k = next((x for x in left if preds[x] <= set(out)), None)
        if k is None:   # מעגל – לא אמור לקרות
            out += left
            break
        out.append(k)
        left.remove(k)
    return out


def build(root):
    rules = load(root, RULES) or {}
    cons, proxies = rules.get('constraints') or [], rules.get('proxies') or {}
    ver, _ = la.load_verified(os.path.join(root, 'data', 'lashon_verified.json'))
    srcs = sources(root)
    issues, table = [], []
    for c in cons:
        refs = [r.strip() for r in c['ref'].split(';')]
        ok_ref = all(la.verified_key(r, ver) for r in refs)
        if not ok_ref:
            issues.append({'code': 'R0', 'id': c['id'], 'src': None, 'msg': 'מראה המקום %s אינו ב-lashon_verified.json' % c['ref']})
        row = {'id': c['id'], 'before': c['before'], 'after': c['after'], 'ref': c['ref'], 'ref_ok': ok_ref,
               'note': c.get('note'), 'other_view': c.get('other_view'), 'by_src': {}}
        for name, (rel, tab) in srcs.items():
            a, pa = pos(c['before'], tab, proxies, 'start')
            b, pb = pos(c['after'], tab, proxies, 'start')
            if c['after'] in proxies and c['after'] not in tab:      # proxy "אחרי" = סוף התחנה המייצגת
                b, pb = pos(c['after'], tab, proxies)
            if c['before'] in proxies and c['before'] not in tab:
                a, pa = pos(c['before'], tab, proxies)
            if a is None or b is None or (pa and pb):
                row['by_src'][name] = {'status': 'n/a'}
                continue
            st = 'PASS' if a < b or (pa and a <= b) or (pb and a <= b) else 'FAIL'
            row['by_src'][name] = {'status': st, 'before_t': a, 'after_t': b, 'proxy': pa or pb}
            if st == 'FAIL':
                issues.append({'code': c['id'], 'id': c['id'], 'src': name, 'file': rel,
                               'msg': '%s (%s) לא לפני %s (%s) ב-%s%s – %s%s' % (
                                   c['before'], a, c['after'], b, rel, (' [%s]' % (pa or pb)) if (pa or pb) else '',
                                   c['ref'], ('; דעה אחרת: ' + c['other_view']) if c.get('other_view') else '')})
        table.append(row)
    path = load(root, 'data/avoda_path.json') or {}
    st = sorted(path.get('stations') or [], key=lambda s: s.get('n') or 0)
    cur = [s['key'] for s in st]
    tgt = target_order(cur, cons)
    moved = [k for i, k in enumerate(tgt) if cur.index(k) != i]
    # סוכן ב (לילה כא, T-450): סדר אביי אליבא דאבא שאול (יומא לג,א; יומא יד,ב) – הדעה האחרת, לטור השמאלי בדף:
    # הטבת חמש הנרות לפני דם התמיד, כלומר לפני השחיטה והזריקה; שאר התחנות כסדר היעד.
    abaye = list(tgt)
    if 'hatava5' in abaye and 'shechita' in abaye and abaye.index('hatava5') > abaye.index('shechita'):
        abaye.remove('hatava5'); abaye.insert(abaye.index('shechita'), 'hatava5')
    nf = len([i for i in issues if i['code'] != 'R0'])
    return {'tool': 'rambam_order', 'generated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
            'status': 'FAIL' if nf else ('WARN' if issues else 'PASS'),
            'summary': {'constraints': len(cons), 'violations': nf,
                        'by_src': {n: sum(1 for r in table if r['by_src'].get(n, {}).get('status') == 'FAIL') for n in srcs},
                        'unverified_refs': sum(1 for i in issues if i['code'] == 'R0')},
            'sources': {n: v[0] for n, v in srcs.items()}, 'current_order': cur, 'target_order': tgt, 'moved': moved, 'abaye_order': abaye,
            'titles': {s['key']: s.get('title') for s in st}, 'show': {s['key']: bool(s.get('show')) for s in st},
            'table': table, 'issues': issues}


PAGE = r'''<title>סדר העבודה – אביי והרמב"ם</title>
<meta name="claude:search" content="השוואה בין סדר התחנות בסרט על עבודת התמיד של שחר לבין סדר הרמב&quot;ם בהלכות תמידין ומוספין פרק ו. שני טורים זה מול זה עם תמונה לכל תחנה, התחנות שזזות מסומנות, וטבלת אילוצי סדר עם מראי מקום ותוצאת בדיקה לכל קובץ.">
<meta name="claude:viewport-fit-sides" content="cover">
<link href="https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@500;700&family=Heebo:wght@400;500;700&display=swap" rel="stylesheet">
<style>
/* VOICE work – גיליון השוואה של עורך
   IDEA שני טורי לוח העריכה: הסדר שבסרט מול סדר הרמב"ם, וקו שמראה מה זז
   PICTURE שני הטורים עם תמונות התחנות, התחנה שזזה מודגשת בזהב
   COLOUR אבן בהירה / לילה, דיו חום, זהב למה שזז, אדום להפרה, ירוק לעבר
   TYPE Frank Ruhl Libre + Heebo
   LAYOUT כותרת וממצא; שני טורים (טור אחד בטלפון); טבלת אילוצים מתחת */
:root{color-scheme:light dark;--bg:light-dark(#f4efe4,#15130f);--card:light-dark(#fffdf7,#201d17);--ink:light-dark(#231c12,#efe7d6);--mute:light-dark(#6d6252,#a99d88);--line:light-dark(#ddd3bf,#3a342a);--gold:light-dark(#a8741a,#e0b154);--bad:light-dark(#b3321f,#f07a63);--ok:light-dark(#2f7a48,#6fc58c)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 Heebo,Arial,sans-serif;margin:0;overflow-x:clip}
.band{padding-block:clamp(20px,3vw,40px);padding-left:max(4vw,16px,env(safe-area-inset-left,0px));padding-right:max(4vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1180px;margin:0 auto}
h1{font:700 clamp(30px,4vw,44px)/1.08 "Frank Ruhl Libre",serif;letter-spacing:.2em;margin:0 0 8px}
h2{font:700 22px/1.2 "Frank Ruhl Libre",serif;margin:0 0 10px}
.lede{font-size:18px;max-width:72ch;margin:0}
.cols{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin-top:18px}
ol{list-style:none;margin:0;padding:0}
li.s{display:grid;grid-template-columns:2.2em 96px minmax(0,1fr);gap:10px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:5px;padding:5px 8px;margin-bottom:5px}
li.s.mv{border-color:var(--gold);box-shadow:inset -4px 0 0 var(--gold)}
li.s.txt{opacity:.75}
li.s b{font:700 18px "Frank Ruhl Libre",serif;color:var(--gold);font-variant-numeric:tabular-nums}
li.s img,li.s .ph{width:96px;aspect-ratio:16/9;object-fit:cover;border-radius:3px;background:var(--line);display:block}
li.s .ph{display:grid;place-items:center;font-size:13px;color:var(--mute);text-align:center}
li.s small{display:block;color:var(--mute);font-size:13px}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14px;background:var(--card)}
th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:right;vertical-align:top}
th{font-weight:500;color:var(--mute)}
.P{color:var(--ok)}.F{color:var(--bad);font-weight:700}.N{color:var(--mute)}
.ov{font-size:13px;color:var(--mute)}
footer{color:var(--mute);font-size:13px;margin-top:14px}
@media(max-width:700px){.cols{grid-template-columns:minmax(0,1fr)}}
</style>
<div class="band"><div class="wrap">
<h1>סדר העבודה – אביי והרמב"ם</h1>
<p class="lede" id="lede"></p>
<div class="cols"><section><h2 id="curh">הסדר בסרט היום</h2><ol id="cur"></ol></section><section><h2 id="tgth">סדר היעד – רמב"ם תמידין ומוספין ו</h2><ol id="tgt"></ol></section></div>
</div></div>
<div class="band" style="padding-top:0"><div class="wrap">
<h2>אילוצי הסדר ומקורותיהם</h2>
<div class="scroll"><table id="tbl"></table></div>
<footer id="foot"></footer>
</div></div>
<script id="data" type="application/json">__DATA__</script>
<script>
{
const D=JSON.parse(document.getElementById('data').textContent);
const E=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const S=D.summary,mv=new Set(D.moved);
document.getElementById('lede').textContent=S.violations?`${S.violations} הפרות של סדר הרמב"ם בקובצי הפרויקט. התחנות שזזות בסדר היעד: ${D.moved.map(k=>D.titles[k]).join(', ')}. הדעה האחרת (סדר אביי) נשארת כהערה בערך ובקריינות.`:'כל קובצי הסרט כבר בסדר הרמב"ם.';
const li=(k,i)=>{const im=D.thumbs[k];const t=!D.show[k];return `<li class="s${mv.has(k)?' mv':''}${t?' txt':''}"><b>${i+1}</b>${im?`<img alt="" src="${im}">`:`<span class="ph">${t?'טקסט בלבד':'אין פריים'}</span>`}<span>${E(D.titles[k]||k)}<small><bdi>${E(k)}</bdi>${t?' · טקסט בלבד – אין דם':''}${mv.has(k)?' · זזה':''}</small></span></li>`};
// T-450: כשהסרט כבר בסדר הרמב"ם – הטור הימני הוא סדר הרמב"ם (במודל ובסרט), והשמאלי – סדר אביי אליבא דאבא שאול (דעה אחרת)
if(!S.violations&&D.abaye_order){mv.clear();D.abaye_order.forEach((k,i)=>{if(D.target_order[i]!==k)mv.add(k);});
 document.getElementById('curh').textContent='סדר אביי אליבא דאבא שאול – יומא לג,א (דעה אחרת)';
 document.getElementById('tgth').textContent='סדר הרמב"ם – תמידין ומוספין ו,א–ג (במודל ובסרט)';
 document.getElementById('lede').textContent='הסרט והסיור הולכים בסדר הרמב"ם: שוחטים וזורקים, ואחר כך מטיבים את חמש הנרות (תמידין ומוספין ו,ג). לאביי, בסדר המערכה אליבא דאבא שאול, הטבת חמש הנרות קודמת לדם התמיד (יומא לג,א). התחנות שבזהב – מה שזז בין שני הסדרים. הזריקה – טקסט בלבד, בלי תמונה.';}
document.getElementById('cur').innerHTML=(!S.violations&&D.abaye_order?D.abaye_order:D.current_order).map(li).join('');
document.getElementById('tgt').innerHTML=D.target_order.map(li).join('');
const srcs=Object.keys(D.sources);
const cell=x=>!x||x.status==='n/a'?'<td class="N">—</td>':`<td class="${x.status==='PASS'?'P':'F'}">${x.status==='PASS'?'עבר':'הפרה'}${x.proxy?'<br><span class="ov">'+E(x.proxy)+'</span>':''}</td>`;
document.getElementById('tbl').innerHTML='<thead><tr><th>אילוץ</th><th>לפני ← אחרי</th><th>מקור</th>'+srcs.map(s=>`<th>${E(s)}</th>`).join('')+'</tr></thead><tbody>'+D.table.map(r=>`<tr><td>${E(r.id)}</td><td>${E(D.titles[r.before]||r.before)} ← ${E(D.titles[r.after]||r.after)}<div class="ov">${E(r.note||'')}${r.other_view?'<br>דעה אחרת: '+E(r.other_view):''}</div></td><td>${E(r.ref)}${r.ref_ok?' ✓':' (לא אומת)'}</td>${srcs.map(s=>cell(r.by_src[s])).join('')}</tr>`).join('')+'</tbody>';
document.getElementById('foot').textContent=`נוצר ${D.generated} ב-tools/rambam_order.py מתוך data/rambam_order_tamid.json · ✓ = לשון המקור אומתה ב-data/lashon_verified.json · הכרעה: data/decision_lamps_order.md.`;
}
</script>
'''


def write_html(rep, p, frames_dir):
    thumbs = {}
    try:
        import director_board as db
        fr = db.index_frames(frames_dir)
        plan = load(ROOT if not rep.get('_root') else rep['_root'], 'data/tamid_film_plan.json') or {}
        for r in plan.get('rows') or []:
            k = r.get('station_key')
            if k not in thumbs and fr.get(r.get('shot')):
                thumbs[k] = db.thumb(fr[r['shot']]['path'], 200)
    except Exception:
        pass
    d = dict(rep, thumbs=thumbs)
    d.pop('_root', None)
    open(p, 'w', encoding='utf-8').write(PAGE.replace('__DATA__', json.dumps(d, ensure_ascii=False).replace('</', '<\\/')))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--frames', default=None)
    ap.add_argument('--out', default=None)
    ap.add_argument('--strict', action='store_true')
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    out = a.out or os.path.join(root, 'work', 'out')
    os.makedirs(out, exist_ok=True)
    rep = build(root)
    json.dump(rep, open(os.path.join(out, 'rambam_order.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    rep['_root'] = root
    write_html(rep, os.path.join(out, 'rambam_order.html'), a.frames or os.path.join(root, 'work', 'frames_board'))
    s = rep['summary']
    print('rambam_order: %s – %d אילוצים, %d הפרות (%s); זזות בסדר היעד: %s' % (
        rep['status'], s['constraints'], s['violations'], ', '.join('%s %d' % kv for kv in s['by_src'].items()),
        ', '.join(rep['moved']) or '—'))
    for i in rep['issues']:
        print('%-4s %-9s %s' % (i['code'], i.get('src') or '', i['msg']))
    print('דף:', os.path.join(out, 'rambam_order.html'))
    return 1 if (a.strict and s['violations']) else 0


if __name__ == '__main__':
    sys.exit(main())
