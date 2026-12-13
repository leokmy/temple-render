# -*- coding: utf-8 -*-
"""T-1352 / T-1287 (סוכן ג, תחנה 9): מפת "משנה ← מספרי דיבורים" למפרשי משנה שממוספרים בספריא לפי דיבור בתוך הפרק
(תפארת ישראל – יכין, בועז). פונקציות טהורות בלבד (בלי רשת) – fetch_texts.py קורא להן אחרי api/links; verify_quote.py קורא את המפה."""
import re


def segs_from_ref(ref, title):
    """'Yachin on Mishnah Tamid 3:13:1' ← (3, [13]); טווח '3:13-15' או '3:13:1-15:2' ← (3, [13, 14, 15]); אחרת None."""
    m = re.match(re.escape(title) + r' (\d+):(\d+)(?::\d+)?(?:-(.+))?$', str(ref or ''))
    if not m:
        return None
    ch, a, b = int(m.group(1)), int(m.group(2)), int(m.group(2))
    if m.group(3):
        tail = [int(x) for x in m.group(3).split(':')]
        # "-15" (דיבור) / "-15:2" (דיבור:קטע) / "-3:15:2" (פרק:דיבור:קטע – טווח חוצה פרקים אינו נתמך)
        if len(tail) == 3:
            if tail[0] != ch:
                return None
            b = tail[1]
        elif len(tail) == 2:
            b = tail[0]
        elif ':' in str(ref)[len(title):].split('-')[0][1:].split(':', 1)[1]:
            b = a            # "3:13:1-2" – טווח קטעים בתוך אותו דיבור
        else:
            b = tail[0]
    return ch, list(range(a, max(a, b) + 1))


def mishnah_map_from_links(links_by_mishnah, title, chapter):
    """{משנה: רשימת קישורים (api/links)} של פרק אחד ← {"<משנה>": [מספרי דיבורים]} למפרש ששמו title."""
    out = {}
    for m, links in links_by_mishnah.items():
        idx = set()
        for l in links or []:
            if str(l.get('index_title')) != title:
                continue
            r = segs_from_ref(l.get('ref'), title)
            if r and r[0] == int(chapter):
                idx.update(r[1])
        out[str(m)] = sorted(idx)
    return out


def _full_map(d, ch):
    """מפת הפרק, כשדיבור שאין לו קישור בספריא מצורף למשנה של הדיבור המקושר שלפניו (ואם אין לפניו – לראשונה שיש לה דיבורים)."""
    mm = (d.get('mishnah_map') or {}).get(str(ch))
    if mm is None:
        return None
    n = len(d.get('chapters', {}).get(str(ch)) or [])
    out = {k: list(v) for k, v in mm.items()}
    owner = {}
    for k in sorted(mm, key=int):
        for i in mm[k]:
            owner[i] = k            # דיבור המקושר לשתי משניות – נשאר בשתיהן; "הבעלים" לצורך הצירוף – המאוחרת
    keys = [k for k in sorted(mm, key=int) if mm[k]]
    last = keys[0] if keys else None
    for i in range(1, n + 1):
        if i in owner:
            last = owner[i]
        elif last is not None:
            out[last].append(i)
    return {k: sorted(v) for k, v in out.items()}


def segments_of(d, ch, m):
    """דיבורי המפרש (קובץ d מ-data/texts) השייכים למשנה m בפרק ch; None – אין מפה לפרק (בודקים מול כל הפרק)."""
    mm = _full_map(d, ch)
    if mm is None:
        return None
    v = d.get('chapters', {}).get(str(ch)) or []
    return [v[i - 1] for i in mm.get(str(m), []) if 0 < i <= len(v)]


def other_units(d, ch, m):
    """[(מראה מקום, דיבורים)] של שאר משניות הפרק – לסימון "נמצא במקום אחר"."""
    mm = _full_map(d, ch) or {}
    v = d.get('chapters', {}).get(str(ch)) or []
    return [(f'{ch}.{k}', [v[i - 1] for i in idx if 0 < i <= len(v)]) for k, idx in mm.items() if k != str(m)]
