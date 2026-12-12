# בקשה ל-Gemini – "מן הרינדור" לפריימי v80 – סבב תחנה 7 (13.12.2026)

הוכן על ידי סוכן ה (במאי התמונות). ממשיך את data/gemini_request_12-12_station4.md (R04–R15), את data/gemini_request_12-12_station5.md (R01b, R02b, R16b, R03c, K69b, K68b-R, K65b-R) ואת data/gemini_request_12-12_station6.md (R18–R22) – כולם תקפים, חוץ מ-R18 שמוחלף כאן ב-R30 (אותה מצלמה, רינדור v80). כאן תשעה נוסחים חדשים, R23–R31, לפריימי מודל v80 מריצת החווה 49029881178 (1280x720, 32 דגימות; `shots/v80_station6.json`). כל אחד-עשר הפריימים נצפו בעין בתחנה 7 ונקראו קובצי ה-qa של החווה; שניים אינם ראויים (בסוף המסמך).

שיטת העבודה: **"מן הרינדור"** – מצרפים את הרינדור המדויק מן המודל ומבקשים מראה מציאותי, חי, עוצמתי וצבעוני, **בלי לשנות מבנה**. בקשת מיכאל (12.12): "הרבה יותר חיות ועוצמתיות וצבעוניות, אולטרה-פוטוריאלי" – בנוסח היא מושגת מחומר, אור וצבע בלבד.

בדרייב 01 (Google Doc, טקסט בלבד): 1dFIci0PBjEVU8r0K1lKxmSQA2z0eEXWP1HRVPveK6Yc – שם הנוסח כתוב בחלקים (חלק משותף, שלוש שורות אור ותשע פסקאות שוט), וטבלת האפקטים בקיצור; כאן כל נוסח מלא.

**הבודק ההלכתי עוד לא בדק את המסמך הזה** (T-1328). מראי המקום נלקחו מהערות השוטים של סוכן א (`shots/v80_station6.json`), מ-data/measures.json ומן המסמכים הקודמים שהבודק אישר; לא נוסף כאן מקור שלא הופיע שם.

## מצב ההפקות עד עכשיו (לפי outbox/gemini_12-12/תוצאות.md, נקרא ב-13.12)

- מאז סבב תחנה 6 **לא הופקה שום תמונה חדשה**: הסבב האוטומטי של 13.12 00:01 נעצר בלי חיבור לכרום, ו-R18–R22 לא הופקו (T-1288 פתוחה).
- שש תמונות "מן הרינדור" מ-12.12 22:50–23:04 (נוסחי תחנה 5) עוד לא נרשמו במאגר – נבדקו עכשיו (שני הכלים + עין) ונרשמו ב-data/gpt_keyframes_review.md, "סבב תחנה 7": **R01b, R03c, K68bR – עוברות בעין עם הערות; R02b, R16b – מעוכבות; R02b_try1 – פסולה (מסגור).**

## לקחים מן הפסילות והעיכובים האחרונים – ומה השתנה בנוסח

| # | מה קרה | באיזו תמונה | התיקון בנוסח של תחנה 7 |
|---|---|---|---|
| 1 | **"כל משטח בז' = זהב"**: רצועת הגג שבקדמת הפריים נצבעה זהב | R02b, R16b | המשפט על המשטחים הבז' צומצם לחזית האולם בלבד, ונוסף "DO NOT GILD anything: only what is already gold in the render is gold" ושגג/מעקה/ראש כותל הם אבן או טיח. ב-v80 החזית כבר זהב ברינדור, ולכן אין עוד צורך להסביר למחולל מה בז' |
| 2 | **שתי המערכות הקטנות נעשו שולחנות אבן** | R16b | "Every pile of logs stays a pile of logs - never a table, a bench or a box" |
| 3 | **להבות גבוהות** במקום הגזירים הזוהרים | R02b, R16b, K68bR (וגם R12) | "Flames stay low - no higher than the glow the render shows"; ובשוט שאין בו אש נראית – "do not add flames" |
| 4 | **פתח כהה קיבל שער-סורג זהב** | R02b | "Every dark opening stays a plain dark opening"; "grilles" נוסף לרשימה |
| 5 | **עצם קטן ורחוק פורש ככלי** (גביע זהב בפתח ההיכל) | K68bR | "Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues", ובכל שוט שהשלחן נראה בו מרחוק: "a table, not a chair, not a ladder" |
| 6 | **המסגור השתנה** (האופק זז מ-27.8% ל-42.2%) | R02b_try1 | "the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt"; ומה שנכשל ב-render_vs_gen_check אינו מוצג |
| 7 | **העננים שברינדור נמחקו** | K68bR, R12 | "keep the clouds the render has" |
| 8 | **עמודים נוספו בשולי הפריים** | R02b | נשאר האיסור; ובפסקת השוט: "columns only where the render shows them" |
| 9 | צל העשן על חזית הזהב נקרא כעמוד עשן שני | (ברינדורי v80 עצמם: K68b_axis, V80_azara_rachav_se) | "the darker streak on the gold wall is only the soft shadow of that smoke - never a second column" |
| 10 | לויים קיבלו מצנפות; ראשים בובתיים | R03b (תחנה 5); K68b_axis, V50_duchan | בשני שוטי הדוכן (R26, R31) האיסור "no hair" הוחלף ב-"no hair on the priests", ונכתב "bare-headed with short dark hair, exactly as the render shows - no turbans, hats, hoods or shawls" – **לבדיקת הבודק** |
| 11 | מה שעבד: R01b, R03c, K68bR – מבנה 100, זהב נשאר זהב, נחושת נשארה נחושת | – | החלק המשותף של תחנה 5–6 נשאר כמעט מילה במילה |

## איך מפיקים

1. מצרפים ל-Gemini את **רינדור המקור הנקוב** (בתחנה: `outbox/frames_v80_run49029881178/`; במאגר: ענף `frames/49029881178`) ומדביקים את הנוסח כולו.
2. שומרים בשם הנקוב, **לדרייב 04 בלבד – לא למאגר** (המאגר ציבורי).
3. מריצים את **שני** הכלים (T-1295): `python3 -I tools/render_vs_gen_check.py --render <הרינדור> --gen <התוצאה>` (מבנה) ו-`python3 -I tools/render_vs_gen_material.py --render <הרינדור> --gen <התוצאה> --regions data/material_regions.json` (חומר; ל-V80_azara_rachav_se ול-K_ulam יש תיבות בקובץ מתחנה 7; לשאר – אין אזורי זהב/נחושת שכדאי למדוד, או שהתיבות עוד לא סומנו – T-1293). FAIL באחד מהם = לא להציג כ"נאמנה למודל".
4. אחר כך בדיקת עין לפי הרשימה שבסוף, ואחריה הבודק ההלכתי.
5. אם Gemini מסרב – הנוסח הקצר שבסוף, עם אותו רינדור ועם פסקת "Shot-specific" של השוט. אם הזיז או הוסיף – להפיק שוב ולהוסיף בראש: "You changed the geometry / added objects. Repaint again and change nothing except surface, light and atmosphere."
6. ל-Veo: מצלמה קבועה בלבד ("locked-off static camera, no tilt, no push-in"); לא להזכיר אש כשאין אש בתמונה.

## טבלת ההפקות

| # | שם הקובץ לתוצאה | רינדור המקור להעלאה | visual_qa (חווה) | הכרעת העין |
|---|---|---|---|---|
| R23 | GEMINI_R23_neger_a.png | V80_neger_a_e1.jpg | עבר (בהירות 120) | ראוי |
| R24 | GEMINI_R24_neger_darom.png | V80_neger_darom.jpg | עבר (129) | ראוי בהסתייגות |
| R25 | GEMINI_R25_arba_delatot.png | K65b_arba_delatot.jpg | עבר (167; 0.39% שרוף) | ראוי – מועמד ראשון |
| R26 | GEMINI_R26_amud_heashan_axis.png | K68b_axis.jpg | עבר (120) | ראוי בהסתייגות (ראשי הדמויות) |
| R27 | GEMINI_R27_shaar_heichal.png | TF_11_shaar_heichal_a.jpg | עבר ב-v80 (131; אזהרה: נרות 3, 4 רחוקים מכדי להימדד) | ראוי בהסתייגות (כהן חתוך ברבע הימני) |
| R28 | GEMINI_R28_heichal_klei.png | TF_22_ketoret_a.jpg | עבר (79; מנורה 7/7 דולקים) | ראוי – מועמד ראשון |
| R29 | GEMINI_R29_ulam_v80.png | K_ulam.jpg | עבר (159; 0.31% חשוך) | ראוי |
| R30 | GEMINI_R30_azara_rachav_se_v80.png | V80_azara_rachav_se.jpg | עבר (129) | ראוי – מועמד ראשון (מחליף את R18) |
| R31 | GEMINI_R31_duchan_leviim.png | V50_duchan_leviim.jpg | עבר (146) | ראוי בהסתייגות (ראשים בובתיים; כלי השיר אינם נראים) |

סדר העדיפות להפקה: **R30, R25, R28** (מועמדים ראשונים), אחריהם R26, R27, R23, R29, ולבסוף R31 ו-R24.

פריימים שלא נכנסו לבקשה: TF_23_birkat_kohanim_a (נכשל ב-visual_qa) ו-T221_17_kriat_shema_a (אין בו נושא) – הנימוקים בסעיף "פריימים שאינם ראויים".

## סעיף האיסורים האחיד של תחנה 7 (מופיע מילה במילה בכל נוסח; ב-R26 וב-R31 "no hair" מוחלף ב-"no hair on the priests (their turbans hide it)")

```
DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.
```

---
## 1. R23 – הנגר – גב דלתות ההיכל מבפנים, סגורות

- **שם הקובץ לתוצאה:** `GEMINI_R23_neger_a.png`
- **רינדור המקור להעלאה:** `outbox/frames_v80_run49029881178/V80_neger_a_e1.jpg` (מודל v80, 1280x720; visual_qa: עבר (בהירות 120)).
- **מה נראה בעין (תחנה 7):** טוב: שתי הדלתות הפנימיות סגורות, לוחות זהב רקוע עם תפרים, בריח אופקי אחד בארבעה חבקים בגוון נחושת כהה (v80 – כבר לא ורדרד), משני הצדדים שיש לבן בעורקים חיוורים (אחר הדלתות), רצפה מרוצפת. אין אדם. חסרונות: הזהב כתום ופלסטי (bump גלי); שני לוחות ורדרדים קטנים ליד התפר האמצעי – עצם לא מזוהה (T-1277); כתם עורק אחד בולט מימין; אין נושא חי – תמונת חומרים.
- **מקור:** העביר את הנגר ואת הפותחות – תמיד ג,ז; ארבע דלתות להיכל, שתים בפנים ושתים בחוץ – מידות ד,א; רמב"ם בית הבחירה ד,ז (M176); "כל הבית טוח בזהב חוץ מאחר הדלתות" – מידות ד,א (M064). חומר הבריח (נחושת) – מידת מראה של המודל; תמיד ג,ז אינה מפרשת חומר (הבודק, תחנה 6).

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: this is a closed interior with no windows. The only light is what the render shows - the small lamp flames and their warm reflection on the gold, and the patch of sunlight from the doorway where the render has one. Deep polished gold with soft warm highlights, rich deep shadows, real woven cloth, saturated rich colours, crisp fine detail, high dynamic range. No new sunbeams, no new light sources.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders.

Shot-specific: We are inside the Sanctuary at dawn, looking at the inner face of its great double doors, which are closed. The doors are covered with large plates of beaten gold: keep the same plates and the same fine joint lines; softly hammered, deep polished gold with gentle reflections - no reliefs, no carvings, no studs, no handles, no rings, no hinges, no keyholes. Across the doors at mid-height runs ONE long horizontal bolt bar held by four plain brackets: dark reddish-brown copper - not gold, not wood, not iron; same length, same height, same four brackets. The two small square plates near the middle seam stay small plain flat squares in the same place - do not turn them into locks or ornaments. The pale wall on each side of the doors is plain white marble with faint grey veins - this strip of wall is NOT gold-plated; no niches, no windows, no panels on it. Keep the floor exactly as the render shows it. The doors are closed: no sunbeam, no daylight, only soft dim warm light. No people, no lamps, no vessels.

Output aspect ratio 16:9, same framing as the render.
```

---
## 2. R24 – הנגר מדרום – הדלת, אחר הדלתות וכותל הזהב

- **שם הקובץ לתוצאה:** `GEMINI_R24_neger_darom.png`
- **רינדור המקור להעלאה:** `outbox/frames_v80_run49029881178/V80_neger_darom.jpg` (מודל v80, 1280x720; visual_qa: עבר (129)).
- **מה נראה בעין (תחנה 7):** תמונת חומרים בלבד: משמאל קצה הדלת (לוחות זהב) וקצה הבריח עם חבק אחד; באמצע רצועת שיש לבן בעורקים (אחר הדלתות – אינו טוח בזהב); מימין כותל ההיכל בזהב חלק. חסרונות: כ-85% מן הפריים משטחים ריקים, הבריח חתוך – המחולל עלול להמציא עיטורים כדי למלא; עורקי השיש גדולים ונקראים ככתמים. לסרט – לא; ל-Gemini – רק כתמונת המחשה ל"חוץ מאחר הדלתות".
- **מקור:** "כל הבית טוח בזהב חוץ מאחר הדלתות" – מידות ד,א (M064); הנגר – תמיד ג,ז; רמב"ם בית הבחירה ד,ז.

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: this is a closed interior with no windows. The only light is what the render shows - the small lamp flames and their warm reflection on the gold, and the patch of sunlight from the doorway where the render has one. Deep polished gold with soft warm highlights, rich deep shadows, real woven cloth, saturated rich colours, crisp fine detail, high dynamic range. No new sunbeams, no new light sources.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders.

Shot-specific: We are inside the Sanctuary at dawn, close to the corner beside its great doors. At the left is the edge of the closed door: large plates of beaten gold with fine joints, and the end of one horizontal bolt bar in dark reddish-brown copper with one plain bracket - keep it cut by the frame exactly as it is. In the middle is a tall plain strip of white marble with faint grey veins: this is the part of the wall behind the doors, the only part that is NOT gold-plated - keep it plain marble, the same width, with soft small veins; no gold on it, no niche, no relief, no inscription. At the right is the side wall of the Sanctuary: one smooth wall of polished gold plating - no panels, no reliefs, no palm trees, no cherubs, no windows. The three surfaces stay three plain surfaces - do not fill them with ornament. Keep the floor as the render shows it. No sunbeam, no daylight. No people, no lamps, no vessels.

Output aspect ratio 16:9, same framing as the render.
```

---
## 3. R25 – K65b – פתח ההיכל וארבע הדלתות, מן האולם

- **שם הקובץ לתוצאה:** `GEMINI_R25_arba_delatot.png`
- **רינדור המקור להעלאה:** `outbox/frames_v80_run49029881178/K65b_arba_delatot.jpg` (מודל v80, 1280x720; visual_qa: עבר (167; 0.39% שרוף)).
- **מה נראה בעין (תחנה 7):** טוב מאוד: הפתח במידתו (10 על 20) בכותל שיש לבן; שני הזוגות נקראים – החיצונות פתוחות לתוך עובי הכותל ומכסות אותו בזהב, הפנימיות בפתיחתן לתוך הבית; בעומק הפרוכת וכתם שמש לרגליה, מזבח הזהב וקצה השלחן; שולחן שיש משמאל לפתח ושולחן זהב מימין; אין דמות (M077). חסרונות: השיש שרוף מעט באזור המואר; גפן הזהב חתוכה בקצה העליון (רק קצה אחד נראה); עורקי השיש גדולים; הפרוכת פסים ורודים-סגולים בלי אריג; אין דבר לקנה מידה (T-1275 – דורש את מיכאל).
- **מקור:** פתחו של היכל גבהו עשרים ורחבו עשר, וארבע דלתות היו לו – מידות ד,א (M130, M131, M176); רמב"ם בית הבחירה ד,ז (החיצונות נפתחות לתוך הפתח לכסות עביו של כותל, הפנימיות לתוך הבית); שני שולחנות באולם על פתח הבית, אחד של שיש ואחד של זהב – שקלים ו,ד (M175); גפן של זהב על פתחו של היכל – מידות ג,ח; הפרוכת – שמות כו,לא; שקלים ח,ה (בלי כרובים עד הכרעת מיכאל, T-1229); אין דמות באולם – כלל נעול M077.

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: brilliant white marble with fine grey veins, deep polished gold with strong warm highlights, real woven cloth, low golden morning sunlight from the east falling exactly where the render has it, with the same shadow edges; saturated rich colours, crisp fine detail, high dynamic range. Do not burn the marble to pure white - keep its veins and joints visible.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders.

Shot-specific: We stand on the porch floor and look up at the great doorway of the Sanctuary. The huge wall around it is white marble in large plain courses with grey veins - it is NOT gold; keep it plain, no reliefs, no pilasters, no frame mouldings around the doorway. The doorway is one tall plain rectangle, twice as high as it is wide - keep exactly this proportion and size. It has FOUR door leaves, all plain plates of beaten gold with fine joint lines: the OUTER pair is swung fully open and lies flat against the thickness of the wall, so that the two sides of the passage are gold; the INNER pair stands further in, partly open into the hall. Keep all four leaves exactly where the render has them - do not close them, do not remove a pair, do not add studs, handles, rings, carvings or coloured panels. The flat underside of the lintel above stays plain marble as in the render. Deep inside hangs the great woven curtain: one woven cloth in blue, purple and crimson with soft vertical folds, closed, no pictures, no figures, no fringe; the patch of sunlight at its foot stays where it is. The small objects standing at the foot of the curtain keep their simple shapes: on the centre line the small golden incense altar - a plain square golden block; at the right the edge of the golden showbread table - it is a table, not a chair, not a ladder, not a throne. On the porch floor stand two small plain four-legged tables, one on each side of the doorway: the left one white marble, the right one gold - same size and place, nothing on them. At the very top edge keep the hanging tip of the golden vine. There are NO people in this shot - do not add a figure for scale.

Output aspect ratio 16:9, same framing as the render.
```

---
## 4. R26 – K68b – עמוד העשן על הציר, מגובה עין בעזרת ישראל, בשעת השיר

- **שם הקובץ לתוצאה:** `GEMINI_R26_amud_heashan_axis.png`
- **רינדור המקור להעלאה:** `outbox/frames_v80_run49029881178/K68b_axis.jpg` (מודל v80, 1280x720; visual_qa: עבר (120)).
- **מה נראה בעין (תחנה 7):** חזק: חזית האולם זהב חלק ממלאת את הרקע, פתח האולם וחמש האמלתראות, עמוד העשן ישר ועולה מעל הגג, המזבח לבן עם חוט הסקרא וקרן מרובעת, כהן על ראש המזבח בצד דרום-מערב (מקום הניסוך), שורת הלויים על הדוכן מגבם ובתוכם שני כהנים במצנפת ואבנט (התוקעים שאצל בן ארזא), שלושה ישראלים בחזית מגבם. חסרונות: **ראשי הלויים והישראלים בובתיים – שיער מצויר על ראש חלק**; על החזית שני פסים כהים (העשן וצלו) ונקראים כשני עמודי עשן; העשן כהה; אין להבה; הכבש, הכיור ומעלות האולם אינם נראים מכאן (כך הגאומטריה – הערת סוכן א, T-1276).
- **מקור:** עמוד העשן – אבות ה,ה; הלויים על הדוכן ובשעת הניסוך – תמיד ז,ג; רמב"ם תמידין ומוספין ו,ו–ז; מידות ב,ו; שני כהנים בחצוצרות אצל בן ארזא – תמיד ז,ג; המזבח, הקרנות וחוט הסקרא – מידות ג,א (M021); פתח האולם וחמש האמלתראות – מידות ג,ז (M043, M132); האולם מאה על מאה – מידות ד,ו–ז (M047); ציפוי הזהב בחזית – כלל נעול של הפרויקט; כיסוי ראש ללויים – לא הוכרע בפרויקט (אפקט 6 של תחנה 5), ולכן הנוסח שומר על הרינדור.

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair on the priests (their turbans hide it), no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, deep polished gold with strong warm highlights, a deep clear blue sky, low golden morning sunlight from the east with long soft shadows exactly where the render has them, saturated rich colours, crisp fine detail, high dynamic range. Flames stay low - no higher than the glow the render shows.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders.

Shot-specific: Eye-level view from the east, exactly on the central axis, during the morning song. EVERY person in this picture is seen from BEHIND - nobody turns, no face and no profile is visible. In the foreground three men stand with their backs to us in plain earth-coloured garments - keep them. On the platform in front of them stands one straight row of Levites in long plain white robes, seen from behind, shoulder to shoulder - keep the same number, the same spacing and the same heights. The Levites and the men in front are bare-headed with short dark hair, exactly as the render shows - do not give them turbans, hats, hoods or shawls. Exactly TWO men in the row wear close white turbans and a coloured woven sash: they are priests - keep exactly two, in the same places, and do not give a sash or a turban to anyone else. The wooden frame held at the left end of the row stays a simple wooden harp. Behind the row rises the great altar: whitewashed white, with the thin painted red line and a plain square horn at its corner; one small priest stands on its top at the left - keep him small, in the same place. Behind everything stands the porch: one enormous smooth facade of polished gold plating from edge to edge, with its tall plain opening and the five stacked beams above the opening exactly as in the render - no columns, no cornice, no pediment, no windows. ONE straight, narrow, vertical column of pale grey smoke rises from the altar behind the people to above the porch roof - a pillar, not a cloud; it does not bend or spread. The second, fainter dark streak on the gold wall beside it is only the SHADOW of that smoke on the wall: paint it as a soft faint shadow - never as a second column of smoke and never as a stain. No fire is visible from here - do not add flames. Keep the sky, its thin clouds and the low walls at both sides exactly as they are.

Output aspect ratio 16:9, same framing as the render.
```

---
## 5. R27 – TF_11 – שער ההיכל פתוח: מן האולם אל המנורה, מזבח הזהב, השלחן והפרוכת

- **שם הקובץ לתוצאה:** `GEMINI_R27_shaar_heichal.png`
- **רינדור המקור להעלאה:** `outbox/frames_v80_run49029881178/TF_11_shaar_heichal_a.jpg` (מודל v80, 1280x720; visual_qa: עבר ב-v80 (131; אזהרה: נרות 3, 4 רחוקים מכדי להימדד)).
- **מה נראה בעין (תחנה 7):** קומפוזיציה טובה: רצפת האולם שיש מבריק, שולחן השיש משמאל, פתח ההיכל, ובעומק – המנורה בדרום (שמאל; קנים עגולים, 7 נרות, מצב found2 – השלהבות אינן נראות מן המרחק), מזבח הזהב באמצע, שלחן לחם הפנים בצפון (ימין) וכתם שמש על הפרוכת. חסרונות: כהן חתוך ממלא את רבע הפריים הימני, והאבנט שלו פסים אלכסוניים בצבעי פסטל – מצויר ולא ארוג; השלחן מרחוק נקרא כסולם או ככיסא; צללי אנשים על הרצפה בלי האנשים; **דמות באולם מול הכלל הנעול M077 – השוט עבר shot_audit של סוכן א, אבל לבדיקת הבודק** (T-1275).
- **מקור:** פתיחת שער ההיכל – תמיד ג,ז; המנורה בדרום, השלחן בצפון, מזבח הזהב ביניהם – רמב"ם בית הבחירה א,ז; ג,יז; שמות כו,לה; שני נרות שנמצאו דולקים – תמיד ג,ט; ו,א; רמב"ם תמידין ומוספין ג,יב; שבעת נרותיה מעכבין – רמב"ם בית הבחירה ג,ז; קנים עגולים – כלל נעול של הפרויקט; שולחן השיש שבאולם – שקלים ו,ד (M175); הפרוכת – שמות כו,לא; האבנט – רמב"ם כלי המקדש ח,א (M109).

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: brilliant white marble with fine grey veins, deep polished gold with strong warm highlights, real woven cloth, low golden morning sunlight from the east falling exactly where the render has it, with the same shadow edges; saturated rich colours, crisp fine detail, high dynamic range. Do not burn the marble to pure white - keep its veins and joints visible.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders.

Shot-specific: A low view across the polished white marble floor of the porch toward the open doorway of the Sanctuary. At the right edge stands one priest, cut off by the frame, seen from behind and from the side: keep him cut exactly as he is - no head, no face and no hands enter the picture; his robe is plain white linen with real folds; his sash is one woven band in blue, purple, crimson and white - same place, same width - painted as real woven cloth, not as printed stripes. The wall around the doorway is white marble with grey veins; the sides of the doorway are gold plates. At the left on the porch floor stands a small plain white marble table with four legs - nothing on it. Inside, the whole back is the great woven curtain in blue, purple and crimson with soft vertical folds - closed, no pictures, no figures; the bright patch of sunlight on it stays where it is. In front of the curtain keep three small things, each in its place and size: at the LEFT the golden lampstand - seven lamps on round curved branches; do not light more flames than the render shows; in the CENTRE the small golden incense altar - a plain square golden block, nothing on it, no smoke; at the RIGHT the golden showbread table with its upright side frames and rods - it is a table carrying stacked loaves, not a chair, not a ladder, not a throne. The soft shadows lying on the marble floor stay as shadows - do not add the people who cast them. Do not add any person.

Output aspect ratio 16:9, same framing as the render.
```

---
## 6. R28 – TF_22 – ההיכל ממזרח: המנורה, מזבח הזהב, השלחן והפרוכת

- **שם הקובץ לתוצאה:** `GEMINI_R28_heichal_klei.png`
- **רינדור המקור להעלאה:** `outbox/frames_v80_run49029881178/TF_22_ketoret_a.jpg` (מודל v80, 1280x720; visual_qa: עבר (79; מנורה 7/7 דולקים)).
- **מה נראה בעין (תחנה 7):** טוב מאוד: מבט חזיתי מערבה – המנורה בדרום (שמאל) על אבן שלוש המעלות, שבעה נרות דולקים על קנים עגולים; מזבח הזהב באמצע, משוך כלפי חוץ; שלחן לחם הפנים בצפון (ימין) עם הסניפים והקנים; הפרוכת ממלאת את המערב; כתם שמש מן הפתח על הרצפה מימין; אין אדם. חסרונות: השוט נקרא "קטורת" אבל אין בו כהן, מחתה או עשן – הוא שוט מיקום של כלי ההיכל, ולכן שם היעד כך; הפרוכת – רעש ורוד-סגול בלי אריג; הרצפה אבן חומה מרוצפת (T-1304 – פתוח); השלחן נקרא כמסגרת כיסאות; כהה (79).
- **מקור:** השלחן בצפון, המנורה בדרום, מזבח הזהב ביניהם משוך כלפי חוץ – רמב"ם בית הבחירה א,ז; ג,יז; שמות כו,לה; אבן לפני המנורה ובה שלוש מעלות – תמיד ג,ט; שבעת נרותיה מעכבין – רמב"ם בית הבחירה ג,ז; קנים עגולים – כלל נעול של הפרויקט; לחם הפנים, סניפין וקנים – ויקרא כד,ה–ו; מנחות יא,ו; הפרוכת – שמות כו,לא; שקלים ח,ה (T-1229); כל הבית טוח בזהב – מידות ד,א (M064); רצפת ההיכל – T-1304.

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: this is a closed interior with no windows. The only light is what the render shows - the small lamp flames and their warm reflection on the gold, and the patch of sunlight from the doorway where the render has one. Deep polished gold with soft warm highlights, rich deep shadows, real woven cloth, saturated rich colours, crisp fine detail, high dynamic range. No new sunbeams, no new light sources.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders.

Shot-specific: This is the inside of the Sanctuary, seen straight toward its back. The whole back is the great woven curtain: one hanging woven cloth with soft vertical folds, in the render's blue, purple and crimson weave, closed, covering the full width exactly as in the render - no embroidery, no pictures, no figures, no eagles, no cherubs, no fringe, no rod, no rings; it is not drawn aside. The walls at both sides are smooth polished gold plating - no windows, no reliefs, no carvings, no panels, no beams; do not show a ceiling. At the LEFT stands the golden lampstand on a small plain stone block of three steps: ONE central shaft and SIX round curved branches, three on each side, SEVEN lamps in one row with seven small steady flames - no eighth lamp, no extra branch, no ornaments added. In the CENTRE stands the small golden incense altar: a plain upright square golden altar with small corner horns, solid to the floor, nothing on it and NO smoke rising from it. At the RIGHT stands the golden showbread table: keep its legs, its tall upright side frames, its rods and the stacked loaves exactly as in the render - it is one table, not chairs, not a ladder, not a shelf; the loaves are plain baked wheat bread, light golden-brown; no cloth, no bowls, no cups, no jugs. One patch of morning sunlight from the open doorway behind the camera lies on the floor at the right, exactly where the render has it, with the same straight edges. Keep the floor exactly as the render shows it. There are no people in this shot - add none.

Output aspect ratio 16:9, same framing as the render.
```

---
## 7. R29 – K_ulam במודל v80 – חזית האולם ופתחו (הפקה חוזרת של R01b מרינדור v80)

- **שם הקובץ לתוצאה:** `GEMINI_R29_ulam_v80.png`
- **רינדור המקור להעלאה:** `outbox/frames_v80_run49029881178/K_ulam.jpg` (מודל v80, 1280x720; visual_qa: עבר (159; 0.31% חשוך)).
- **מה נראה בעין (תחנה 7):** אותה מצלמה כ-R01b, ועכשיו החזית נקראת כזהב גם ברינדור (לוחות עם תפרים עדינים – T-1270): פתח האולם, כותל השיש, הכלונסות וגפן הזהב מעל פתח ההיכל, שולחן קטן באולם, ובעומק ההיכל רצועת פרוכת וכלי זהב קטן אחד (לא זוהה בוודאות מן הפריים); חמישה כהנים זעירים על המעלות; גזירי עצים בתחתית ימין. חסרונות: הצד השמאלי של החזית בהיר ושטוף (כמעט בז'); אחד הכהנים שעל המעלות פונה למצלמה (זעיר, בלי פנים); R01b מרינדור v77 כבר עוברת – ההפקה הזאת נדרשת רק אם רוצים התאמה מלאה למודל v80.
- **מקור:** פתח האולם ארבעים על עשרים – מידות ג,ז (M043, M132); גפן של זהב על פתחו של היכל, מודלה על גבי כלונסות – מידות ג,ח; שתים עשרה מעלות – מידות ג,ו (M039); שני השולחנות שבאולם – שקלים ו,ד (M175); בהיכל שלחן, מנורה ומזבח הקטורת – רמב"ם בית הבחירה ג,יז; ציפוי הזהב בחזית – כלל נעול של הפרויקט.

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, deep polished gold with strong warm highlights, a deep clear blue sky, low golden morning sunlight from the east with long soft shadows exactly where the render has them, saturated rich colours, crisp fine detail, high dynamic range. Flames stay low - no higher than the glow the render shows.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders.

Shot-specific: The whole flat facade on both sides of the tall opening is polished gold plating with the render's fine straight joint lines - the left part, which looks pale in the render, is the SAME gold as the right part. The tall opening has no doors and no ceiling beams: inside it keep the white marble walls exactly as they are. Above the Sanctuary doorway keep the cedar trellis and the golden vine exactly as in the render. The small object standing on the porch floor beside the Sanctuary doorway is a small plain four-legged TABLE of exactly the size and place it has in the render - not a stool, not a chair. Deep inside the dark doorway keep only what the render shows: a strip of the woven curtain and one small golden vessel of the Sanctuary standing on the floor - keep it the small simple golden shape it has in the render, not a chair, not a throne, not a cup. The priests on the steps stay tiny, in the same places and poses; none of them gets a face. The logs at the lower right stay a plain pile of logs with no fire. The marble block and the dark opening at the lower right stay as they are. At the right edge keep the plain wall and the sky exactly as in the render.

Output aspect ratio 16:9, same framing as the render.
```

---
## 8. R30 – V80 – העזרה מדרום-מזרח: הכבש, המזבח, עמוד העשן וחזית האולם (מחליף את R18)

- **שם הקובץ לתוצאה:** `GEMINI_R30_azara_rachav_se_v80.png`
- **רינדור המקור להעלאה:** `outbox/frames_v80_run49029881178/V80_azara_rachav_se.jpg` (מודל v80, 1280x720; visual_qa: עבר (129)).
- **מה נראה בעין (תחנה 7):** אותה מצלמה כ-V79, ועכשיו תפרי הזהב רשת ישרה ועדינה – החזית נקראת כציפוי ולא כנדבכים: חמש האמלתראות, גפן הזהב בפנים, כבש חלק בחזית, מזבח לבן עם חוט הסקרא וקרן מרובעת, אש נמוכה, עמוד עשן ישר, כיור נחושת בתחתית שמאל, שערי העזרה ועמודי הלשכות מימין, שורות העומדים בתחתית ימין. חסרונות: התפרים האנכיים נקראים מעט כלוחות עץ ארוכים; העשן כהה; צל העשן על החזית – פס כהה שני; הפתח הכהה שבתחתית שמאל אינו מזוהה לצופה. **אם R18 עוד לא הופקה – להפיק את זו במקומה.**
- **מקור:** כמו R18: מידות ג,א (M021); ג,ג; שמות כ,כג (M033, M034); מידות ג,ז (M043, M132); ג,ח; ד,ו–ז (M047); שמות ל,יח (M102); מידות ג,ו (M101, M039); אבות ה,ה; רמב"ם כלי המקדש ח,א (M109); ציפוי הזהב בחזית – כלל נעול של הפרויקט (מידות ד,א, M064, מדברת על פנים "הבית").

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, deep polished gold with strong warm highlights, a deep clear blue sky, low golden morning sunlight from the east with long soft shadows exactly where the render has them, saturated rich colours, crisp fine detail, high dynamic range. Flames stay low - no higher than the glow the render shows.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders.

Shot-specific: The huge wall at the left is the gold-plated porch facade: polished gold sheets from edge to edge, with the same fine straight joint lines as the render - gold SHEETS, not wooden planks, not limestone, not masonry. Above the tall opening keep the five stacked beams exactly as in the render, the same alternating light and dark bands - do not turn them into a cornice, a pediment or a carving. Inside the opening keep the white marble wall, the trellis and the golden vine exactly as they are - no timber ceiling, no beams. ONE straight, narrow, vertical column of pale grey smoke rises from the altar fire exactly where the render shows it, to above the porch roof - a pillar, not a cloud; it does not bend or spread. The darker streak on the gold wall is only the soft shadow of that smoke - never a second column. Low living orange flames only inside the wood-pile area the render shows on the altar top - do not enlarge the fire bed and do not raise the flames. The altar is whitewashed white with the thin painted red line; its corner horns stay plain square blocks. The ramp in the foreground is one smooth white inclined plane - no steps, no railing, no carpet. The large basin on its stand at the lower left, at the foot of the porch steps, is the laver: warm reddish-brown polished COPPER - not gold, not brass-yellow. The dark opening under the facade at the lower left stays a plain dark opening. The priest standing on the altar keeps his pose and stays a small figure; his face is a soft featureless shape - no beard. Keep the clouds where the render has them. At the right keep the plain gateways, the court wall and the rows of standing people exactly as they are; columns only where the render shows them.

Output aspect ratio 16:9, same framing as the render.
```

---
## 9. R31 – V50 – הלויים על הדוכן מקרוב, מגבם

- **שם הקובץ לתוצאה:** `GEMINI_R31_duchan_leviim.png`
- **רינדור המקור להעלאה:** `outbox/frames_v80_run49029881178/V50_duchan_leviim.jpg` (מודל v80, 1280x720; visual_qa: עבר (146)).
- **מה נראה בעין (תחנה 7):** תקריב מגב: שורת לויים בחלוקים לבנים על הדוכן, פניהם למערב אל המזבח; בתוכם שני כהנים במצנפת ובאבנט; **כולם יחפים – נראה היטב**; מאחוריהם כותל המזבח וחוט הסקרא, ובפינה חזית הזהב; שני צללי ראשים בתחתית. חסרונות: **ראשים בובתיים עם שיער מצויר**; האבנט פסים אלכסוניים בפסטל; כלי השיר (כינורות, נבלים, צלצל) אינם נראים מגב – השוט אינו מספר "שיר"; ידי כולם שמוטות באותה תנוחה.
- **מקור:** הלויים על הדוכן, בכינורות, בנבלים ובצלצל – ערכין ב,ג–ו; מידות ב,ו; תמיד ז,ג; שני כהנים בחצוצרות – תמיד ז,ג; פניהם למערב – החלטת המודל D30; חוט הסקרא – מידות ג,א (M021); האבנט – רמב"ם כלי המקדש ח,א (M109); כיסוי ראש ללויים – לא הוכרע (אפקט 6 של תחנה 5).

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair on the priests (their turbans hide it), no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, deep polished gold with strong warm highlights, a deep clear blue sky, low golden morning sunlight from the east with long soft shadows exactly where the render has them, saturated rich colours, crisp fine detail, high dynamic range. Flames stay low - no higher than the glow the render shows.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders.

Shot-specific: A close view, from BEHIND, of men standing in two rows on a low stone platform, all facing away from us toward the altar. EVERY person is seen from behind only - nobody turns, no face and no profile. They wear long plain white linen robes with real folds and stand barefoot on the stone - keep every pair of bare feet. The men without turbans are bare-headed with short dark hair, as the render shows - do not give them turbans, hats, hoods or shawls. Exactly TWO men in the front row wear close white turbans and one woven sash each, in blue, purple, crimson and white: they are priests - keep exactly two, in the same places; paint the sash as real woven cloth, same place and width; nobody else gets a sash or a turban. Keep the same number of men, the same spacing and the same poses - arms down; do not add instruments, books, scrolls or raised hands. Behind them is the side of the great altar: whitewashed white rough stone with the thin painted red line - not marble slabs; at the upper right a corner of the polished gold facade. The two head-shaped shadows on the step at the bottom stay as shadows - do not add the people who cast them.

Output aspect ratio 16:9, same framing as the render.
```

---

## פריימים שאינם ראויים כמקור – משימות לסוכן א (T-1326)

| פריים | visual_qa | למה אינו ראוי | מה לתקן | מקור |
|---|---|---|---|---|
| TF_23_birkat_kohanim_a | **נכשל** (נרות 2–7 נראים בפריים ואינם דולקים; lamps_state=7of7) – הבדיקה לא הוקלה | נושא השוט – ברכת כהנים – אינו בפריים: ארבעה כהנים על מעלות האולם **פונים אל המצלמה**, ידיהם אינן נשואות ובידיהם כלים; כ-40% מן הפריים – פינת המזבח מקרוב; המנורה נראית בפתח ההיכל בלי שלהבות. מחולל שיקבל פריים כזה יצייר פנים | כהנים על מעלות האולם בנשיאת כפיים, מצולמים **מגבם או מרחוק** (המצלמה מצד האולם, או רחבה מעזרת ישראל); להוציא את המנורה מן הפריים או לתקן את שלהבותיה; להזיז את פינת המזבח | תמיד ז,ב; רמב"ם תמידין ומוספין ו,ה; בית הבחירה ג,ז |
| T221_17_kriat_shema_a | עבר (120) | אין בו נושא: כותל גזית, דלת חומה סגורה ורצפה – **אין אף אדם** (קריאת שמע בלשכת הגזית), ונראה שהמצלמה מחוץ ללשכה ומכוונת אל הרצפה; קווי המישקים ברצפה זהובים-כתומים ונקראים כפסי זהב | מצלמה בתוך לשכת הגזית; הכהנים עומדים מגבם, בלי ספר (כמו K69 המתוקן); לתקן את צבע המישקים ברצפה | תמיד ה,א |
| V80_neger_darom | עבר (129) | נכנס לבקשה (R24) רק כתמונת חומרים; לסרט – לא: 85% משטחים ריקים, הבריח חתוך | אם רוצים שוט שני של הנגר – מצלמה שמראה את כל הבריח ואת רצועת השיש יחד, ורצוי יד כהן על הבריח | תמיד ג,ז; מידות ד,א |

## החלטת הבמאי ל-T-1276 (K68b – מה נדרש)

K68b_axis נשאר כמות שהוא – **מבט האדם העומד בעזרת ישראל** (גובה עין, על הציר): זה מה שהשוט בא לספר, והכיור ומעלות האולם אינם נראים משם באמת. הכיור, הכבש ומעלות האולם מסופרים בשוט האחות V80_azara_rachav_se (R30). אין צורך במצלמה בגובה 36 אמה. מה שכן נדרש ב-K68b: ראשים שאינם בובתיים, עמוד עשן בהיר יותר, וצל עשן רך יותר על החזית (אפקטים 23, 25).

## אפקטים לבנייה במודל (עיקרון ה-VR – לסוכן א, T-1327)

המודל ב-Blender הוא מקור האמת: מה שהנוסחים מבקשים מן המחולל להשלים, ומה שהמחולל המציא כי המודל לא היה ברור, נרשם כמשימה למודל – כדי שהתמונה הצבועה, הפריים הנע והסיור ב-VR יתאימו. חומרים סטנדרטיים (Principled), בלי לחסום ייצוא GLB; לרשום פוליגונים וגודל מרקם. ממשיך את הטבלאות של תחנה 5 (1–10) ותחנה 6 (11–22). נראה בעין ב-v80: אפקט 1 (זהב בחזית) שופר – התפרים רשת ישרה ועדינה; הבריח בגוון נחושת (T-1239) – **בוצעו**.

| # | אפקט לבנייה במודל | מה מראה שהוא חסר | מקור |
|---|---|---|---|
| 23 | **ראשים לא-בובתיים ללויים ולישראלים**: שיער כרשת או כיסוי ראש שיוחלט עליו (כיום צבע שיער מצויר על ראש חלק); מגב זה מה שהצופה רואה ראשון | K68b_axis, V50_duchan_leviim; בתוצרי הלילה "ראשי לויים נראים ממוחשבים", וב-R03b המחולל הוסיף ללויים מצנפות | כיסוי הראש ללויים – לא הוכרע (אפקט 6); לכהנים – רמב"ם כלי המקדש ח,ב |
| 24 | **אבנט ארוג** – מרקם אריג בארבעת הגוונים במקום פסים אלכסוניים בפסטל; בתקריב הוא הדבר הצבעוני היחיד בפריים | TF_11 (כהן חתוך מקרוב), V50_duchan_leviim | רמב"ם כלי המקדש ח,א (M109); ח,יט (M076) |
| 25 | **צל העשן על חזית הזהב** – כיום פס כהה חד שנקרא כעמוד עשן שני; לרכך (עשן שקוף יותר לצל, או צפיפות נמוכה), ולהבהיר את העמוד עצמו | K68b_axis, V80_azara_rachav_se; הבודק (תחנה 6) נדרש להעיר ש"הפס השני – צל העשן" | אבות ה,ה |
| 26 | **רצועת הגג/המעקה שבקדמת השוטים הגבוהים** – משטח בז' בלי חומר, בגוון הזהה לחזית הישנה; לתת לו חומר אבן או טיח ברור (או להוציאו מן הפריים) | ב-R02b וב-R16b המחולל צבע אותו זהב; ב-R03c הוא ממלא חצי פריים | טכני (ממשיך את אפקט 19) |
| 27 | **המערכות הקטנות** – גזירי עצים נראים בבירור כעצים גם ממרחק ומלמעלה (כיום גושים חומים-כתומים קטנים) | ב-R16b נעשו שני שולחנות אבן | רמב"ם תמידין ומוספין ב,ד; תמיד ב,ד–ה |
| 28 | **הפרוכת** – מרקם אריג של ארבעת המינים במקום רעש ורוד-סגול ופסים | K65b, TF_11, TF_22 | שמות כו,לא; שקלים ח,ה (T-1229 – בלי כרובים עד הכרעת מיכאל) |
| 29 | **שלחן לחם הפנים ממרחק** – הסניפים והקנים נקראים כסולם או כמסגרת כיסאות; לעבות מעט את הלחם ולהבהירו כך שייקרא "שלחן ועליו לחם" | TF_11, TF_22, K_ulam; בעבר המחולל עשה ממנו כיסא (R01), ועכשיו גביע (K68bR) | ויקרא כד,ה–ו; מנחות יא,ו (ממשיך את אפקט 15) |
| 30 | **זהב הדלתות מבפנים** – הגוון כתום והרקיעה גלית ופלסטית; גוון זהב פחות אדום ו-bump עדין יותר, כמו שנעשה בחזית (T-1270) | V80_neger_a_e1, V80_neger_darom | מידות ד,א (M064) – מראה בלבד |
| 31 | **עורקי השיש** – בכותל האולם ואחר הדלתות העורקים גדולים וסגורים ("שלוליות"); להקטין את קנה המידה של המרקם | K65b, TF_11, V80_neger_darom | מידות ד,א – מראה בלבד (ממשיך את T-1240) |
| 32 | **חשיפה בשוטי האולם** – השיש המואר נשרף (0.39%), וגפן הזהב חתוכה בראש K65b; להוריד חשיפה או להטות מעט את המצלמה כך שהגפן תיראה | K65b_arba_delatot | מידות ג,ח |
| 33 | **מישקי הרצפה בלשכת הגזית** – קווים זהובים-כתומים בין האבנים; צבע מישק של טיח | T221_17_kriat_shema_a | טכני |
| 34 | **יד על הבריח** – לשוט הנגר חסר המעשה: כהן (או יד בלבד) המעביר את הנגר; בלעדיו זו תמונת חומרים | V80_neger_a_e1 | תמיד ג,ז – **כפוף ל-M077 (אין דמות בהיכל בבוקר) – דורש הכרעה, T-1275** |

## נוסח קצר (אם Gemini מסרב לנוסח הארוך)

מדביקים אותו עם אותו רינדור, ומוסיפים בסופו את פסקת "Shot-specific" של השוט.

```
Repaint the attached 3D model render as a vivid, powerful, ultra-photorealistic photograph, rich in colour. Keep exactly the same camera, framing, geometry, proportions and the position and size of every structure, object and figure; change only surface realism and light. Add nothing and remove nothing: no beams, no columns, no cornices, no furniture, no statues, no reliefs, no beards, no faces, no extra people, no extra fire. Change no material and gild nothing: gold stays gold, copper stays copper, marble stays marble; only what is gold in the render is gold. Piles of logs stay logs; dark openings stay dark; small distant objects keep their simple shape. Flames stay as low as in the render. The altar ramp is smooth with no steps; priests are barefoot in white linen, turned exactly as in the render, with featureless faces; no blood; the lampstand has exactly seven lamps on round curved branches; no text. Keep the time of day and the clouds of the render. Aspect ratio 16:9.
```

## בדיקה אחרי כל הפקה

(א) render_vs_gen_check – PASS (מבנה); (ב) render_vs_gen_material – בלי FAIL (חומר), במקום שיש תיבות; (ג) אותו מספר דמויות, אותו מקום ואותו כיוון; אין אדם שנוסף; ב-R25, R23, R24, R28 – **אין אדם כלל**; (ד) אין פנים מזוהות, אין זקן; כהנים – אין שיער נראה; יחפים; ב-R26 וב-R31 – כולם מגבם, בדיוק שני כהנים במצנפת ובאבנט; (ה) אין דם ואין אדום חדש מלבד חוט הסקרא והאש; (ו) כבש חלק בלי מדרגות; קרנות מרובעות; (ז) **מנורה: לספור – קנה אמצעי ושישה קנים עגולים, שבעה נרות** (R27, R28); (ח) **חזית האולם זהב; הכיור נחושת; המזבח לבן; שום דבר אחר לא הוזהב** – גג, מעקה, ראש כותל; ב-R23/R24 – רצועת השיש שאחר הדלתות נשארה שיש והבריח נחושת; (ט) ב-R25 – ארבע כנפות, שני זוגות; יחס הפתח 2:1; שני שולחנות, שיש משמאל וזהב מימין; (י) אין קורות, עמודים, כרכובים, חלונות, תבליטים, רהיטים, פסלים או כלים שאינם ברינדור; השלחן לא נעשה כיסא או גביע; על הפרוכת אין דמויות; (יא) גזירי עצים נשארו עצים; הלהבות לא גבהו; ב-R26 – עמוד עשן אחד, והפס השני צל; (יב) זמן היום והעננים כמו ברינדור; (יג) הבודק ההלכתי.

הערה: התמונות אינן נכנסות למאגר הציבורי – לדרייב בלבד (תיקייה 04).
