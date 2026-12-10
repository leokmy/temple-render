#!/usr/bin/env python3
# tour_r44.py – סיור גרסה 44 (סוכן ב, לילה מה, 10.12.2026): T-994 (קול השער הגדול), T-962 (מצב הנרות), 18 ערכים חדשים.
# (1) מאמת את לשון המקורות החדשה של הסיור מול data/texts (verify_quote.norm);
# (2) מפיק את קובץ הקול של הסיור מ-tools/gate_sound.synth (בלי מוזיקה – הסיור עצמו מבליע את המוזיקה שלו ב-Web Audio, באותה מעטפת duck_env);
# (3) כותב data/tour_r44_lashon.json – תיעוד לבודק ההלכתי.
# שימוש: python3 -I tools/tour_r44.py [--audio <out.mp3>]
import os, sys, json, subprocess, tempfile, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, 'tools', name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
vq = _load('verify_quote')

SEF = 'https://www.sefaria.org/'
Q = [
    ('tamid37_shochet', 'לא היה שוחט השוחט עד ששומע קול שער הגדול שנפתח', 'תמיד ג,ז', 'Mishnah_Tamid', 3, 7, SEF + 'Mishnah_Tamid.3.7?lang=he'),
    ('tamid37_nagar', 'העביר את הנגר ואת הפותחות ופתחו', 'תמיד ג,ז', 'Mishnah_Tamid', 3, 7, SEF + 'Mishnah_Tamid.3.7?lang=he'),
    ('tamid38_yericho', 'מיריחו היו שומעין קול שער הגדול שנפתח', 'תמיד ג,ח', 'Mishnah_Tamid', 3, 8, SEF + 'Mishnah_Tamid.3.8?lang=he'),
    ('tamid39_nerot', 'ומצא שני נרות מזרחיים דולקים, מדשן את השאר ומניח את אלו דולקין במקומן', 'תמיד ג,ט', 'Mishnah_Tamid', 3, 9, SEF + 'Mishnah_Tamid.3.9?lang=he'),
]


def check():
    out, bad = [], 0
    for k, q, ref, book, ch, m, url in Q:
        d = json.load(open(os.path.join(ROOT, 'data', 'texts', book + '.json'), encoding='utf-8'))
        src = d['chapters'][str(ch)][m - 1]
        ok = vq.norm(q) in vq.norm(src)
        ok_k = ok or vq.norm(q, True) in vq.norm(src, True)
        st = 'אומת' if ok else ('אומת (כתיב)' if ok_k else 'לא נמצא')
        n = len(q.split())
        if not ok_k or n > 25:
            bad += 1
        out.append({'key': k, 'quote': q, 'ref': ref, 'url': url, 'words': n, 'status': st,
                    'text': 'data/texts/%s.json %d,%d' % (book, ch, m)})
        print(f'{st:12} {ref:10} {n:2} מילים  {q}')
    return out, bad


def audio(out):
    g = _load('gate_sound')
    y, T = g.synth()
    y = (y * 0.89).astype('float32')
    tmp = tempfile.mkdtemp(prefix='gate_r44_'); raw = os.path.join(tmp, 'g.f32'); y.tofile(raw)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(g.SR), '-ac', '2', '-i', raw,
                    '-c:a', 'libmp3lame', '-b:a', '160k', out], check=True)
    print(out, '%.1f ש\'' % (len(y) / g.SR), {k: v for k, v in T.items()})
    return {k: v for k, v in T.items()}


if __name__ == '__main__':
    res, bad = check()
    tl = audio(sys.argv[sys.argv.index('--audio') + 1]) if '--audio' in sys.argv else None
    json.dump({'title': 'סיור גרסה 44 – לשון המקורות', 'tasks': ['T-994', 'T-962'],
               'checked': '10.12.2026 (verify_quote.norm מול data/texts)', 'quotes': res,
               'gate_audio': {'file': 'gate_gadol.mp3 (קובץ של הארטיפקט, לא במאגר)', 'tool': 'tools/gate_sound.py synth()', 'timeline': tl,
                              'duck': 'מוזיקת הסיור (קטע השיר) נבלעת: −15 dB מן הנגר עד ההלם, −26 dB שקט 1.6 ש\' אחרי ההלם, חזרה ב-1.8 ש\' (כמו duck_env)'},
               'model_assumptions': ['הקול עצמו (גובה, חומר, משכים, הד) – עיצוב, סינתזה; הסדר נגר ← פותחות ← דלתות ← הקול – מן המשנה (תמיד ג,ז)',
                                     'מצב הנרות לפי lamps_state של המודל: לפני – שבעה עמומים (אף נר אינו כבה); אחרי חמש – נר 3 ו-4 עמומים (lamps_spec.two, T-718 – הנחת מודל); אחרי שתיים – שבעה מלאים',
                                     'לחיצה ימנית על כל הבית (bayit__) פותחת בסיור את "ההיכל" ולא את "עליית ההיכל" (שינוי במיפוי של ה-bundle של הסיור בלבד; עליית ההיכל – ב"גם בערך")']},
              open(os.path.join(ROOT, 'data', 'tour_r44_lashon.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if bad:
        sys.exit(f'{bad} ציטוטים לא אומתו או ארוכים מ-25 מילים')
