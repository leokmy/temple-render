#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pano_proj.py – T-1273 (סוכן א, תחנה 7): הטלת נקודה אל תמונת equirectangular (360×180, יחס 2:1) – בלי bpy, כדי שאפשר לבדוק.

render_frames ("pano": true) מרנדר במצלמת PANORAMA/EQUIRECTANGULAR של Cycles: מרכז התמונה הוא כיוון המבט של המצלמה (‎-Z מקומי),
ימין התמונה – ‎+X מקומי, למעלה – ‎+Y מקומי. menorah_probe משתמש בפונקציה הזאת כדי למקם את חלונות שבע הלהבות בפנורמה
(world_to_camera_view של Blender אינו יודע פנורמה).
"""
import math


def pano_size(w, pano_w=None):
    """גודל הפריים לשוט פנורמה: רוחב זוגי, גובה = חצי רוחב (2:1 בדיוק)."""
    pw = int(pano_w or w); pw -= pw % 2
    if pw < 2: raise ValueError('pano width too small: %r' % (pano_w or w))
    return pw, pw // 2


def equirect_uv(v):
    """v – נקודה בקואורדינטות המצלמה (x ימין, y למעלה, ‎-z קדימה). מחזיר (u, t) ב-0..1: u משמאל לימין, t מלמעלה למטה.
    None לנקודה שבמרכז המצלמה."""
    x, y, z = float(v[0]), float(v[1]), float(v[2])
    r = math.sqrt(x * x + y * y + z * z)
    if r < 1e-9: return None
    lon = math.atan2(x, -z)                       # 0 = קדימה, חיובי = ימינה, ±π = מאחור
    lat = math.asin(max(-1.0, min(1.0, y / r)))   # חיובי = למעלה
    return 0.5 + lon / (2 * math.pi), 0.5 - lat / math.pi


def level_dir(loc, target):
    """כיוון מבט מאוזן (בלי הטיה למעלה/למטה) מן המצלמה אל המטרה – כדי שהאופק יהיה ישר בפנורמה."""
    dx, dy = float(target[0]) - float(loc[0]), float(target[1]) - float(loc[1])
    n = math.hypot(dx, dy)
    if n < 1e-9: raise ValueError('pano: target מעל/מתחת למצלמה – אין כיוון מבט אופקי')
    return dx / n, dy / n, 0.0
