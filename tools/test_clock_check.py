#!/usr/bin/env python3
# test_clock_check.py – בדיקות יחידה ל"בודק השעון" (tools/clock_check.py). הרצה: python3 -I tools/test_clock_check.py
import os, sys, json, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clock_check as C

LIGHT = {'model': 'test', 'frame_start': 1, 'frame_end': 14400, 'frame_current': 1,
         'sun_keys': [{'frame': 1, 'elev': -5.9, 'east': 0.99, 'north': 0.09, 'energy': 0.0},
                      {'frame': 961, 'elev': 12.2, 'east': 0.97, 'north': -0.1, 'energy': 2.95},
                      {'frame': 6721, 'elev': 18.6, 'east': 0.93, 'north': -0.17, 'energy': 3.88},
                      {'frame': 10801, 'elev': 25.0, 'east': 0.88, 'north': -0.23, 'energy': 4.8},
                      {'frame': 13681, 'elev': 1.9, 'east': -1.0, 'north': 0.01, 'energy': 1.48}],
         'markers': [{'frame': 1, 'name': 'S00'}, {'frame': 961, 'name': 'S01'}, {'frame': 13681, 'name': 'S11_sunset'}]}
STATIONS, TL = C.load_stations()

def chk(sh, titles=None): return C.check_shot(sh, STATIONS, LIGHT, titles)
def rules(r): return {(i[0], i[1]) for i in r['issues']}

class T(unittest.TestCase):
    def test_phase_table(self):
        self.assertEqual(C.phase_of(C.sun_at(1, LIGHT)), 'night')
        self.assertEqual(C.phase_of(C.sun_at(961, LIGHT)), 'dawn')
        self.assertEqual(C.phase_of(C.sun_at(8641, LIGHT)), 'day')
        self.assertEqual(C.phase_of(C.sun_at(13700, LIGHT)), 'sunset')
    def test_effective_frame_order(self):
        self.assertEqual(C.effective_frame({'frame': 5, 'scene_time': 'morning'}, LIGHT)[0], 5)   # frame גובר
        self.assertEqual(C.effective_frame({'scene_time': 'dawn'}, LIGHT)[0], 961)
        self.assertEqual(C.effective_frame({'marker': 'S01', 'at': 0.5}, LIGHT)[0], 961 + int(0.5 * (13681 - 961 - 1)))
        self.assertEqual(C.effective_frame({}, LIGHT)[0], 1)
        self.assertIsNone(C.effective_frame({'marker': 'nope'}, LIGHT)[0])
    def test_mapping(self):
        self.assertEqual(C.map_station({'name': 'TF_05_trumat_hadeshen_a'}, STATIONS)[0], ['trumat_hadeshen'])
        self.assertEqual(C.map_station({'name': 'T266_04_kiyor_b'}, STATIONS)[0], ['kiyor1'])
        self.assertEqual(C.map_station({'name': 'AP14_shechita'}, STATIONS)[0], ['shechita'])
        self.assertEqual(C.map_station({'name': 'T272_kitot_night_a'}, STATIONS)[0], ['kitot'])
        self.assertEqual(C.map_station({'name': 'T266_V38_moked_from_chel_NW'}, STATIONS)[0], [])   # שוט מקום
        self.assertEqual(C.map_station({'name': 'T320_maalot15_v44_plan'}, STATIONS)[0], [])        # חמש עשרה המעלות – לא תחנה 20
        self.assertEqual(C.map_station({'name': 'X', 'station': 'kiyor'}, STATIONS)[0], [])          # מקום ברשם הכיוונים
        self.assertEqual(C.map_station({'name': 'TF_05_trumat_hadeshen_a', 'clock': 'architecture'}, STATIONS)[0], [])
    # C1 – לפני ברקאי
    def test_c1_night_pass(self):
        self.assertEqual(chk({'name': 'TF_05_trumat_hadeshen_a', 'scene_time': 'night'})['verdict'], 'PASS')
    def test_c1_dawn_fail(self):
        r = chk({'name': 'TF_05_trumat_hadeshen_a', 'scene_time': 'dawn'}); self.assertIn(('FAIL', 'C1'), rules(r))
    def test_c1_day_fail(self):
        r = chk({'name': 'AP02_payis1', 'frame': 8641}); self.assertIn(('FAIL', 'C1'), rules(r))
    def test_c1_default_frame_is_night(self):
        self.assertEqual(chk({'name': 'AP01_moked'})['verdict'], 'PASS')
    # C2 – מברקאי
    def test_c2_night_fail(self):
        r = chk({'name': 'TF_14_shechita_a', 'scene_time': 'night'}); self.assertIn(('FAIL', 'C2'), rules(r))
    def test_c2_dawn_and_day_pass(self):
        self.assertEqual(chk({'name': 'TF_10_tlaim_a', 'scene_time': 'dawn'})['verdict'], 'PASS')
        self.assertEqual(chk({'name': 'TF_26_shir_a', 'scene_time': 'morning'})['verdict'], 'PASS')
    def test_interior_info(self):
        r = chk({'name': 'TF_22_ketoret_a', 'frame': 10801, 'exposure': -2.0})
        self.assertEqual(r['verdict'], 'PASS'); self.assertIn(('INFO', 'I'), rules(r))
    # כינוי payis: לילה – פייס א/ב; בוקר – פייס ג/ד אחרי קריאת שמע (תמיד ה,ב)
    def test_payis_alias(self):
        self.assertEqual(chk({'name': 'G', 'station': 'payis', 'scene_time': 'night'})['verdict'], 'PASS')
        r = chk({'name': 'G', 'station': 'payis', 'frame': 8641}); self.assertEqual(r['verdict'], 'PASS'); self.assertEqual(r['at'], 'kriat_shema')
    # C3 – שקיעה
    def test_c3_station_fail(self):
        r = chk({'name': 'TF_24_evarim_mizbeach_a', 'scene_time': 'sunset'}); self.assertIn(('FAIL', 'C3'), rules(r))
    def test_c3_free_warn_and_tag(self):
        self.assertEqual(chk({'name': 'FIRE_x', 'frame': 13700})['verdict'], 'WARN')
        r = chk({'name': 'FIRE_x', 'frame': 13700, 'clock': 'bein_haarbayim'}); self.assertEqual(r['verdict'], 'PASS')
        self.assertEqual(chk({'name': 'FIRE_x', 'frame': 13700, 'clock': 'laila'})['verdict'], 'PASS')
    def test_c3_marker_sunset(self):
        self.assertEqual(chk({'name': 'S11_x', 'marker': 'S11_sunset', 'at': 0.5})['verdict'], 'WARN')
    # C4 – הזריקה
    def test_c4_zrika(self):
        r = chk({'name': 'TF_15_zrika_a', 'scene_time': 'morning'}); self.assertIn(('FAIL', 'C4'), rules(r))
    # C5 – תווית מול פריים
    def test_c5_label_mismatch(self):
        r = chk({'name': 'Q', 'scene_time': 'night', 'frame': 8641}); self.assertIn(('WARN', 'C5'), rules(r))
        r = chk({'name': 'Q', 'scene_time': 'morning', 'frame': 8641}); self.assertNotIn(('WARN', 'C5'), rules(r))
    # C6 – כותרת
    def test_c6_title(self):
        r = chk({'name': 'Q', 'frame': 8641}, ['נטלו את האבוקות ובאו לאור המערכה']); self.assertIn(('WARN', 'C6'), rules(r))
        r = chk({'name': 'Q', 'frame': 1}, ['נטלו את האבוקות']); self.assertNotIn(('WARN', 'C6'), rules(r))
        r = chk({'name': 'Q', 'frame': 8641}, ['פתחו של אולם']); self.assertEqual(r['verdict'], 'FREE')
    def test_real_light_file_matches_render_frames(self):
        L = C.load_light()   # האפייה מן המודל – אותן שעות כמו SCENE_FRAME של render_frames
        for st, ph in [('night', 'night'), ('dawn', 'dawn'), ('morning', 'day'), ('noon', 'day'), ('sunset', 'sunset')]:
            self.assertEqual(C.phase_of(C.sun_at(C.SCENE_FRAME[st], L)), ph, st)
    def test_active_film_clean(self):
        # תסריט הסרט הפעיל (tamid_film_v1) – אפס FAIL
        res, _ = C.run('shots/tamid_film_v1.json', C.load_light(), STATIONS)
        self.assertFalse([r for r in res['shots/tamid_film_v1.json'] if r['verdict'] == 'FAIL'])

class DrawNoRaqm(unittest.TestCase):
    # T-1159: ציור הלוח בלי libraqm (Pillow ב-Windows) – לא קורס, ואינו מעביר direction ל-Pillow
    def test_visual_rtl(self):
        self.assertEqual(C.visual_rtl('אב גד'), 'דג בא')
        self.assertEqual(C.visual_rtl('לילה (תמיד א,ד)'), '(ד,א דימת) הליל')          # סוגריים משתקפים
        self.assertEqual(C.visual_rtl('ציר avoda_timeline 12.5'), '12.5 avoda_timeline ריצ'.replace('avoda_timeline', 'avoda_timeline'))
        self.assertEqual(C.visual_rtl('FAIL 12'), 'FAIL 12')                               # בלי עברית – לא נוגעים
    def test_rtl_text_kwargs(self):
        s, kw = C.rtl_text(False)('אור שחר'); self.assertEqual(kw, {}); self.assertEqual(s, 'רחש רוא')
        s, kw = C.rtl_text(True)('אור שחר'); self.assertEqual(kw, {'direction': 'rtl'}); self.assertEqual(s, 'אור שחר')
    def test_draw_png_without_raqm(self):
        from PIL import Image
        res, _ = C.run('shots/tamid_film_v1.json', C.load_light(), STATIONS)
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, 'timeline.png')
            C.draw_png(res, STATIONS, TL, p, raqm=False)      # המסלול של Windows – חייב לעבוד בכל מערכת
            im = Image.open(p); self.assertEqual(im.size[0], 1800)
            self.assertGreater(len(im.convert('L').getcolors(maxcolors=100000)), 20)   # צויר משהו, לא לוח ריק
            C.draw_png(res, STATIONS, TL, p)                  # המסלול של המערכת הזאת (עם או בלי raqm) – לא קורס
    def test_main_writes_png(self):
        # הריצה המלאה כמו ב-farm_preflight: יציאה 0 כשאין FAIL, והלוח נכתב
        import subprocess
        with tempfile.TemporaryDirectory() as td:
            r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'clock_check.py'),
                                '--shots', 'shots/tamid_film_v1.json', '--out', td], capture_output=True, text=True, encoding='utf-8', errors='replace')
            self.assertEqual(r.returncode, 0, r.stderr[-600:])
            self.assertTrue(os.path.exists(os.path.join(td, 'timeline.png')))

if __name__ == '__main__':
    unittest.main(verbosity=1)
