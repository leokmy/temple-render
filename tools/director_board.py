#!/usr/bin/env python3
# director_board.py – "לוח הבמאי" של תמיד של שחר (הממציא, סבב לילה יט, 9.12.2026).
#
# דף HTML אחד, עצמאי (RTL, תמונות מוטמעות), שמציג את 26 התחנות של data/avoda_path.json על שעון אחד –
# שעון האנימטיק העדכני (data/animatic_t407_timeline.json, ואם אינו קיים t377) – ולכל תחנה:
#   תמונה ממוזערת לכל שוט (הפריים האחרון שרונדר בחוות הרינדור, עם תוצאת visual_qa שלו),
#   השוטים בתכנית (data/tamid_film_plan.json), רמזי הקול (data/sound_map_cues.json),
#   משפטי הקריינות וזמנם (data/narration_schedule_tamid_v1.json) – אדום כשהמשפט מחוץ לחלון התחנה (N2),
#   הערך (entries/<id>.json), המקורות – מה אומת ומה לא (data/lashon_verified.json דרך lashon_refs),
#   ופערי הרצף מ-tools/tamid_continuity.py (כולל N2/V1/V2/L1 של T-426).
# למעלה: ציר הסרט – פס תחנות, פס פריימים, פס קול ופס קריינות על אותו שעון, וכותרת עם הממצא.
# הזריקה (תחנה 15) – טקסט בלבד (החלטת מיכאל: אין דם): בלי תמונה, בלי קול.
#
# פריימים: --frames <תיקייה> (קובצי TF_*.jpg ו-qa_*.json, גם בתתי-תיקיות), או --fetch N – מושך את N ענפי
#   frames/<run_id> האחרונים מן המאגר (git fetch --depth 1 + git archive) ל-work/frames_board/<run_id>.
#   לכל שוט נבחר הפריים מן הריצה החדשה ביותר שבה עבר visual_qa (אם אין – החדשה ביותר, מסומן "נכשל").
# פלט: work/out/director_board.html (+ director_board.json). שימוש:
#   python3 -I tools/director_board.py [--fetch 6] [--frames work/frames_board] [--out work/out]
import os, re, io, sys, json, glob, base64, argparse, subprocess, datetime, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import tamid_continuity as tc  # noqa: E402
import lashon_audit as la      # noqa: E402
import lashon_refs as lr       # noqa: E402


def fetch_frames(root, n, dest):
    out = subprocess.run(['git', '-C', root, 'ls-remote', 'origin', 'refs/heads/frames/*'], capture_output=True, text=True).stdout
    runs = sorted({int(m) for m in re.findall(r'refs/heads/frames/(\d+)', out)}, reverse=True)[:n]
    for r in runs:
        d = os.path.join(dest, str(r))
        if os.path.isdir(d) and os.listdir(d):
            continue
        os.makedirs(d, exist_ok=True)
        if subprocess.run(['git', '-C', root, 'fetch', '-q', '--depth', '1', 'origin', 'frames/%d' % r]).returncode:
            continue
        arch = subprocess.run(['git', '-C', root, 'archive', 'FETCH_HEAD'], capture_output=True).stdout
        subprocess.run(['tar', '-x', '-C', d], input=arch)
    return runs


def index_frames(frames_dir):
    """{shot: {'path', 'run', 'ok', 'fail'}} – הריצה החדשה ביותר שעברה QA לכל שוט."""
    best = {}
    if not frames_dir or not os.path.isdir(frames_dir):
        return best
    for jpg in glob.glob(os.path.join(frames_dir, '**', '*.jpg'), recursive=True):
        shot = os.path.splitext(os.path.basename(jpg))[0]
        d = os.path.dirname(jpg)
        run = int(re.sub(r'\D', '', os.path.basename(d)) or 0)
        qa = None
        for q in glob.glob(os.path.join(d, 'qa_*.json')):
            try:
                for it in json.load(open(q, encoding='utf-8')):
                    if it.get('file') == os.path.basename(jpg):
                        qa = it
            except Exception:
                pass
        ok = bool(qa and qa.get('ok'))
        rank = (ok, run)
        if shot not in best or rank > best[shot]['rank']:
            best[shot] = {'path': jpg, 'run': run, 'ok': ok, 'qa': qa is not None,
                          'fail': (qa or {}).get('fail') or [], 'rank': rank}
    return best


def thumb(path, w=360):
    try:
        from PIL import Image
        im = Image.open(path).convert('RGB')
        im.thumbnail((w, w))
        b = io.BytesIO()
        im.save(b, 'JPEG', quality=72, optimize=True)
        return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
    except Exception:
        return None


def build(root, frames_dir=None, timeline=None):
    timeline = timeline or tc.default_timeline(root)
    rep = tc.build(root, timeline)
    path = tc.load(root, 'data/avoda_path.json') or {}
    plan = tc.load(root, 'data/tamid_film_plan.json') or {}
    tl = tc.load(root, timeline) or {}
    cues = (tc.load(root, 'data/sound_map_cues.json') or {}).get('cues') or []
    sched = (tc.load(root, tc.SCHEDULE) or {}).get('schedule') or []
    ver, _ = la.load_verified(os.path.join(root, 'data', 'lashon_verified.json'))
    clock = {s['key']: (s['film_start'], s['film_end']) for s in tl.get('stations') or [] if isinstance(s.get('film_start'), (int, float))}
    total = tl.get('film_seconds') or max([e for _, e in clock.values()] or [plan.get('film_seconds') or 1])
    frames = index_frames(frames_dir)
    cont = {t['key']: t for t in rep['stations']}
    iss = {}
    for i in rep['issues']:
        if i['station'] and i['severity'] != 'INFO':
            iss.setdefault(i['station'], []).append('%s %s: %s' % (i['severity'], i['code'], i['msg']))
    out = []
    for st in path.get('stations') or []:
        key = st.get('key')
        win = clock.get(key)
        rows = [r for r in plan.get('rows') or [] if r.get('station_key') == key]
        shots = []
        for r in rows:
            f = frames.get(r.get('shot'))
            shots.append({'shot': r.get('shot'), 'plan': [r.get('start'), r.get('end')], 'lens': r.get('lens'),
                          'scene_time': r.get('scene_time'), 'line': (r.get('card') or {}).get('line'),
                          'img': thumb(f['path']) if f else None, 'run': f['run'] if f else None,
                          'qa': (('עבר' if f['ok'] else 'נכשל: ' + ', '.join(f['fail'])) if f and f['qa'] else ('אין QA' if f else 'לא רונדר'))})
        narr = []
        for x in sched:
            if x.get('key') != key:
                continue
            inside = None
            if win and isinstance(x.get('start'), (int, float)):
                inside = x['start'] >= win[0] - tc.TOL_NARR and x['end'] <= win[1] + tc.TOL_NARR
            narr.append({'s': x.get('sentence'), 'text': x.get('text'), 't': [x.get('start'), x.get('end')],
                         'src': x.get('source'), 'inside': inside})
        refs = lr.refs_of(st.get('src') or [])
        ent = st.get('entry')
        ent_title = None
        if ent and os.path.exists(os.path.join(root, 'entries', ent + '.json')):
            try:
                ent_title = json.load(open(os.path.join(root, 'entries', ent + '.json'), encoding='utf-8')).get('title')
            except Exception:
                pass
        c = cont.get(key, {})
        out.append({'n': st.get('n'), 'key': key, 'title': st.get('title'), 'phase': st.get('phase'), 'what': st.get('what'),
                    'show': bool(st.get('show')), 'text_only': key in tc.TEXT_ONLY_OK, 'win': win, 'shots': shots,
                    'cues': [{'id': q.get('id'), 't': [q.get('t0'), q.get('t1')], 'kind': q.get('kind'), 'label': q.get('label'),
                              'level': q.get('level'), 'inst': q.get('instrument')} for q in cues if q.get('station') == key],
                    'narr': narr, 'entry': ent, 'entry_title': ent_title,
                    'refs': [{'r': r, 'ok': bool(la.verified_key(r, ver))} for r in refs],
                    'gaps': c.get('gaps') or [], 'issues': iss.get(key, [])})
    s = rep['summary']
    return {'tool': 'director_board', 'generated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'clock': timeline,
            'total': total, 'summary': {k: s.get(k) for k in ('status', 'fail', 'warn', 'shown', 'complete', 'unverified_refs',
                                                              'narration_out_of_window', 'narration_scheduled', 'vtt_out_of_window')},
            'frames_found': sum(1 for x in out for sh in x['shots'] if sh['img']),
            'shots_total': sum(len(x['shots']) for x in out), 'stations': out}


PAGE = r'''<title>לוח הבמאי – תמיד של שחר</title>
<meta name="claude:search" content="לוח עבודה של במאי לסרט תלת-ממדי על עבודת התמיד של שחר במקדש. ציר זמן אחד לעשרים ושש התחנות, ולכל תחנה תמונות השוטים, רמזי הקול, משפטי הקריינות ומקורותיה, עם סימון מה מוכן ומה עוד פתוח. דומה לגיליון סיפור (storyboard) או לוח עריכה.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@500;700&family=Heebo:wght@400;500;700&display=swap" rel="stylesheet">
<style>
/* VOICE work – לוח עריכה של במאי, צפוף ומסודר
   IDEA גיליון התזמון של חדר העריכה: ציר אחד, פסים מקבילים, ותחנה = כרטיס על הלוח
   PICTURE ציר הסרט כולו: פס תחנות, פס פריימים, פס קול ופס קריינות על שעון האנימטיק
   COLOUR אבן ירושלמית בהירה / לילה כהה, דיו חום-שחור, זהב המקדש מוביל, אדום לפער, ירוק לאומת
   TYPE Frank Ruhl Libre לכותרות + Heebo לטקסט
   LAYOUT כותרת וממצא למעלה, הציר ברוחב מלא, ומתחתיו רשת כרטיסי תחנות (טור אחד בטלפון) */
:root{color-scheme:light dark;--bg:light-dark(#f4efe4,#15130f);--card:light-dark(#fffdf7,#201d17);--ink:light-dark(#231c12,#efe7d6);--mute:light-dark(#6d6252,#a99d88);--line:light-dark(#ddd3bf,#3a342a);--gold:light-dark(#a8741a,#e0b154);--bad:light-dark(#b3321f,#f07a63);--ok:light-dark(#2f7a48,#6fc58c);--warn:light-dark(#b07413,#e7ad4a);--snd:light-dark(#3f5f8a,#8fb1e0);--night:light-dark(#2c3550,#3c4a70);--dawn:light-dark(#c98b4a,#9b6a3a)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 Heebo,"Noto Sans Hebrew",Arial,sans-serif;margin:0;overflow-x:clip}
.band{padding-block:clamp(20px,3vw,40px);padding-left:max(4vw,16px,env(safe-area-inset-left,0px));padding-right:max(4vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1320px;margin:0 auto}
h1{font:700 clamp(30px,4vw,46px)/1.08 "Frank Ruhl Libre",serif;letter-spacing:.2em;margin:0 0 6px}
.lede{font-size:18px;max-width:70ch;margin:0}
.figs{display:grid;grid-template-columns:repeat(auto-fit,minmax(9em,1fr));gap:10px 18px;margin:18px 0 4px}
.fg b{display:block;font:700 30px/1.1 "Frank Ruhl Libre",serif;font-variant-numeric:tabular-nums}.fg span{color:var(--mute);font-size:14px}
.fg.bad b{color:var(--bad)}.fg.ok b{color:var(--ok)}
.tl{overflow:hidden;position:relative;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:10px 12px 6px;margin-top:14px}
.lane{position:relative;height:30px;margin:4px 0}.lane.fr{height:46px}.lane .lab{position:absolute;right:-66px;top:5px;width:60px;font-size:13px;color:var(--mute)}.lane.fr .lab{top:13px}
.lanes,.axis{margin-right:66px}.lanes{position:relative}
.blk{position:absolute;top:0;bottom:0;border-left:1px solid var(--bg);overflow:hidden;font-size:13px;color:#fff;text-align:center;line-height:30px;cursor:pointer;text-decoration:none}
.blk.night{background:var(--night)}.blk.dawn{background:var(--dawn)}.blk.day{background:var(--gold)}
.blk:hover,.blk:focus{outline:2px solid var(--ink);z-index:2}
.fr img{position:absolute;top:0;height:46px;object-fit:cover;border-left:1px solid var(--bg)}
.mk{position:absolute;height:8px;border-radius:2px}.mk.s{background:var(--snd);opacity:.8}.mk.q{background:var(--mute);opacity:.45}
.mk.n{background:var(--ok)}.mk.x{background:var(--bad)}
.axis{position:relative;height:18px;font-size:13px;color:var(--mute);font-variant-numeric:tabular-nums}.axis span{position:absolute;transform:translateX(50%)}
.key{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px;color:var(--mute);margin-top:6px}.key i{display:inline-block;width:12px;height:8px;border-radius:2px;margin-left:5px;vertical-align:middle}
.ctl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 14px}
.ctl button{font:inherit;font-size:15px;min-height:40px;padding:4px 14px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:20px;cursor:pointer}
.ctl button[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,400px),1fr));gap:14px}
.st{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:12px 14px;scroll-margin-top:12px}
.st h2{font:700 21px/1.2 "Frank Ruhl Libre",serif;margin:0;display:flex;gap:10px;align-items:baseline}
.st h2 .no{color:var(--gold);font-variant-numeric:tabular-nums}.tm{color:var(--mute);font-size:14px;white-space:nowrap;font-variant-numeric:tabular-nums}
.pill{font-size:13px;border-radius:10px;padding:0 8px;margin-inline-start:auto;white-space:nowrap}.pill.ok{background:color-mix(in srgb,var(--ok) 18%,transparent);color:var(--ok)}.pill.w{background:color-mix(in srgb,var(--warn) 20%,transparent);color:var(--warn)}.pill.t{background:color-mix(in srgb,var(--mute) 20%,transparent);color:var(--mute)}
.shots{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:10px 0}
.shot figure{margin:0}.shot img,.shot .ph{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:3px;display:block;background:var(--line)}
.shot .ph{display:grid;place-items:center;color:var(--mute);font-size:13px;text-align:center;padding:6px}
.shot figcaption{font-size:13px;color:var(--mute);overflow-wrap:anywhere}.shot .bad{color:var(--bad)}
.sec{font-size:14px;margin-top:8px}.sec>b{display:block;font-size:13px;color:var(--mute);font-weight:500}
.nar{border-right:3px solid var(--ok);padding:2px 8px;margin:4px 0}.nar.x{border-color:var(--bad)}.nar .tm{display:block}
.refs{display:flex;flex-wrap:wrap;gap:4px}.refs span{font-size:13px;border-radius:3px;padding:0 6px;border:1px solid var(--line)}.refs .u{border-style:dashed;color:var(--warn)}
.iss{font-size:13px;color:var(--bad);margin:6px 0 0;padding-inline-start:18px}.iss li.W{color:var(--warn)}
.what{font-size:14px;color:var(--mute);margin:4px 0 0}
footer{color:var(--mute);font-size:13px}
@media(max-width:600px){.lane.fr{display:none}.blk{font-size:0}.lanes,.axis{margin-right:54px}.lane .lab{right:-54px;width:50px}}
</style>
<div class="band"><div class="wrap">
<h1>לוח הבמאי – תמיד של שחר</h1>
<p class="lede" id="lede"></p>
<div class="figs" id="figs"></div>
<div class="tl" aria-label="ציר הסרט"><div class="lanes" id="lanes"></div><div class="axis" id="axis"></div>
<div class="key"><span><i style="background:var(--night)"></i>לילה</span><span><i style="background:var(--dawn)"></i>שחר</span><span><i style="background:var(--gold)"></i>יום</span><span><i style="background:var(--snd)"></i>רמז קול</span><span><i style="background:var(--mute);opacity:.45"></i>שקט מוצהר</span><span><i style="background:var(--ok)"></i>קריינות בתוך התחנה</span><span><i style="background:var(--bad)"></i>קריינות מחוץ לחלון</span></div></div>
</div></div>
<div class="band" style="padding-top:0"><div class="wrap">
<div class="ctl" role="group" aria-label="סינון"><button id="f-all" aria-pressed="true">כל התחנות</button><button id="f-gap" aria-pressed="false">רק תחנות עם פער</button><button id="f-img" aria-pressed="false">רק שוטים שלא עברו QA</button></div>
<div class="grid" id="grid"></div>
<footer id="foot"></footer>
</div></div>
<script id="data" type="application/json">__DATA__</script>
<script>
{
const D=JSON.parse(document.getElementById('data').textContent);
const E=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const T=D.total, pc=t=>(100*t/T).toFixed(3)+'%', f=t=>(t==null?'—':Number(t).toFixed(1));
const S=D.summary, shown=D.stations.filter(s=>s.show);
const nOut=S.narration_out_of_window, unv=S.unverified_refs;
document.getElementById('lede').textContent=`${S.complete} מתוך ${S.shown} התחנות המוצגות שלמות (שוט, קול, קריינות, ערך, מקור) על שעון אחד של ${f(T)} שניות. `+(nOut?`${nOut} משפטי קריינות עדיין על השעון הישן ומקדימים את התחנה שלהם – זה הפער הגדול שנותר.`:'הקריינות כולה בתוך חלונות התחנות.');
const qaBad=D.stations.flatMap(s=>s.shots).filter(x=>x.img&&!/^עבר/.test(x.qa)).length;
const figs=[[S.shown,'תחנות מוצגות',''],[D.frames_found+'/'+D.shots_total,'שוטים עם פריים',''],[nOut,'משפטי קריינות מחוץ לחלון',nOut?'bad':'ok'],[S.vtt_out_of_window,'כתוביות מחוץ לחלון',S.vtt_out_of_window?'bad':'ok'],[unv,'מראי מקום שלשונם לא אומתה',unv?'':'ok'],[S.fail,'FAIL ברצף',S.fail?'bad':'ok']];
document.getElementById('figs').innerHTML=figs.map(([v,l,c])=>`<div class="fg ${c}"><b>${E(v)}</b><span>${E(l)}</span></div>`).join('');
const tod=s=>{const st=(s.shots[0]||{}).scene_time||'';return /night|לילה/.test(st)?'night':(/dawn|שחר|predawn/.test(st)?'dawn':'day')};
const W=shown.filter(s=>s.win);
let L='<div class="lane"><span class="lab">תחנות</span>'+W.map(s=>`<a class="blk ${tod(s)}" href="#s${s.n}" style="right:${pc(s.win[0])};width:${pc(s.win[1]-s.win[0])}" title="${E(s.n+'. '+s.title)}">${E(s.n)}</a>`).join('')+'</div>';
L+='<div class="lane fr"><span class="lab">פריימים</span>'+W.map(s=>{const k=s.shots.length||1,w=(s.win[1]-s.win[0])/k;return s.shots.map((x,i)=>x.img?`<img alt="" src="${x.img}" style="right:${pc(s.win[0]+i*w)};width:${pc(w)}">`:'').join('')}).join('')+'</div>';
const cs=D.stations.flatMap(s=>s.cues.filter(c=>c.t[0]!=null));
L+='<div class="lane"><span class="lab">קול</span>'+cs.map((c,i)=>`<div class="mk ${c.kind==='שקט'?'q':'s'}" title="${E(c.id+' – '+(c.label||''))}" style="right:${pc(c.t[0])};width:${pc(Math.max(.3,(c.t[1]??c.t[0])-c.t[0]))};top:${(i%3)*9+2}px"></div>`).join('')+'</div>';
const ns=D.stations.flatMap(s=>s.narr.filter(x=>x.t[0]!=null&&!s.text_only));
L+='<div class="lane"><span class="lab">קריינות</span>'+ns.map((x,i)=>`<div class="mk ${x.inside===false?'x':'n'}" title="${E(x.text)}" style="right:${pc(x.t[0])};width:${pc(x.t[1]-x.t[0])};top:${(i%2)*11+6}px"></div>`).join('')+'</div>';
document.getElementById('lanes').innerHTML=L;
let ax='';for(let t=0;t<=T;t+=30)ax+=`<span style="right:${pc(t)}">${t}″</span>`;document.getElementById('axis').innerHTML=ax;
const card=s=>{
 const pill=s.text_only?'<span class="pill t">טקסט בלבד – אין דם</span>':(!s.show?'<span class="pill t">לא מוצגת</span>':(s.issues.length?`<span class="pill w">${s.issues.length} פערים</span>`:'<span class="pill ok">שלמה</span>'));
 const shots=s.shots.map(x=>`<div class="shot"><figure>${x.img?`<img loading="lazy" alt="${E(x.shot)}" src="${x.img}">`:`<div class="ph">${E(x.qa)}</div>`}<figcaption><bdi>${E(x.shot)}</bdi>${x.lens?' · עדשה <bdi>'+E(x.lens)+'</bdi>':''}${x.run?' · ריצה <bdi>'+E(x.run)+'</bdi>':''}<br><span class="${/^עבר/.test(x.qa)?'':'bad'}">QA: ${E(x.qa)}</span></figcaption></figure></div>`).join('');
 const cues=s.cues.map(c=>`<div><bdi>${E(c.id)}</bdi> <span class="tm">${f(c.t[0])}–${f(c.t[1])}</span> · ${E(c.kind||'')}${c.inst?' ('+E(c.inst)+')':''} – ${E(c.label||'')}</div>`).join('')||'<div>—</div>';
 const nar=s.narr.map(x=>`<div class="nar ${x.inside===false?'x':''}">${E(x.text)}<span class="tm">${f(x.t[0])}–${f(x.t[1])}${x.inside===false?' · מחוץ לחלון התחנה':''} · ${E(x.src||'')}</span></div>`).join('')||'<div>—</div>';
 const refs=s.refs.map(r=>`<span class="${r.ok?'':'u'}" title="${r.ok?'הלשון אומתה ממקור פתוח':'לשון לא אומתה'}">${E(r.r)}${r.ok?' ✓':''}</span>`).join('');
 const iss=s.issues.length?'<ul class="iss">'+s.issues.map(i=>`<li class="${i.startsWith('WARN')?'W':''}">${E(i)}</li>`).join('')+'</ul>':'';
 return `<article class="st" id="s${s.n}" data-gap="${s.issues.length?1:0}" data-qa="${s.shots.some(x=>!/^עבר/.test(x.qa))?1:0}">
 <h2><span class="no">${E(s.n)}</span>${E(s.title)}${pill}</h2>
 <div class="tm">${s.win?`חלון ${f(s.win[0])}–${f(s.win[1])} ש' (${f(s.win[1]-s.win[0])})`:'אין חלון בשעון'} · ${E(s.phase||'')}</div>
 <p class="what">${E(s.what||'')}</p>
 ${shots?`<div class="shots">${shots}</div>`:''}
 <div class="sec"><b>קול</b>${cues}</div>
 <div class="sec"><b>קריינות</b>${nar}</div>
 <div class="sec"><b>ערך</b>${s.entry?E((s.entry_title||'')+' ('+s.entry+')'):'—'}</div>
 <div class="sec"><b>מקורות</b><div class="refs">${refs||'—'}</div></div>${iss}</article>`};
const grid=document.getElementById('grid');grid.innerHTML=D.stations.map(card).join('');
const btn=['f-all','f-gap','f-img'].map(id=>document.getElementById(id));
btn.forEach(b=>b.addEventListener('click',()=>{btn.forEach(x=>x.setAttribute('aria-pressed',x===b)); grid.querySelectorAll('.st').forEach(a=>{a.hidden=b.id==='f-gap'?a.dataset.gap!=='1':(b.id==='f-img'?a.dataset.qa!=='1':false)})}));
document.getElementById('foot').textContent=`נוצר ${D.generated} ב-tools/director_board.py · שעון: ${D.clock} · רצף: tamid_continuity ${S.status} (FAIL ${S.fail}, WARN ${S.warn}) · מקור ההכרעות: מסכת תמיד, יומא לג,א (סדר אביי) והרמב"ם הלכות תמידין ומוספין.`;
}
</script>
'''


def write_html(board, p):
    data = json.dumps(board, ensure_ascii=False).replace('</', '<\\/')
    open(p, 'w', encoding='utf-8').write(PAGE.replace('__DATA__', data))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=ROOT)
    ap.add_argument('--frames', default=None, help='תיקיית פריימים (ברירת מחדל work/frames_board)')
    ap.add_argument('--fetch', type=int, default=0, help='למשוך את N ענפי frames/<run> האחרונים')
    ap.add_argument('--timeline', default=None)
    ap.add_argument('--out', default=None)
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    frames = a.frames or os.path.join(root, 'work', 'frames_board')
    if a.fetch:
        print('ריצות:', fetch_frames(root, a.fetch, frames))
    out = a.out or os.path.join(root, 'work', 'out')
    os.makedirs(out, exist_ok=True)
    b = build(root, frames, a.timeline)
    slim = json.loads(json.dumps(b))
    for s in slim['stations']:
        for x in s['shots']:
            x['img'] = bool(x['img'])
    json.dump(slim, open(os.path.join(out, 'director_board.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    p = os.path.join(out, 'director_board.html')
    write_html(b, p)
    s = b['summary']
    print('director_board: %d תחנות, %d/%d שוטים עם פריים, קריינות מחוץ לחלון %s, רצף %s → %s (%.0f KB)' % (
        len(b['stations']), b['frames_found'], b['shots_total'], s['narration_out_of_window'], s['status'], p,
        os.path.getsize(p) / 1024))
    return 0


if __name__ == '__main__':
    sys.exit(main())
