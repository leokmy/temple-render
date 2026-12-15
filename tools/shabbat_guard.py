#!/usr/bin/env python3
# shabbat_guard.py – "שישה ימים בשבוע" (החלטת מיכאל, 15.12.2026): בשבת התחנה אינה עובדת.
# החלון: מיום שישי שעה לפני השקיעה בירושלים ועד מוצאי שבת, 75 דקות אחרי השקיעה (מרווח בטחון לשני הצדדים).
# השקיעה מחושבת בנוסחת NOAA המקוצרת (דיוק של דקות ספורות – בתוך מרווח הבטחון).
# שימוש: python -I tools/shabbat_guard.py   -> קוד יציאה 1 בשבת (לא עובדים), 0 בחול. גם כמודול: is_shabbat().
import math, datetime

LAT, LON = 31.778, 35.235  # ירושלים


def _israel_now():
    utc = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    # שעון קיץ בישראל: מיום שישי שלפני יום ראשון האחרון של מרץ ועד יום ראשון האחרון של אוקטובר (קירוב מספיק)
    y = utc.year
    def last_sunday(m):
        d = datetime.date(y, m, 31 if m in (3, 10) else 30)
        return d - datetime.timedelta(days=(d.weekday() + 1) % 7)
    dst_start = last_sunday(3) - datetime.timedelta(days=2)
    dst_end = last_sunday(10)
    off = 3 if dst_start <= utc.date() < dst_end else 2
    return utc + datetime.timedelta(hours=off), off


def sunset(date, off):
    n = date.timetuple().tm_yday
    g = 2 * math.pi / 365 * (n - 1)
    eq = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    dec = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g) \
        - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g)
    lat = math.radians(LAT)
    ha = math.degrees(math.acos(math.cos(math.radians(90.833)) / (math.cos(lat) * math.cos(dec)) - math.tan(lat) * math.tan(dec)))
    minutes = 720 - 4 * (LON - ha) - eq + off * 60
    return datetime.datetime.combine(date, datetime.time()) + datetime.timedelta(minutes=minutes)


def is_shabbat():
    now, off = _israel_now()
    wd = now.weekday()  # שני=0 ... שישי=4, שבת=5
    if wd == 4:
        return now >= sunset(now.date(), off) - datetime.timedelta(minutes=60)
    if wd == 5:
        return now < sunset(now.date(), off) + datetime.timedelta(minutes=75)
    return False


if __name__ == '__main__':
    import sys
    s = is_shabbat()
    now, off = _israel_now()
    print('שבת – לא עובדים' if s else 'חול', now.strftime('%Y-%m-%d %H:%M'), 'שקיעה היום', sunset(now.date(), off).strftime('%H:%M'))
    sys.exit(1 if s else 0)
