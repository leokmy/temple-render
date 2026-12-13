# בקשה ל-Gemini – הפקות חוזרות בשיטת "מן הרינדור" – סבב תחנה 5 (12.12.2026)

> **כלל מחייב – כיסוי ראש (החלטת מיכאל, 13.12.2026; עודכן בסבב תחנה 9):** "כולם על כיסויי ראש כיפות וכדו'". אין להפיק ואין להעביר תמונה שיש בה דמות גלוית ראש. כהנים – מצנפת פשתן לבנה; לויים וישראלים – כיסוי ראש פשוט של בד המכסה את כל הקרקפת. השורה נוספה לפסקת "Rules that must hold" בכל נוסח שבקובץ הזה; מי שמדביק נוסח ישן ממקום אחר – יוסיף אותה בסופו:
>
> `Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.`

הוכן על ידי סוכן ה (במאי התמונות), T-1230. ממשיך את data/gemini_request_12-12_station4.md (R04–R15 נשארים שם ותקפים); כאן רק **ההפקות החוזרות** שביקש הבודק ההלכתי בתחנה 4 (data/checker_station4.md), בנוסח מתוקן לפי מה שנראה בתוצרי הלילה (data/gpt_keyframes_review.md, "סבב תחנה 5"). בדרייב 01: 10wdwmhrkc4kAc25CRYR9eMQ6rmwkfHVS1gGpQRY95K0 (שם הנוסח כתוב בחלקים – חלק משותף, שורת אור ופסקת שוט; כאן כל נוסח מלא).

## מה השתנה בנוסח לעומת תחנה 4

1. **סעיף איסורים אחד, אחיד ומפורש** ("DO NOT ADD...") בכל נוסח: קורות ותקרות עץ, עמודים, כרכובים, רהיטים (כיסא, שרפרף), זקנים, סרח מצנפת, מסמרות, עננים, זהב על נחושת.
2. **"המשטח הבז' החלק של חזית האולם הוא ציפוי זהב"** – נכתב במפורש. ברינדור החזית נראית בז' חלק, ובשלוש תמונות מהלילה (R03b, V75_kevesh_yachas_b, _c) המחולל עשה אותה אבן גיר או שיש – בניגוד לכלל "ציפוי הזהב נשאר".
3. **"חי, עוצמתי, אולטרה-פוטוריאלי" (בקשת מיכאל, 12.12) – רק מחומר, אור וצבע**, ובמפורש בלי לקרב מצלמה ובלי להגדיל מזבח, אש או דמויות. מטקסט בלבד הבקשה הזאת שברה את קנה המידה (K68b_vivid) – לכן K68b ו-K65b **רק מן הרינדור**.
4. האבנט: "כמו ברינדור – אותו מקום, אותו רוחב, אותם צבעים"; מי שאין לו מצנפת או אבנט ברינדור – אינו מקבל.

## איך מפיקים

1. מצרפים ל-Gemini את **רינדור המקור הנקוב** (בלי כותרת ובלי כתובית) ומדביקים את הנוסח כולו.
2. שומרים בשם הנקוב, **לדרייב 04 בלבד – לא למאגר** (המאגר ציבורי).
3. מריצים `python3 -I tools/render_vs_gen_check.py --render <הרינדור> --gen <התוצאה>` – FAIL = לא להציג כ"נאמנה למודל". אחר כך בדיקת עין לפי הרשימה שבסוף, ואחר כך הבודק ההלכתי.
4. אם Gemini מסרב ("I'm having a hard time...") – להדביק את **הנוסח הקצר** שבסוף המסמך עם אותו רינדור. אם הזיז או הוסיף – להפיק שוב ולהוסיף בראש: "You changed the geometry / added objects. Repaint again and change nothing except surface, light and atmosphere."
5. ל-Veo (וידאו מן התמונה): מצלמה קבועה בלבד ("locked-off static camera, no tilt, no push-in"), ולא להזכיר אש כשאין אש בתמונה – אחרת Veo ממציא רקע או אש (לקח הלילה).

## טבלת ההפקות

| # | שם הקובץ לתוצאה | רינדור המקור להעלאה | קיים בתחנה? |
|---|---|---|---|
| R01b | GEMINI_R01b_ulam.png | K_ulam | כן (960x540); עדיף חדש ב-v78 |
| R02b | GEMINI_R02b_mizbeach_kevesh.png | V75_kevesh_yachas_a | כן |
| R16b | GEMINI_R16b_mizbeach_milmaala.png | V75_kevesh_yachas_b (נוסח R02b) | כן |
| R03c | GEMINI_R03c_azara_ashan.png | V78_azara_ashan_wide_b | כן |
| K69b | GEMINI_K69b_kriat_shema.png | T221_17_kriat_shema_a ב-v78 | **לא – T-1252** |
| K68b-R | GEMINI_K68bR_amud_heashan.png | V78_azara_ashan_wide_a (או K68b_axis חדש – T-1252) | כן (wide_a) |
| K65b-R | GEMINI_K65bR_arba_delatot.png | K65b_arba_delatot חדש | **לא – T-1252** |

## סעיף האיסורים האחיד (מופיע מילה במילה בכל נוסח)

```
DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.
```

---
## 1. R01b – חזית האולם ופתח ההיכל (הפקה חוזרת של R01)

- **שם הקובץ לתוצאה:** `GEMINI_R01b_ulam.png`
- **רינדור המקור להעלאה:** K_ulam (shots/trailer_keyframes.json). בתחנה: `work/out/station_test2/K_ulam.jpg` (960x540 – זה הרינדור שממנו הופק R01; render_vs_gen_check PASS). עדיף רינדור חדש במודל v78, 1920x1080, מהחווה (בקשה לסוכן א – T-1252).
- **מה תוקן ולמה:** בודק תחנה 4: בפתח ההיכל חפץ דמוי כיסא, ובפתח האולם שרפרף עץ. ברינדור עצמו יש שם שני גופים קטנים (שלחן באולם, וגוף קטן בעומק ההיכל) – המחולל פירש אותם כרהיט.
- **תיקון תחנה 6 (T-1269, הערת הבודק ההלכתי):** הגוף שבעומק ההיכל נקרא בנוסח בשמו – "the small golden incense altar" – במקום "golden block", כדי שהמחולל לא יפרשו כרהיט. מקור: רמב"ם בית הבחירה ג,יז. בדרייב: הפסקה המתוקנת מופיעה במסמך תחנה 6 (המסמך הקודם בדרייב לא שונה).
- **מקור:** רמב"ם בית הבחירה ג,יז (בהיכל – שלחן, מנורה ומזבח הקטורת בלבד); ז,ו (אין ישיבה בעזרה); שקלים ו,ד ושני השולחנות שבאולם (M175); פתח האולם 40 על 20 – מידות ג,ז (M043, M132); גפן הזהב והאמלתראות – מידות ג,ח; פתח ההיכל 20 על 10 – מידות ד,א (M130, M131); ציפוי הזהב בחזית – כלל נעול של הפרויקט.

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, deep polished gold with strong warm highlights, a deep clear blue sky, low golden morning sunlight from the east with long soft shadows, saturated rich colours, crisp fine detail, high dynamic range.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: The small object standing on the porch floor beside the Sanctuary doorway is a small plain TABLE - a solid rectangular table of exactly the size and place it has in the render, of marble or gold as the render shows; it is not a stool and not wooden. There is NO chair anywhere: inside the dark Sanctuary doorway keep only what the render shows: the small object standing deep inside on the centre line is the small golden incense altar - a plain square golden altar, solid down to the floor, deep in shadow, exactly the size and place it has in the render; it is not furniture - no legs, no backrest, no seat, nothing on it and no smoke rising from it. The whole flat facade on both sides of the opening is polished gold plating. The tall opening has no doors. Above the Sanctuary doorway keep the golden vine and the cedar trellis exactly as in the render. Golden light may fall through the opening onto the marble floor. Do not turn any priest toward the camera.

Output aspect ratio 16:9, same framing as the render.
```

## 2. R02b – המזבח והכבש מדרום-מזרח (הפקה חוזרת של R02; אותו נוסח גם ל-R16b)

- **שם הקובץ לתוצאה:** GEMINI_R02b_mizbeach_kevesh.png (ומן V75_kevesh_yachas_b: GEMINI_R16b_mizbeach_milmaala.png)
- **רינדור המקור להעלאה:** V75_kevesh_yachas_a (frames/48569691605). בתחנה: `work/out/v75_station1/V75_kevesh_yachas_a.jpg` (וכן _b, _c).
- **מה תוקן ולמה:** בודק תחנה 4: הכיור נצבע זהב. בסבב 5 נמצא שגם ב-V75_kevesh_yachas_b הכיור זהוב, וב-_b וב-_c חזית האולם נעשתה אבן/שיש במקום זהב.
- **מקור:** כיור נחושת – שמות ל,יח (M102); מקומו בין האולם למזבח משוך לדרום – מידות ג,ו (M101); 12 דדים – יומא לז,א (M092); כבש 32 על 16, חלק – מידות ג,ג; שמות כ,כג (M033, M034); מזבח 32 על 32, קרנות מרובעות, חוט הסקרא – מידות ג,א (M021); שולחנות במערב הכבש – שקלים ו,ד (M147).

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, deep polished gold with strong warm highlights, a deep clear blue sky, low golden morning sunlight from the east with long soft shadows, saturated rich colours, crisp fine detail, high dynamic range.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: The laver (the large basin on its stand, south of the porch steps) is COPPER: warm reddish-brown polished copper with soft highlights - not gold, not brass-yellow. Keep its spouts and stand exactly as in the render. The fire stays exactly where the render shows the glowing logs, the same area - living flames may rise from it, but do not enlarge the fire bed. The two small tables west of the ramp stay simple tables of the same size (one marble, one silver). The rows of people at the east stay exactly as they are, same number, same clothes colours as in the render.

Output aspect ratio 16:9, same framing as the render.
```

## 3. R03c – העזרה ועמוד העשן, מבט מקרוב אל חזית האולם (הפקה חוזרת של R03/R03b)

- **שם הקובץ לתוצאה:** `GEMINI_R03c_azara_ashan.png`
- **רינדור המקור להעלאה:** V78_azara_ashan_wide_b – בתחנה: `outbox/frames_v78_run49018045449/V78_azara_ashan_wide_b.jpg` (חלופה, כמו ב-R03: `outbox/frames_v77_run49012568666/V77_azara_ashan_wide_b.jpg`).
- **מה תוקן ולמה:** R03: נוספה תקרת קורות בפתח האולם וזקן בצדודית. R03b (נוסח R12): התקרה והזקן נעלמו, אבל כל חזית האולם יצאה אבן גיר במקום זהב, וללויים נוספו מצנפות.
- **מקור:** ציפוי הזהב בחזית האולם – כלל נעול; "כל הבית טוח בזהב" – מידות ד,א (M064); גפן הזהב – מידות ג,ח; עמוד העשן – אבות ה,ה; בגדי כהונה – רמב"ם כלי המקדש ח,א (M109); האבנט – ח,יט (M076); חוט הסקרא – מידות ג,א.

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, deep polished gold with strong warm highlights, a deep clear blue sky, low golden morning sunlight from the east with long soft shadows, saturated rich colours, crisp fine detail, high dynamic range.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: The entire tall flat wall around the opening is the gold-plated porch facade: smooth polished gold sheets from edge to edge - NOT limestone, NOT masonry blocks. Inside the opening keep the marble wall, the cedar trellis and the golden vine exactly as in the render - do NOT add a timber ceiling or beams there. One straight, narrow, vertical column of pale smoke rises exactly where the render shows smoke - a pillar, not a cloud. The priest standing on the altar keeps his pose; his face is a soft featureless shape - no beard. Men who have no turban in the render get no turban; men who have no sash get no sash. Keep the sky clear.

Output aspect ratio 16:9, same framing as the render.
```

## 4. K69b – לשכת הגזית – קריאת שמע (מן הרינדור בלבד)

- **שם הקובץ לתוצאה:** `GEMINI_K69b_kriat_shema.png`
- **רינדור המקור להעלאה:** **אין עדיין רינדור במודל הנוכחי.** דרוש: T221_17_kriat_shema_a (shots/t221_seq_v39.json; חלופה: AP17_kriat_shema ב-shots/avoda_path.json) במודל v78, 1920x1080, מהחווה – בקשה לסוכן א (T-1252).
- **מה תוקן ולמה:** בודק תחנה 4: K69 מטקסט – אבנטים בצבע אחד, סרח בד ארוך מן המצנפת, ידיים מורמות אצל שניים-שלושה, בניין עמודים מבעד לפתח.
- **מקור:** תמיד ה,א (ירדו ללשכת הגזית לקרות את שמע); לשכת הגזית – מידות ה,ד; יומא כה,א (M126, M137); אבנט – רמב"ם כלי המקדש ח,א (M109); ח,יט (M076); מצנפת – כלי המקדש ח,ב; עמידה ולא ישיבה – בית הבחירה ז,ו.

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.

Change ONLY surface detail, light and atmosphere: soft morning daylight entering through the doorway exactly as in the render, warm light on the stone, rich deep shadows, real stone texture, saturated rich colours, crisp fine detail, high dynamic range.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: This is a plain hall of large smooth squared limestone blocks. All the priests stand upright and still with BOTH ARMS DOWN at their sides, exactly as in the render - no raised hands, no stretched arms, nobody sits or kneels, nothing in their hands, no scrolls and no books. Every turban is a close wrapped turban with NO tail and no cloth hanging down the back. Each sash stays exactly as the render shows it: one narrow woven band, with the render's colours (white linen ground with blue, purple and crimson) - not a plain purple sash. Through the doorway keep only what the render shows - no columned building, no colonnade.

Output aspect ratio 16:9, same framing as the render.
```

## 5. K68b-R – עמוד העשן – המזבח לפני האולם (K68b, מן הרינדור בלבד)

- **שם הקובץ לתוצאה:** `GEMINI_K68bR_amud_heashan.png`
- **רינדור המקור להעלאה:** V78_azara_ashan_wide_a – בתחנה: `outbox/frames_v78_run49018045449/V78_azara_ashan_wide_a.jpg` (מבט מדרום-מזרח מלמעלה: מזבח, עמוד עשן, חזית האולם; ממנו הופק GEMINI_R12_nesachim – PASS). למבט שבנוסח המקורי (ממזרח, על הציר, גובה עין, כולל הכיור) דרוש רינדור חדש K68b_axis במודל v78 – בקשה לסוכן א (T-1252). אין להפיק עוד את K68b מטקסט. (V78_azara_ashan_wide_c אינו שמיש – תקריב על כותל.)
- **מה תוקן ולמה:** ארבעה ניסיונות מטקסט נכשלו על קנה מידה (המזבח 1/2.4–1/4.7 מגובה האולם), חסר כיור, כרכובים ומגדלונים בלי מקור, כהנים פונים למצלמה בזקן.
- **מקור:** עמוד העשן – אבות ה,ה; בין האולם ולמזבח 22 אמה – מידות ג,ו; ה,א (M038); 12 מעלות (M039) ורצפה ישרה 16 (M144) – רמב"ם בית הבחירה ו,ד; ה,יב; הכיור – מידות ג,ו (M101); שמות ל,יח; מזבח 32 על 32 – מידות ג,א (M021); גובהו 10 – רמב"ם בית הבחירה ב,ה–ו (M030); האולם 100 על 100 – מידות ד,ו–ז (M047).

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, deep polished gold with strong warm highlights, a deep clear blue sky, low golden morning sunlight from the east with long soft shadows, saturated rich colours, crisp fine detail, high dynamic range.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: The altar keeps exactly its size against the porch behind it - do not enlarge it and do not bring it closer. One perfectly straight, narrow, vertical column of pale smoke rises from the altar fire high above the porch roof - it does not bend and does not spread. Living orange flames only where the render shows the fire. The laver stays copper, where it is. The top of the porch stays flat and plain exactly as in the render - no cornice, no battlements, no corner towers on the court walls. The facade is polished gold plating.

Output aspect ratio 16:9, same framing as the render.
```

## 6. K65b-R – ארבע דלתות ההיכל (K65b, מן הרינדור בלבד)

- **שם הקובץ לתוצאה:** `GEMINI_K65bR_arba_delatot.png`
- **רינדור המקור להעלאה:** **אין עדיין רינדור מתאים.** דרוש שוט חדש K65b_arba_delatot במודל v78: מצלמה באולם, פונה מערבה אל פתח ההיכל, שני זוגות הדלתות נראים (החיצון והפנימי) וכהן אחד לקנה מידה – בקשה לסוכן א (T-1252). עד אז אפשר לנסות את `outbox/frames_v78_run49018045449/V78_neger_a.jpg` (הזוג הפנימי מתוך ההיכל) – בשם GEMINI_K65bR_neger.png.
- **מה תוקן ולמה:** שלושה ניסיונות מטקסט נכשלו: זוג דלתות אחד בלבד, וגובה הפתח רק פי 3.1–3.4 מקומת הכהן (צריך 20 אמה מול 3.5 – פי 5.7). המחולל אינו מקטין דמות מול פתח ענק – רק המודל נותן זאת.
- **מקור:** פתח ההיכל 20 על 10, וארבע דלתות – שתיים בפנים ושתיים בחוץ – מידות ד,א (M130, M131, M176); רמב"ם בית הבחירה ד,ז; אין זהב מאחורי הדלתות – מידות ד,א (M064); מנורה – שמות כה,לא–מ; מקומה בדרום – רמב"ם בית הבחירה ג,יז; קומת כהן 3.5 אמות – כלל הפרויקט.

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.

Change ONLY surface detail, light and atmosphere: deep polished gold on the door leaves and on the Sanctuary walls with warm reflections, white marble with fine texture, daylight entering from the east exactly as in the render, rich deep shadows, saturated rich colours, crisp fine detail, high dynamic range. Light only the lamps that are lit in the render.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: The doorway keeps exactly its height and width against the man standing near it - the opening is almost six times the height of a man; do not make the man bigger and do not make the doorway lower. There are FOUR door leaves - an outer pair and an inner pair - keep all four, each at exactly the angle it has in the render; do not merge them into one pair. The bar and the locks on the back of the doors, if the render shows them, stay as they are. Do not add windows to the Sanctuary walls. No smoke rises from the lampstand.

Output aspect ratio 16:9, same framing as the render.
```

---

## נוסח קצר (אם Gemini מסרב לנוסח הארוך)

מדביקים אותו עם אותו רינדור, ומוסיפים בסופו את פסקת "Shot-specific" של השוט.

```
Repaint the attached 3D model render as a vivid, powerful, ultra-photorealistic photograph. Keep exactly the same camera, composition, geometry, proportions and the position and size of every structure, object and figure. Add nothing and remove nothing: no beams, no columns, no cornices, no furniture, no beards, no faces, no clouds. Change no material: gold stays gold, copper stays copper (no gold on copper), marble stays marble; the flat beige porch facade is polished gold plating. Only upgrade materials, light and atmosphere: rich stone texture, deep polished gold, warm low morning sun, deep blue sky, saturated colours, fine detail. The altar ramp is smooth with no steps; priests are barefoot in white linen, turned exactly as in the render, with featureless faces; no blood; exactly seven lamps on round branches; no text. Aspect ratio 16:9. Every figure has a head covering: priests the white linen turban, Levites and Israelites a simple plain cloth cap covering the whole scalp; no bare heads, no visible hair on top of the head.
```

## אפקטים לבנייה במודל (עיקרון ה-VR – לסוכן א)

המודל ב-Blender הוא מקור האמת; מה שמבקשים מן המחולל צריך להיבנות גם במודל, כדי שהתמונה הצבועה, הפריים הנע והסיור ב-VR יתאימו – וכדי שהמחולל לא יצטרך לנחש. חומרים סטנדרטיים (Principled), בלי לחסום ייצוא GLB; לרשום פוליגונים וגודל מרקם. משלים את הטבלה שבמסמך תחנה 4 (T-1214).

| # | אפקט לבנייה במודל | למה (מה עשה המחולל) | מקור |
|---|---|---|---|
| 1 | **חומר זהב אמיתי לחזית האולם** (מתכתי, חספוס משתנה, לוחות רקועים בלי מסמרות) – שלא ייראה בז' חלק ברינדור | ב-R03b, V75_b ו-V75_c החזית נעשתה אבן/שיש; ב-R12 נשארה זהב רק כי הנוסח אמר | כלל נעול; מידות ד,א (M064) |
| 2 | **חומר נחושת לכיור** (אדמדם-חום, שונה בבירור מן הזהב) | ב-R02 וב-V75_b הכיור נצבע זהב; ב-V75_c נשאר נחושת | שמות ל,יח (M102) |
| 3 | **להבות חיות על המערכה** (emission + הבהוב מונפש), בשטח המערכה בלבד | בכל התמונות המחולל הוסיף להבות גבוהות במקום הגזירים הזוהרים | ויקרא ו,ו; תמיד ב,ד–ה |
| 4 | **עמוד עשן** ישר, צר ואנכי, מעל גג האולם, בצפיפות נראית | ב-R12 המחולל עיבה והלבין; ב-R03b נשאר דק ומתפזר | אבות ה,ה |
| 5 | **שני השולחנות שבאולם** – שיש וזהב, בצורת שולחן ברורה (רגליים, לוח) ובחומר ברור | ב-R01 נעשו שרפרף עץ וכיסא | שקלים ו,ד (M175) |
| 6 | **אבנט בשלושה צבעים על כל כהן** ומצנפת כרוכה בלי סרח; ללויים – כיסוי ראש אחיד שהוחלט עליו | ב-R03b רק לשניים אבנט צבעוני, וללויים נוספו מצנפות | רמב"ם כלי המקדש ח,א–ב (M109, M076) |
| 7 | **בד פשתן ועור** לדמויות (קפלים, מרקם אריג) | הדמויות נשארות בובתיות בתקריב (R03, R03b) | כלי המקדש ח,א |
| 8 | **שמים נקיים ועמוקים** (HDRI רציף 360) ואור בוקר נמוך ממזרח | ב-R12 השמים חיוורים; ברינדור V78 יש עננים שהמחולל מחק | תמיד ג,ב |
| 9 | **מרקם אבן לכותלי העזרה ולרצפה** (גזית בכתלים; המזבח והכבש – בלי מרקם גזית) | המחולל מוסיף ריצוף ואבנים כרצונו, כולל על גג בז' חלק (R12) | מידות ג,ד (M032) |
| 10 | **קרני אור נפחיות** בפתח האולם ובפתח ההיכל | מבוקש ב-R01b; אם אינן במודל – המחולל ממקם אותן כרצונו | מידות ג,ז (אסתטי) |

## בדיקה אחרי כל הפקה

(א) render_vs_gen_check – PASS; (ב) אותו מספר דמויות, אותו מקום ואותו כיוון; (ג) אין פנים מזוהות, אין זקן; יחפים; (ד) אין דם ואין אדום חדש מלבד חוט הסקרא והאש; (ה) כבש חלק, קרנות מרובעות; (ו) מנורה 7 נרות בקנים עגולים; (ז) **חזית האולם זהב; הכיור נחושת**; (ח) אין קורות, עמודים, כרכובים, רהיטים, סרח מצנפת או ידיים מורמות שאינם ברינדור; (ט) זמן היום כמו ברינדור; (י) הבודק ההלכתי.

הערה: התמונות אינן נכנסות למאגר הציבורי – לדרייב בלבד (תיקייה 04).
