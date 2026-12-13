# בקשה ל-Gemini – "מן הרינדור" לפריימי v81 – סבב תחנה 8 (13.12.2026)

הוכן על ידי סוכן ה (במאי התמונות). ממשיך את data/gemini_request_13-12_station7.md (R23–R31), שנשאר תקף. כאן ארבעה נוסחים חדשים, R32–R35, לפריימי מודל v81 מריצת החווה 49035882930 (`shots/v81_station7.json`; בתחנה: `outbox/frames_v81_run49035882930/`; במאגר: ענף `frames/49035882930`). כל אחד-עשר הפריימים נצפו בעין בתחנה 8, נקראו קובצי ה-qa של החווה, והורץ עליהם `tools/shot_occlusion_report.py` (9 עוברים, 2 אזהרות, 0 כישלונות). ההכרעות המלאות: data/gpt_keyframes_review.md, "סבב תחנה 8".

שיטת העבודה: **"מן הרינדור"** – מצרפים את הרינדור המדויק מן המודל ומבקשים מראה מציאותי, חי, עוצמתי וצבעוני, **בלי לשנות מבנה**. המראה החי מושג מחומר, אור וצבע בלבד.

**הבודק ההלכתי עוד לא בדק את המסמך הזה** (T-1365). מראי המקום נלקחו מהערות השוטים של סוכן א, מ-data/measures.json ומבקשת תחנה 7 אחרי תיקון הבודק (בית הבחירה א,ז), ונבדקו מול data/texts: מידות ב,ו; ג,ו; ג,ז; ג,ח; ד,א; ד,ב; ד,ז; ה,א; תמיד ג,ז; ג,ט; שקלים ו,ד; אבות ה,ה; רמב"ם בית הבחירה א,ז; ג,ז; ג,יז; ד,ז. אין במסמך ציטוט ארוך מלשון המקור. מקור אחד חדש שלא הופיע בבקשות הקודמות: מידות ד,ב (סדר פתיחת הדלתות) – כשאלה לבודק, לא כהכרעה.

בדרייב 01 (Google Doc, טקסט בלבד): "בקשה ל-Gemini – תחנה 8 (13.12)", מזהה 1XB-KgScEnCe1OgXt7mLE-vJy_zukCQV8l1fggJTTV0E – שם הנוסח כתוב בחלקים (חלק משותף, שלוש שורות אור, תוספת לפנורמה וארבע פסקאות שוט), וטבלת האפקטים בקיצור; כאן כל נוסח מלא.

## מה חדש בנוסח של תחנה 8

| # | מה השתנה | למה |
|---|---|---|
| 1 | לפסקת "Rules that must hold" נוסף משפט קבוע: אין שחיטה, אין בעלי חיים; כהנים רק מגבם או קטנים ורחוקים, יחפים, בפשתן לבן; אין מבנים מודרניים | הנחיית המנהל לתחנה 8 – האילוצים כתובים במפורש בכל נוסח |
| 2 | שני נוסחי פנורמה (R33, R34): פסקת פתיחה ופסקת "GROUND TRUTH" שמסבירות שזו פנורמה כדורית 2:1, שהקווים הישרים עקומים בה, ושהקצה השמאלי והימני מתחברים; שורת הפלט דורשת 2:1 | הפנורמות הן המקור לכיפת השמיים/הסביבה ב-VR; מחולל שאינו יודע זאת "מיישר" את התמונה |
| 3 | ב-R35 נמחק המשפט על "צל העשן על החזית" ונכתב "there is no second column and no smoke shadow" | ב-v81 תוקן עמוד העשן (T-1309א): עמוד אחד, בלי פס צל |
| 4 | רצפת ההיכל ותקרתו: "Keep the floor exactly as the render shows it" בלבד, בלי שם חומר | T-1319 – עד ההכרעה ב-T-1316 |

## איך מפיקים

1. מצרפים ל-Gemini את **רינדור המקור הנקוב** ומדביקים את הנוסח כולו.
2. שומרים בשם הנקוב, **לדרייב 04 בלבד – לא למאגר** (המאגר ציבורי).
3. מריצים את שני הכלים: `python3 -I tools/render_vs_gen_check.py --render <הרינדור> --gen <התוצאה>` ו-`python3 -I tools/render_vs_gen_material.py --render <הרינדור> --gen <התוצאה> --regions data/material_regions.json`. FAIL באחד מהם = לא להציג כ"נאמנה למודל". **לפנורמות (R33, R34) שני הכלים לא נוסו** – ייתכן שהם מניחים 16:9 (T-1364).
4. אחר כך בדיקת עין לפי הרשימה שבסוף, ואחריה הבודק ההלכתי.
5. אם Gemini הזיז או הוסיף – להפיק שוב ולהוסיף בראש: "You changed the geometry / added objects. Repaint again and change nothing except surface, light and atmosphere."
6. **פנורמה:** אם Gemini מחזיר תמונה שאינה 2:1, או "מיישר" אותה לתמונה רגילה – התוצאה אינה כיפת VR; לא למתוח אותה ל-2:1. היא משמשת אז רק כדוגמת חומר ואור, וכיפת ה-VR נשארת הרינדור מן המודל. לבדוק את התפר: לחבר את הקצה הימני לשמאלי ולראות שאין קו.

## טבלת ההפקות

| # | שם הקובץ לתוצאה | רינדור המקור להעלאה | visual_qa (חווה) | הכרעת העין |
|---|---|---|---|---|
| R32 | GEMINI_R32_arba_delatot_niftachot.png | K65c_arba_delatot_niftachot.jpg | עבר (183; 0.42% שרוף) | **מעוכב (הבודק, T-1377) – סדר הפתיחה הפוך מן הרמב"ם; להפיק רק אחרי רינדור חוזר** |
| R33 | GEMINI_R33_pano_heichal_2x1.png | PANO_heichal.jpg (2560x1280) | עבר (92; מנורה 7/7) | ראוי בהסתייגות (סימטריה – T-1363; רזולוציה) |
| R34 | GEMINI_R34_pano_azara_2x1.png | PANO_azara_east.jpg (1280x640) | עבר (104) | **מעוכב – לא להפיק עד רינדור חוזר** (T-1362) |
| R35 | GEMINI_R35_azara_rachav_se_v81.png | V81_azara_rachav_se.jpg | עבר (132) | ראוי – מועמד ראשון (מחליף את R30) |

סדר העדיפות להפקה: **R35**, אחריו R33; R32 רק אחרי רינדור חוזר של K65c (T-1377); R34 רק אחרי הרינדור החוזר.

### פריימי v81 שכבר יש להם נוסח – להעלות את רינדור v81 במקום רינדור v80

אותן מצלמות ואותם נוסחים (data/gemini_request_13-12_station7.md); ב-v81 השתנו רק חומרים (שיש האולם, זהב החזית, עמוד העשן). מי שעוד לא הפיק – יעלה את הקובץ מתיקיית v81.

| נוסח קיים | רינדור v81 להעלאה | הערה לנוסח |
|---|---|---|
| R25 | K65b_arba_delatot.jpg | בלי שינוי |
| R26 | K68b_axis.jpg | ב-v81 אין עוד פס צל שני על החזית; המשפט על "the second, fainter dark streak" אינו מזיק ואפשר למחוק אותו |
| R27 | TF_11_shaar_heichal_a.jpg | בלי שינוי (ההסתייגויות בעינן: כהן חתוך, M077) |
| R29 | K_ulam.jpg | בלי שינוי; הצד השמאלי של החזית עוד חיוור |
| R31 | V50_duchan_leviim.jpg | בלי שינוי |
| R23 | V80_neger_a_e1.jpg | בלי שינוי |

**לא נכנס לבקשה: TF_23_birkat_kohanim_a** – מעוכב אצל הבודק (T-1340) עד שכל הכהנים שעל מעלות האולם יסובבו אל העם. לא נכתב לו נוסח.


---
## 1. R32 – K65c – דלתות ההיכל באמצע פתיחתן, מן האולם

- **שם הקובץ לתוצאה:** `GEMINI_R32_arba_delatot_niftachot.png`
- **רינדור המקור להעלאה:** `outbox/frames_v81_run49035882930/K65c_arba_delatot_niftachot.jpg` (מודל v81, 1280x720; visual_qa בחווה: עבר (בהירות 183; 0.42% שרוף); shot_occlusion_report: PASS).
- **מה נראה בעין (תחנה 8):** אותה מצלמה כ-K65b (R25), והדלתות באמצע תנועתן: החיצונות עומדות בזווית בתוך עובי הכותל ועדיין אינן צמודות אליו; הפנימיות נפתחו מעט, ובסדק שביניהן רצועת פרוכת, כתם שמש לרגליה ומזבח הזהב כגוש זעיר על הציר. הפתח במידתו (10 על 20), כותל שיש, שולחן שיש משמאל ושולחן זהב מימין, קצה גפן הזהב בראש; אין דמות (M077). **השוט נקרא היטב כ"דלתות נפתחות" – מועמד ראשון.** חסרונות: כנפות הדלתות החיצונות משטח אפרסק חלק בלי תפרים ובלי ברק (נקראות כקרטון); השיש שרוף מעט; אין מי שפותח (כך נדרש מ-M077).
- **מקור:** פתחו של היכל גבהו עשרים ורחבו עשר, וארבע דלתות היו לו, שתים בפנים ושתים בחוץ; החיצונות נפתחות לתוך הפתח, הפנימיות לתוך הבית – מידות ד,א (M130, M131, M176); רמב"ם בית הבחירה ד,ז; פתיחת השער הגדול – תמיד ג,ז; סדר הפתיחה – מידות ד,ב (**לבדיקת הבודק**: בשוט החיצונות פתוחות יותר מן הפנימיות, כסדר שבלשון רבי יהודה "פתח את החיצונות מבפנים ואת הפנימיות מבחוץ"; לתנא קמא הנכנס מן התא להיכל פוגע תחילה בפנימיות – לא הכרעתי. **הכרעת הבודק (תחנה 8, T-1377): כתנא קמא וכרמב"ם בית הבחירה ד,ו – נכנס לתוך ההיכל ופותח מבפנים; ברטנורא מידות ד,ב: פותח תחילה את השער שבפנים ואחריו את השער שבחוץ. בשוט הסדר הפוך – מעוכב עד שהפנימיות יהיו פתוחות יותר מן החיצונות**); שני שולחנות באולם על פתח הבית, של שיש ושל זהב – שקלים ו,ד (M175; הצד – כך במודל, המשנה אינה מפרשת); גפן של זהב על פתחו של היכל – מידות ג,ח; הפרוכת – שמות כו,לא; אין דמות באולם – כלל נעול M077. רצפת ההיכל – בלי ייחוס חומר (T-1319).

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: brilliant white marble with fine grey veins, deep polished gold with strong warm highlights, real woven cloth, low golden morning sunlight from the east falling exactly where the render has it, with the same shadow edges; saturated rich colours, crisp fine detail, high dynamic range. Do not burn the marble to pure white - keep its veins and joints visible.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. No slaughter, no animals and no carcasses anywhere. Priests appear only from behind or small and far away, barefoot, in white linen. No modern buildings, no domes, no minarets, no churches, no roads, no cranes.

Shot-specific: We stand on the porch floor and look up at the great doorway of the Sanctuary at the moment its doors are being opened. The huge wall around it is white marble in large plain courses with faint grey veins - it is NOT gold; keep it plain, no reliefs, no pilasters, no frame mouldings around the doorway. The doorway is one tall plain rectangle, twice as high as it is wide - keep exactly this proportion and size. It has FOUR door leaves in two pairs, all of them plain flat plates of beaten gold with fine straight joint lines. The OUTER pair, near us, is caught half-way through its swing: each leaf stands at an angle inside the passage, NOT yet flat against the side of the passage and NOT closed - keep exactly the angle the render shows, the same on both sides. The INNER pair, deeper in, has only just begun to part: between its two leaves there is one narrow vertical gap - keep the gap exactly as narrow as it is. Do not open the doors further, do not close them, do not remove a pair, do not merge the two pairs into one; no studs, no handles, no rings, no hinges, no carvings, no coloured panels on any leaf. The flat underside of the lintel above stays plain marble as in the render. Through the narrow gap we see only a strip of the great woven curtain far inside - one woven cloth in blue, purple and crimson with soft vertical folds, no pictures, no figures - and one small bright patch of sunlight at its foot; the single tiny golden block standing on the centre line stays a tiny plain golden block. Do not show more of the interior than the render shows, and do not add lamps, flames or vessels in the gap. Keep the floor inside the doorway exactly as the render shows it. On the porch floor stand two small plain four-legged tables, one on each side of the doorway: the left one white marble, the right one gold - same size and place, nothing on them. At the very top edge keep the hanging tip of the golden vine. There are NO people in this shot - nobody pushes the doors; do not add a figure, a hand or a shadow of a person.

Output aspect ratio 16:9, same framing as the render.
```


---
## 2. R33 – PANO_heichal – פנורמה מלאה של פנים ההיכל (לכיפת VR)

- **שם הקובץ לתוצאה:** `GEMINI_R33_pano_heichal_2x1.png`
- **רינדור המקור להעלאה:** `outbox/frames_v81_run49035882930/PANO_heichal.jpg` (מודל v81, 2560x1280, equirectangular 2:1; visual_qa בחווה: עבר (בהירות 92; מנורה 7/7 דולקים); shot_occlusion_report: PASS).
- **מה נראה בעין (תחנה 8):** פנורמה תקינה (התפר במזרח – פתח ההיכל חצוי בין שני הקצוות ומתחבר). במרכז הפרוכת; משמאלה המנורה על אבן שלוש המעלות – קנים עגולים, שבע שלהבות נראות; מתחת למרכז מזבח הזהב, קרוב למצלמה; מימין השלחן עם הסניפים והלחם; כותלי זהב חלקים; כתם שמש גדול מן הפתח על הרצפה ועל הכותל הימני; אין אדם. חסרונות: (א) **הפרוכת והכלים אינם סימטריים סביב מרכז התמונה** (הפרוכת בערך מ-25° משמאל עד 69° מימין; המנורה כ-36° משמאל והשלחן כ-79° מימין), בעוד הפתח סימטרי סביב התפר – לא הצלחתי להכריע בעין אם זה מקום המצלמה, כיוונה או מקום הכלים: **לבדיקת סוכן א בהטלת קרניים** (T-1363); (ב) כתמי אור עגולים על כותלי הזהב; (ג) עצם בהיר זקוף ליד הפתח מימין – לא זוהה; (ד) הפרוכת פסים בלי אריג; (ה) הרצפה אבן חומה (T-1316 – לא הוכרע); (ו) 2560 פיקסלים מעטים לכיפת VR.
- **מקור:** המנורה בדרום משמאל הנכנס, השלחן מימין, מזבח הקטורת משוך מבין שניהם לחוץ – רמב"ם בית הבחירה א,ז; ג,יז; שמות כו,לה; אבן לפני המנורה ובה שלוש מעלות – תמיד ג,ט; שבעת נרותיה מעכבין – רמב"ם בית הבחירה ג,ז; קנים עגולים – כלל נעול של הפרויקט; לחם הפנים, סניפין וקנים – ויקרא כד,ה–ו; מנחות יא,ו; הפרוכת – שמות כו,לא; שקלים ח,ה (בלי כרובים עד הכרעת מיכאל, T-1229); תוכו ארבעים אמה – מידות ד,ז; כל הבית טוח בזהב – מידות ד,א (M064). **רצפת ההיכל ותקרתו – בלי ייחוס חומר** (T-1319): הנוסח שומר על מה שברינדור.

### נוסח להדבקה

```
Attached is a full 360-degree EQUIRECTANGULAR panorama (aspect 2:1) rendered from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything. This picture is a spherical panorama, not a normal photograph: straight walls and floor joints appear CURVED, and the top and bottom of the picture are stretched. Keep every curve and every stretch exactly as it is - do not straighten the lines, do not turn it into a normal perspective view, do not crop it. The left edge and the right edge of the picture show the same direction and must join seamlessly: whatever touches the left edge continues at the right edge at the same height, with the same colour and light.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: this is a closed interior with no windows. The only light is what the render shows - the small lamp flames and their warm reflection on the gold, and the patch of sunlight from the doorway where the render has one. Deep polished gold with soft warm highlights, rich deep shadows, real woven cloth, saturated rich colours, crisp fine detail, high dynamic range. No new sunbeams, no new light sources.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. No slaughter, no animals and no carcasses anywhere. Priests appear only from behind or small and far away, barefoot, in white linen. No modern buildings, no domes, no minarets, no churches, no roads, no cranes.

Shot-specific: This is the inside of the Sanctuary, seen from eye level near the middle of the hall, as a full sphere. In the middle of the picture hangs the great woven curtain: one hanging woven cloth with soft vertical folds, in the render's blue, purple and crimson weave, closed, with exactly the outline it has in the render - no embroidery, no pictures, no figures, no eagles, no cherubs, no fringe, no rod, no rings; it is not drawn aside. All the walls around are smooth polished gold plating - no windows, no reliefs, no carvings, no palm trees, no panels, no pilasters, no beams; the upper part of the picture stays the same plain smooth warm gold surface as in the render - do not paint a coffered ceiling, timber, a dome, a sky or hanging lamps there. LEFT of the curtain stands the golden lampstand on a small plain stone block of three steps: ONE central shaft and SIX round curved branches, three on each side, SEVEN lamps in one row with seven small steady flames - no eighth lamp, no extra branch, no added ornaments; keep it as small as it is. BELOW the centre of the picture, nearer to us, stands the small golden incense altar: a plain upright square golden altar with small corner horns, solid to the floor, nothing on it and NO smoke rising from it. RIGHT of the curtain stands the golden showbread table: keep its legs, its tall upright side frames, its rods and the stacked loaves exactly as in the render - it is one table, not chairs, not a ladder, not a shelf; the loaves are plain baked wheat bread; no cloth, no bowls, no cups, no jugs. At the far left edge and the far right edge of the picture is the ONE open doorway of the hall, split by the edge of the panorama: through it keep the pale morning sky and the small distant court exactly as they are - no city, no landscape, no extra buildings; the two halves must join. The small pale upright slab standing near the doorway at the right keeps exactly its shape, size and place - do not turn it into a door, a stele, an inscription or a vessel. One large patch of morning sunlight from the doorway lies on the floor and on the lower wall at the right, with the same edges as in the render - keep it; add no other sunbeam. The soft round glows on the gold walls are only reflections of the light - keep them soft; do not turn them into lamps, windows or discs. Keep the floor exactly as the render shows it - the same paving joints, the same tone. There are no people in this picture - add none.

Output: one full 360-degree equirectangular panorama, aspect ratio exactly 2:1, the same projection and the same horizon line (exactly at mid-height) as the render, left and right edges seamless. No black bars, no frame, no vignette.
```


---
## 3. R34 – PANO_azara_east – פנורמה מלאה של העזרה (לכיפת VR) – **מעוכב עד רינדור חוזר**

- **שם הקובץ לתוצאה:** `GEMINI_R34_pano_azara_2x1.png`
- **רינדור המקור להעלאה:** `outbox/frames_v81_run49035882930/PANO_azara_east.jpg` (מודל v81, 1280x640, equirectangular 2:1; visual_qa בחווה: עבר (בהירות 104; 1.95% חשוך); shot_occlusion_report: PASS – **שני הכלים לא תפסו את הפגם**).
- **מה נראה בעין (תחנה 8):** **אינו ראוי כמות שהוא.** המצלמה (x=-45, גובה עין) עומדת בתוך שורת העומדים על הדוכן: בתחתית המרכז ראש חום גדול שהמצלמה חותכת בו (חור שחור באמצעו), ומשני צדיו שני כהנים במצנפת ושני ראשים בובתיים ענקיים. מה שמאחוריהם טוב: המזבח הלבן וחוט הסקרא, חזית הזהב עם פתח האולם והאמלתראות, עמוד עשן אחד, כהן זעיר על המזבח, כותלי העזרה והשערים משני הצדדים, העומדים הרחוקים זעירים ובלי פנים, שמיים ועננים. **לא להפיק מן הפריים הזה** – מחולל יצייר מן הגוש החום פנים או חפץ. הנוסח שלמטה כתוב לרינדור החוזר (T-1362) ואינו מזכיר את הגוש; אם ברינדור החוזר ישתנה מי שנראה מקרוב – לעדכן את משפטי הדמויות.
- **מקור:** המזבח שלושים ושתים, בין האולם ולמזבח עשרים ושתים, מקום דריסת הכהנים ומקום דריסת ישראל – מידות ה,א; המזבח, הקרנות וחוט הסקרא – מידות ג,א (M021); פתח האולם וחמש האמלתראות – מידות ג,ז (M043, M132); עמוד העשן – אבות ה,ה; הדוכן – מידות ב,ו; ציפוי הזהב בחזית – כלל נעול של הפרויקט; כיסוי ראש ללויים ולישראלים – לא הוכרע, ולכן הנוסח שומר על הרינדור.

### נוסח להדבקה

```
Attached is a full 360-degree EQUIRECTANGULAR panorama (aspect 2:1) rendered from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything. This picture is a spherical panorama, not a normal photograph: straight walls and floor joints appear CURVED, and the top and bottom of the picture are stretched. Keep every curve and every stretch exactly as it is - do not straighten the lines, do not turn it into a normal perspective view, do not crop it. The left edge and the right edge of the picture show the same direction and must join seamlessly: whatever touches the left edge continues at the right edge at the same height, with the same colour and light.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair on the priests (their turbans hide it), no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, deep polished gold with strong warm highlights, a deep clear blue sky, low golden morning sunlight from the east with long soft shadows exactly where the render has them, saturated rich colours, crisp fine detail, high dynamic range. Flames stay low - no higher than the glow the render shows.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. No slaughter, no animals and no carcasses anywhere. Priests appear only from behind or small and far away, barefoot, in white linen. No modern buildings, no domes, no minarets, no churches, no roads, no cranes.

Shot-specific: This is the inner court of the Temple in the morning, seen from eye level on the east-west axis, as a full sphere. In the MIDDLE of the picture, straight ahead, stands the great altar: whitewashed white, with the thin painted red line around its middle and plain square horns; behind and above it rises the porch - one enormous smooth facade of polished gold plating with its tall plain opening and the five stacked beams above the opening, exactly as in the render: no columns, no cornice, no pediment, no windows. ONE straight, narrow, vertical column of pale grey smoke rises from the altar to above the porch roof - a pillar, not a cloud; it does not bend or spread; there is no second column. No fire is visible from here - do not add flames. One small priest stands on the altar top - keep him small, in the same place. At the LEFT and at the RIGHT of the picture run the long side walls of the court with their plain chambers and gateways, and at the far left and far right edges is the eastern gate, split by the edge of the panorama - keep every gateway a plain opening with the plain door leaves the render shows; the two halves must join. The walls are warm Jerusalem limestone; only the door leaves and bands that are gold in the render are gold. Every person keeps the place, size, pose and facing direction of the render. The men close to us are seen from BEHIND only - no face and no profile is visible; the men without turbans are bare-headed with short dark hair, as the render shows - no hats, hoods or shawls; exactly the men who wear close white turbans and a woven sash in the render are priests - give a turban or a sash to nobody else. The small distant people in plain earth-coloured and dark garments stay small, simple and without faces. The court floor is large pale stone paving - keep its joints. Above everything keep the deep blue morning sky and the thin clouds of the render, the same all the way round; outside the walls show nothing - no city, no hills, no trees, no towers.

Output: one full 360-degree equirectangular panorama, aspect ratio exactly 2:1, the same projection and the same horizon line (exactly at mid-height) as the render, left and right edges seamless. No black bars, no frame, no vignette.
```


---
## 4. R35 – V81 – העזרה מדרום-מזרח במודל v81: הכבש, המזבח, עמוד העשן וחזית הזהב (מחליף את R30)

- **שם הקובץ לתוצאה:** `GEMINI_R35_azara_rachav_se_v81.png`
- **רינדור המקור להעלאה:** `outbox/frames_v81_run49035882930/V81_azara_rachav_se.jpg` (מודל v81, 1280x720; visual_qa בחווה: עבר (בהירות 132); shot_occlusion_report: PASS).
- **מה נראה בעין (תחנה 8):** אותה מצלמה כ-V80_azara_rachav_se (R30), ושני הפגמים שנרשמו שם תוקנו: **זהב החזית רווי ועמוק, ועמוד העשן אחד, בהיר, בלי פס צל על החזית.** חמש האמלתראות, גפן הזהב והכלונסות בפנים, כבש חלק, מזבח לבן, חוט הסקרא, קרן מרובעת, אש נמוכה, כיור נחושת בתחתית שמאל, שערים ועמודי הלשכות מימין, שורות העומדים בתחתית ימין; כהנים זעירים, יחפים, בלי פנים; אין דם. **מועמד ראשון – אם R30 עוד לא הופקה, להפיק את זו במקומה.** חסרונות: הקצה השמאלי של החזית חיוור (שטוף אור); התפרים האנכיים עוד נקראים מעט כלוחות ארוכים; הפתח הכהה בתחתית שמאל אינו מזוהה לצופה.
- **מקור:** כמו R30: המזבח, הקרנות וחוט הסקרא – מידות ג,א (M021); הכבש – מידות ג,ג; שמות כ,כג (M033, M034); פתח האולם וחמש האמלתראות – מידות ג,ז (M043, M132); גפן הזהב – מידות ג,ח; האולם מאה על מאה – מידות ד,ו–ז (M047); הכיור – שמות ל,יח (M102); מידות ג,ו (M101, M039); עמוד העשן – אבות ה,ה; ציפוי הזהב בחזית – כלל נעול של הפרויקט (מידות ד,א, M064, מדברת על פנים "הבית").

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph, rich in colour. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing (the horizon and every edge stay at the same height in the picture - do not crop, zoom or tilt); every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors, grilles or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them, and keep the clouds the render has; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. Every pile of logs stays a pile of logs - never a table, a bench or a box. Every dark opening stays a plain dark opening. Small distant objects keep the simple shape they have in the render - do not turn them into cups, goblets, chairs, thrones or statues. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. DO NOT GILD anything: only what is already gold in the render is gold. The tall porch facade is GOLD PLATING - polished gold sheets with fine straight joint lines, never limestone blocks, marble or pillars; every other flat tan surface - a roof, a parapet, the top of a wall in the foreground - is plain pale limestone or plaster, never gold.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, deep polished gold with strong warm highlights, a deep clear blue sky, low golden morning sunlight from the east with long soft shadows exactly where the render has them, saturated rich colours, crisp fine detail, high dynamic range. Flames stay low - no higher than the glow the render shows.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. No slaughter, no animals and no carcasses anywhere. Priests appear only from behind or small and far away, barefoot, in white linen. No modern buildings, no domes, no minarets, no churches, no roads, no cranes.

Shot-specific: The huge wall at the left is the gold-plated porch facade: polished gold sheets from edge to edge, with the same fine straight joint lines as the render - gold SHEETS, not wooden planks, not limestone, not masonry; keep the same deep saturated gold on the whole wall, also where the render is paler at the far left. Above the tall opening keep the five stacked beams exactly as in the render, the same alternating light and dark bands - do not turn them into a cornice, a pediment or a carving. Inside the opening keep the white marble wall, the trellis and the golden vine exactly as they are - no timber ceiling, no beams. ONE straight, narrow, vertical column of pale grey smoke rises from the altar fire exactly where the render shows it, to above the top of the picture - a pillar, not a cloud; it does not bend or spread; there is no second column and no smoke shadow on the gold wall. Low living orange flames only inside the wood-pile area the render shows on the altar top - do not enlarge the fire bed and do not raise the flames. The altar is whitewashed white with the thin painted red line; its corner horn stays a plain square block. The ramp in the foreground is one smooth white inclined plane - no steps, no railing, no carpet. The large basin on its stand at the lower left, at the foot of the porch steps, is the laver: warm reddish-brown polished COPPER - not gold, not brass-yellow; the round object beside it stays as it is. The dark opening under the facade at the lower left stays a plain dark opening. All the priests are small and far away: each keeps his place, pose and facing direction; faces are soft featureless shapes - no beards; all are barefoot. The priest standing on the altar beside the fire stays a small figure. Keep the clouds where the render has them. At the right keep the plain gateways with their plain gold-coloured door leaves, the court wall, the small columns only where the render shows them, and the rows of standing people at the lower right exactly as they are.

Output aspect ratio 16:9, same framing as the render.
```


---

## נוסח קצר לפנורמה (אם Gemini מסרב לנוסח הארוך)

מדביקים אותו עם אותו רינדור, ומוסיפים בסופו את פסקת "Shot-specific" של השוט.

```
Repaint the attached 360-degree equirectangular panorama (2:1), rendered from a 3D model, as a vivid, powerful, ultra-photorealistic photograph, rich in colour. It is a spherical panorama: keep the projection, every curved line, the horizon at mid-height and the framing exactly; the left and right edges must join seamlessly. Keep the position and size of every structure, object and figure; change only surface realism and light. Add nothing and remove nothing: no beams, no columns, no cornices, no furniture, no statues, no reliefs, no beards, no faces, no extra people, no extra fire, no animals. Change no material and gild nothing: gold stays gold, copper stays copper, marble stays marble; only what is gold in the render is gold. The altar ramp is smooth with no steps; priests are barefoot in white linen, turned exactly as in the render, with featureless faces; no blood, no slaughter; the lampstand has exactly seven lamps on round curved branches, three on each side of the central shaft; no modern buildings; no text. Keep the time of day and the clouds of the render. Output aspect ratio exactly 2:1.
```

לשוטים הרגילים (R32, R35) – הנוסח הקצר שבסוף data/gemini_request_13-12_station7.md.

## פריימים שאינם ראויים כמקור – לסוכן א

| פריים | הכלים | למה אינו ראוי | מה לתקן | מקור |
|---|---|---|---|---|
| PANO_azara_east | visual_qa עבר; shot_occlusion_report עבר | המצלמה בתוך שורת העומדים על הדוכן וחותכת בראש של דמות (גוש חום וחור שחור בתחתית המרכז); ראשים בובתיים ענקיים מקרוב; 1280x640 | להזיז את המצלמה מערבה אל עזרת הכהנים הפנויה (או להסתיר ברינדור הזה את הדמות שהמצלמה בתוכה), לוודא בהטלת קרניים שאין גוף בטווח של אמה מן המצלמה, ולרנדר ב-4096x2048 (T-1362) | מידות ה,א; ב,ו |
| TF_23_birkat_kohanim_a | visual_qa עבר ב-v81; shot_occlusion_report: אזהרה (גוש אחיד, 27% מן הצלע העליונה) | מעוכב אצל הבודק: הכהנים אינם פונים כולם אל העם, ואין נשיאת כפיים | T-1340 | תמיד ז,ב |
| TF_11_shaar_heichal_a | visual_qa עבר (שתי אזהרות נרות); shot_occlusion_report: אזהרה (גוש אחיד, 81% מן הצלע הימנית) | הכהן החתוך ברבע הימני – הכלי תפס עכשיו את מה שנרשם בעין בתחנה 7 | להזיז את הכהן או להוציאו (T-1275) | תמיד ג,ז |

## אפקטים לבנייה במודל (עיקרון ה-VR – לסוכן א, T-1366)

המודל ב-Blender הוא מקור האמת: מה שהנוסחים מבקשים מן המחולל להשלים נרשם כמשימה למודל, כדי שהתמונה הצבועה, הפריים הנע והסיור ב-VR יתאימו. חומרים סטנדרטיים (Principled), בלי לחסום ייצוא GLB; לרשום פוליגונים וגודל מרקם. ממשיך את הטבלאות של תחנה 5 (1–10), תחנה 6 (11–22) ותחנה 7 (23–34). נראה בעין ב-v81 שבוצעו: אפקט 25 (צל העשן – עמוד אחד, בהיר) וחלק מאפקט 31 (עורקי השיש באולם עדינים יותר); זהב החזית רווי יותר (T-1294).

| # | אפקט לבנייה במודל | מה מראה שהוא חסר | מקור |
|---|---|---|---|
| 35 | **לוחות זהב לדלתות החיצונות של ההיכל** – תפרים עדינים וברק, כמו בחזית ובדלתות הפנימיות; כיום משטח אפרסק חלק | K65c, K65b | מידות ד,א – מראה בלבד |
| 36 | **פתיחת ארבע הדלתות כתנועה** (מ-0 עד K65b דרך K65c) – סיבוב על ציר, מוכן להנפשה ולהפעלה ב-VR; סדר הפתיחה לפי הכרעת הבודק | K65c הוא פריים בודד; לסרט ול-VR צריך את התנועה | מידות ד,א; ד,ב; תמיד ג,ז |
| 37 | **פנורמת העזרה** – נקודת מבט שאין בה גוף בטווח אמה; 4096x2048 לפחות | PANO_azara_east | טכני (מידות ה,א) |
| 38 | **פנורמת ההיכל ב-4096x2048 לפחות**, ובירור הסימטריה (T-1363) לפני שהיא נעשית כיפת VR | PANO_heichal (2560x1280) | טכני; רמב"ם בית הבחירה א,ז; ג,יז |
| 39 | **כתמי האור העגולים על כותלי הזהב בהיכל** – חספוס אחיד יותר או אור רך, כדי שלא ייקראו כמנורות או כחלונות | PANO_heichal | מראה בלבד |
| 40 | **העצם הבהיר הזקוף ליד פתח ההיכל מבפנים (מימין לנכנס)** – לזהות, לתת שם אובייקט נקי, ולרשום מקור או להוציא | PANO_heichal | לא זוהה; אם זה לוח הסוטה – T-1317, שממתין ל-T-1316 |
| 41 | **שמיים כמרקם סביבה נפרד** (עננים, שמש) – כדי שפנורמה צבועה תוכל להחליף רק את הכיפה ולא את הגאומטריה | שתי הפנורמות | טכני – עיקרון ה-VR |
| 42 | **ראשים לא-בובתיים** – ממשיך את אפקט 23; בפנורמה, שבה הצופה עומד בין האנשים, זה הפגם הראשון שנראה | PANO_azara_east, K68b_axis, V50_duchan_leviim | כיסוי הראש ללויים – לא הוכרע |

## בדיקה אחרי כל הפקה

(א) render_vs_gen_check – PASS (מבנה); (ב) render_vs_gen_material – בלי FAIL (חומר), במקום שיש תיבות; (ג) אותו מספר דמויות, אותו מקום ואותו כיוון; אין אדם שנוסף; ב-R32 וב-R33 – **אין אדם כלל**; (ד) אין פנים מזוהות, אין זקן; כהנים יחפים, בלבן, מגבם או רחוקים; (ה) אין דם, אין שחיטה ואין בעל חיים; אין אדום חדש מלבד חוט הסקרא והאש; (ו) כבש חלק בלי מדרגות; קרנות מרובעות; (ז) **מנורה (R33): לספור – קנה אמצעי ושישה קנים עגולים, שלושה מכל צד, שבעה נרות**; (ח) חזית האולם זהב; הכיור נחושת; המזבח לבן; שום דבר אחר לא הוזהב; (ט) **ב-R32 – ארבע כנפות בשני זוגות, החיצונות בזווית והפנימיות בסדק צר; יחס הפתח 2:1; שני שולחנות, שיש משמאל וזהב מימין; אין יד ואין אדם**; (י) אין קורות, עמודים, כרכובים, חלונות, תבליטים, רהיטים, פסלים או כלים שאינם ברינדור; על הפרוכת אין דמויות; בהיכל לא צוירה תקרה חדשה; (יא) ב-R35 – עמוד עשן אחד; הלהבות לא גבהו; (יב) **בפנורמות – יחס 2:1, האופק באמצע הגובה, הקווים נשארו עקומים, והתפר ימין–שמאל מתחבר**; (יג) אין מבנה מודרני ואין נוף מחוץ לכתלים; (יד) הבודק ההלכתי.

הערה: התמונות אינן נכנסות למאגר הציבורי – לדרייב בלבד (תיקייה 04).
