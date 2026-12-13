# בקשה ל-Gemini בשיטת "מן הרינדור" – סבב תחנה 4 (12.12.2026)

> **כלל מחייב – כיסוי ראש (החלטת מיכאל, 13.12.2026; עודכן בסבב תחנה 9):** "כולם על כיסויי ראש כיפות וכדו'". אין להפיק ואין להעביר תמונה שיש בה דמות גלוית ראש. כהנים – מצנפת פשתן לבנה; לויים וישראלים – כיסוי ראש פשוט של בד המכסה את כל הקרקפת. השורה נוספה לפסקת "Rules that must hold" בכל נוסח שבקובץ הזה; מי שמדביק נוסח ישן ממקום אחר – יוסיף אותה בסופו:
>
> `Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.`

הוכן על ידי סוכן ה (במאי התמונות). ממשיך את data/gemini_request_12-12_station3.md (נוסחים מטקסט) – ומחליף אותו כדרך המלך לסרט "תמיד של שחר". בדרייב 01: 1nvW_6mwsvTm3JqJ4VoRer83mAHUfWcdpXMJ_Q_3kBJ4 (שם הנוסח כתוב בחלקים – חלק משותף, שורת אור ופסקת שוט; כאן כל נוסח מלא).

## למה "מן הרינדור"

בערב 12.12 הופקו ב-Gemini (Nano Banana) 8 תמונות מטקסט ו-3 תמונות "מן הרינדור" (data/gpt_keyframes_review.md, "סבב תחנה 4"). מטקסט – 6 מתוך 8 נכשלו על קנה מידה, ובקשת "חי ועוצמתי" (בקשת מיכאל, 12.12) קלקלה את הפרופורציות. מן הרינדור – בשלוש התמונות לא זז שום מבנה ולא השתנה מספר הדמויות. לכן: **המודל קובע את המבנה (measure_guard), Gemini רק "צובע"**. מה שהמחולל כן הוסיף מעצמו בשלוש הראשונות – תקרת קורות, מסמרות, להבה, זקן, עננים, נחושת שנעשתה זהב – נאסר עכשיו במפורש בכל נוסח.

## איך מפיקים (לכל שורה)

1. מצרפים ל-Gemini את **הרינדור הנקוב** (קובץ jpg/png מהחווה, בלי כותרת ובלי כתובית), ומדביקים את הנוסח כולו.
2. שומרים בשם הנקוב. **לדרייב בלבד (תיקייה 04) – לא למאגר.**
3. בודקים: מניחים את התוצאה על הרינדור (שקיפות 50%) – קווי המבנה והדמויות צריכים להתלכד. אחר כך – הבודק ההלכתי.
4. אם המחולל הזיז או הוסיף משהו – מפיקים שוב עם אותה תמונה ומוסיפים בראש: "You changed the geometry. Repaint again and change nothing except surface, light and atmosphere."

**זמן היום אינו משתנה.** תחנות 5 ו-7 הן לפני עלות השחר (תמיד א,ב; א,ד) – שם האור הוא אור האש בלבד, לא שחר זהוב. האור הזהוב – מתחנה 9 ("האיר פני כל המזרח", תמיד ג,ב) והלאה.

## כללים שכתובים במפורש בכל נוסח

- כהנים יחפים, כתונת פשתן לבנה עד הקרסול, מצנפת לבנה, השיער מכוסה; האבנט – כמו ברינדור (לא מוסיפים ולא צובעים); בלי פנים מזוהות, בלי זקנים, אין מסובבים דמות אל המצלמה. קומת כהן 3.5 אמות – מן המודל.
- אין דם, אין כתם אדום ואין נוזל אדום (חוט הסקרא נשאר קו צבוע – מידות ג,א).
- הכבש חלק, בלי מדרגות (שמות כ,כג; מידות ג,ג); קרנות המזבח מרובעות (מידות ג,א).
- מנורה – שבעה נרות, 3+1+3, קנים עגולים (שמות כה,לא–מ; החלטת מיכאל על הקנים העגולים).
- ציפוי הזהב בחזית האולם נשאר. חומר אינו מתחלף (נחושת הכיור – שמות ל,יח).
- בלי פסלים, בלי דמויות חיות או אדם, בלי מבנים וחפצים מודרניים, בלי כתב.
- פנורמות – equirectangular מלא, 360 על 180 מעלות, 2:1 בדיוק, תפר מתחבר (מוכנות ל-VR).

## מצב שלוש הראשונות (הופקו 12.12 בערב, בנוסח הקצר prompt_fromrender.txt)

| קובץ | רינדור | מצב |
|---|---|---|
| GEMINI_R01_ulam | K_ulam (shots/trailer_keyframes.json) | עובר בבדיקת עין; השוואת מבנה לרינדור עוד לא נעשתה (הרינדור אינו בתחנה – T-1217) |
| GEMINI_R02_mizbeach_kevesh | V75_kevesh_yachas_a (frames/48569691605) | עובר בבדיקת עין – הטובה בשלוש; ממתין לבודק |
| GEMINI_R03_azara_ashan | V77_azara_ashan_wide_b (frames/49012568666) | עובר עם הערות (נוספה תקרת קורות בפתח האולם; זקן בצדודית) – מומלץ להפיק שוב בנוסח R12 שכאן, עם אותו רינדור, בשם GEMINI_R03b_azara_ashan.png |

## הרינדורים הדרושים

הפריימים של TF_* ו-V50_* שבענפי frames הישנים צולמו במודל v50–v51. לפני ההפקה צריך **רינדור חדש במודל הנוכחי (v77), 1920×1080, 64 דגימות, בחווה** – בקשה לסוכן א (T-1213), יחד עם שתי הפנורמות (4096×2048, מצלמה פנורמית equirectangular). R12 – הרינדור כבר קיים.

---
## 1. R04 – תרומת הדשן בראש המזבח

- **מקום ברצף:** תחנה 5 (data/avoda_path.json: `trumat_hadeshen`) · **זמן:** לילה, לפני עלות השחר
- **הרינדור לצירוף:** TF_05_trumat_hadeshen_a (shots/v50_tamid_film.json; חלופה: AP05_trumat_hadeshen)
- **מקור:** ויקרא ו,ג; תמיד א,ד; רמב"ם תמידין ומוספין ב,י–יב
- **שם הקובץ לתוצאה:** `GEMINI_R04_trumat_hadeshen.png`

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as an ultra-photorealistic, vivid, powerful, richly coloured cinematic photograph.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object – same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not add, remove, move, resize, rotate or redesign anything. Do not add ceilings, beams, columns, cornices, towers, battlements, windows, doors, furniture, vessels, people, animals, plants, buildings or landscape that are not in the render. Do not change any material into another: gold stays gold, copper stays copper, white marble stays white marble, the whitewashed altar stays white, wood stays wood.

Change ONLY surface detail, light and atmosphere: this is the last hour of the night, BEFORE dawn – keep it night: a deep blue-black sky with stars, no sun and no daylight; the only warm light is firelight – glowing embers and a living orange fire where fire appears in the render, casting warm flickering light on the white stone and on the white linen, with rich contrast between warm fire and cool blue shadow; rich fine stone texture, crisp detail, high dynamic range.

Figures: give them natural white linen cloth with real folds and natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless – no recognizable faces, do not add beards, do not turn anyone toward the camera. Priests are barefoot, in plain white linen ankle-length tunics and white linen turbans with the hair hidden; do not add or recolour sashes – keep each sash as it is in the render.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps – three round curved branches on each side of a central shaft – exactly as in the render. No statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: one priest on top of the altar with a silver fire-pan, as in the render. The fire is a bed of glowing embers with low flames on the wood pile exactly where the render shows it – do not enlarge the fire area, do not add a second fire. A thin straight thread of smoke may rise vertically from the fire.

Output aspect ratio 16:9, same framing as the render.
```

## 2. R05 – סידור המערכה הגדולה

- **מקום ברצף:** תחנה 7 (data/avoda_path.json: `maarachot`) · **זמן:** לילה, לפני עלות השחר
- **הרינדור לצירוף:** TF_07_maarachot_a (shots/v50_tamid_film.json; חלופה: AP07_maarachot)
- **מקור:** תמיד ב,א–ה; רמב"ם תמידין ומוספין ב,ד; ב,ז–ח; יומא לג,א (אביי – בתחנה זו אותו סדר: מערכה גדולה, מערכה שנייה, שני גזירי עצים; תוקן בידי הבודק ההלכתי, תחנה 4)
- **שם הקובץ לתוצאה:** `GEMINI_R05_maarachot.png`

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as an ultra-photorealistic, vivid, powerful, richly coloured cinematic photograph.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object – same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not add, remove, move, resize, rotate or redesign anything. Do not add ceilings, beams, columns, cornices, towers, battlements, windows, doors, furniture, vessels, people, animals, plants, buildings or landscape that are not in the render. Do not change any material into another: gold stays gold, copper stays copper, white marble stays white marble, the whitewashed altar stays white, wood stays wood.

Change ONLY surface detail, light and atmosphere: this is the last hour of the night, BEFORE dawn – keep it night: a deep blue-black sky with stars, no sun and no daylight; the only warm light is firelight – glowing embers and a living orange fire where fire appears in the render, casting warm flickering light on the white stone and on the white linen, with rich contrast between warm fire and cool blue shadow; rich fine stone texture, crisp detail, high dynamic range.

Figures: give them natural white linen cloth with real folds and natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless – no recognizable faces, do not add beards, do not turn anyone toward the camera. Priests are barefoot, in plain white linen ankle-length tunics and white linen turbans with the hair hidden; do not add or recolour sashes – keep each sash as it is in the render.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps – three round curved branches on each side of a central shaft – exactly as in the render. No statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: the wood piles on the altar top stay exactly where they are, the same number of piles and the same size – real split fig-wood logs, the large pile burning with strong orange flames, the smaller pile and the two extra logs as in the render. One straight vertical column of pale smoke rises from the large fire.

Output aspect ratio 16:9, same framing as the render.
```

## 3. R06 – "ברקאי" – האיר פני כל המזרח

- **מקום ברצף:** תחנה 9 (data/avoda_path.json: `barkai`) · **זמן:** עלות השחר
- **הרינדור לצירוף:** TF_09_barkai_a (data/avoda_path.json)
- **מקור:** תמיד ג,ב; יומא כח,א; רמב"ם תמידין ומוספין א,ב
- **שם הקובץ לתוצאה:** `GEMINI_R06_barkai.png`

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as an ultra-photorealistic, vivid, powerful, richly coloured cinematic photograph.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object – same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not add, remove, move, resize, rotate or redesign anything. Do not add ceilings, beams, columns, cornices, towers, battlements, windows, doors, furniture, vessels, people, animals, plants, buildings or landscape that are not in the render. Do not change any material into another: gold stays gold, copper stays copper, white marble stays white marble, the whitewashed altar stays white, wood stays wood.

Change ONLY surface detail, light and atmosphere: the very first light of dawn: the eastern sky glows gold and rose low on the horizon while the sky above is still deep blue; no sun disc yet; warm Jerusalem limestone with rich fine texture, long cool shadows, saturated rich colours, crisp fine detail, high dynamic range.

Figures: give them natural white linen cloth with real folds and natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless – no recognizable faces, do not add beards, do not turn anyone toward the camera. Priests are barefoot, in plain white linen ankle-length tunics and white linen turbans with the hair hidden; do not add or recolour sashes – keep each sash as it is in the render.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps – three round curved branches on each side of a central shaft – exactly as in the render. No statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: the watcher stands exactly where he is in the render, facing east, seen from behind. Beyond the wall keep only bare hills and sky as in the render – no city, no houses, no roads, no domes, no towers.

Output aspect ratio 16:9, same framing as the render.
```

## 4. R07 – פתיחת השער הגדול

- **מקום ברצף:** תחנה 11 (data/avoda_path.json: `shaar_heichal`) · **זמן:** שחר
- **הרינדור לצירוף:** TF_11_shaar_heichal_a (shots/v50_tamid_film.json; המצלמה מחוץ לאולם, בלי דמות באולם – החלטת מיכאל)
- **מקור:** תמיד ג,ו–ז; מידות ד,א
- **שם הקובץ לתוצאה:** `GEMINI_R07_shaar_heichal.png`

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as an ultra-photorealistic, vivid, powerful, richly coloured cinematic photograph.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object – same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not add, remove, move, resize, rotate or redesign anything. Do not add ceilings, beams, columns, cornices, towers, battlements, windows, doors, furniture, vessels, people, animals, plants, buildings or landscape that are not in the render. Do not change any material into another: gold stays gold, copper stays copper, white marble stays white marble, the whitewashed altar stays white, wood stays wood.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, polished gold with strong warm highlights, a deep clear blue sky, low golden sunrise light coming from the east with long soft shadows, saturated rich colours, crisp fine detail, high dynamic range.

Figures: give them natural white linen cloth with real folds and natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless – no recognizable faces, do not add beards, do not turn anyone toward the camera. Priests are barefoot, in plain white linen ankle-length tunics and white linen turbans with the hair hidden; do not add or recolour sashes – keep each sash as it is in the render.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps – three round curved branches on each side of a central shaft – exactly as in the render. No statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: the gold plating on the porch facade stays; the tall opening and the Sanctuary doorway behind it keep exactly their height, width and depth; the door leaves stay at exactly the same angle as in the render. Golden light rays fall through the porch opening onto the marble floor. Do not put any person inside the porch.

Output aspect ratio 16:9, same framing as the render.
```

## 5. R08 – הטבת חמש נרות

- **מקום ברצף:** תחנה 15 (data/avoda_path.json: `hatava5`) · **זמן:** בהיכל
- **הרינדור לצירוף:** V50_menorah_5of7 (shots/v50_tamid_film.json)
- **מקור:** רמב"ם תמידין ומוספין ו,ג; תמיד ג,ט; יומא יד,ב–טו,א; יומא לג,א (אביי – דעה אחרת)
- **שם הקובץ לתוצאה:** `GEMINI_R08_hatava5.png`

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as an ultra-photorealistic, vivid, powerful, richly coloured cinematic photograph.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object – same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not add, remove, move, resize, rotate or redesign anything. Do not add ceilings, beams, columns, cornices, towers, battlements, windows, doors, furniture, vessels, people, animals, plants, buildings or landscape that are not in the render. Do not change any material into another: gold stays gold, copper stays copper, white marble stays white marble, the whitewashed altar stays white, wood stays wood.

Change ONLY surface detail, light and atmosphere: this is the gold-plated interior of the Sanctuary, lit only by the lamp flames and by daylight entering through the open doorway behind the camera if the render shows it: deep polished gold walls with warm reflections, small steady golden lamp flames exactly where the render shows lit lamps (do not light a lamp that is unlit in the render, do not add lamps), soft warm glow, rich deep shadows, crisp fine detail, high dynamic range.

Figures: give them natural white linen cloth with real folds and natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless – no recognizable faces, do not add beards, do not turn anyone toward the camera. Priests are barefoot, in plain white linen ankle-length tunics and white linen turbans with the hair hidden; do not add or recolour sashes – keep each sash as it is in the render.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps – three round curved branches on each side of a central shaft – exactly as in the render. No statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: the lampstand is pure gold with ROUND CURVED branches, seven lamps in one straight row, three branches on each side of the central shaft, exactly as in the render; the same lamps are lit and the same lamps are unlit as in the render. The stone step in front of the lampstand stays. No animal or human figures on the lampstand – plain cups, knobs and flowers only.

Output aspect ratio 16:9, same framing as the render.
```

## 6. R09 – המחתה – גחלים מן המערכה השנייה

- **מקום ברצף:** תחנה 18 (data/avoda_path.json: `machta`) · **זמן:** בוקר
- **הרינדור לצירוף:** TF_18_machta_a (shots/v50_tamid_film.json; חלופה: AP18_machta)
- **מקור:** תמיד ה,ה; רמב"ם תמידין ומוספין ג,ה
- **שם הקובץ לתוצאה:** `GEMINI_R09_machta.png`

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as an ultra-photorealistic, vivid, powerful, richly coloured cinematic photograph.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object – same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not add, remove, move, resize, rotate or redesign anything. Do not add ceilings, beams, columns, cornices, towers, battlements, windows, doors, furniture, vessels, people, animals, plants, buildings or landscape that are not in the render. Do not change any material into another: gold stays gold, copper stays copper, white marble stays white marble, the whitewashed altar stays white, wood stays wood.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, polished gold with strong warm highlights, a deep clear blue sky, low golden sunrise light coming from the east with long soft shadows, saturated rich colours, crisp fine detail, high dynamic range.

Figures: give them natural white linen cloth with real folds and natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless – no recognizable faces, do not add beards, do not turn anyone toward the camera. Priests are barefoot, in plain white linen ankle-length tunics and white linen turbans with the hair hidden; do not add or recolour sashes – keep each sash as it is in the render.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps – three round curved branches on each side of a central shaft – exactly as in the render. No statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: one priest on the altar top with a silver fire-pan, as in the render; glowing red-orange coals on the second, smaller pile; the large fire burns with strong flames and one straight vertical column of pale smoke. Silver stays silver.

Output aspect ratio 16:9, same framing as the render.
```

## 7. R10 – הקטרת הקטורת על מזבח הזהב

- **מקום ברצף:** תחנה 21 (data/avoda_path.json: `ketoret`) · **זמן:** בהיכל
- **הרינדור לצירוף:** TF_22_ketoret_a (shots/v50_tamid_film.json; חלופה: AP22_ketoret)
- **מקור:** שמות ל,ז; תמיד ו,ב–ג; רמב"ם תמידין ומוספין ו,ד; יומא לג,א (אביי – דעה אחרת בסדר)
- **שם הקובץ לתוצאה:** `GEMINI_R10_ketoret.png`

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as an ultra-photorealistic, vivid, powerful, richly coloured cinematic photograph.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object – same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not add, remove, move, resize, rotate or redesign anything. Do not add ceilings, beams, columns, cornices, towers, battlements, windows, doors, furniture, vessels, people, animals, plants, buildings or landscape that are not in the render. Do not change any material into another: gold stays gold, copper stays copper, white marble stays white marble, the whitewashed altar stays white, wood stays wood.

Change ONLY surface detail, light and atmosphere: this is the gold-plated interior of the Sanctuary, lit only by the lamp flames and by daylight entering through the open doorway behind the camera if the render shows it: deep polished gold walls with warm reflections, small steady golden lamp flames exactly where the render shows lit lamps (do not light a lamp that is unlit in the render, do not add lamps), soft warm glow, rich deep shadows, crisp fine detail, high dynamic range.

Figures: give them natural white linen cloth with real folds and natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless – no recognizable faces, do not add beards, do not turn anyone toward the camera. Priests are barefoot, in plain white linen ankle-length tunics and white linen turbans with the hair hidden; do not add or recolour sashes – keep each sash as it is in the render.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps – three round curved branches on each side of a central shaft – exactly as in the render. No statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: the small golden incense altar keeps its exact size and place, with its four small square horns; a soft straight column of pale fragrant smoke rises from the coals on it and spreads gently under the ceiling. The priest stays exactly as in the render, seen from behind.

Output aspect ratio 16:9, same framing as the render.
```

## 8. R11 – ברכת כהנים על מעלות האולם

- **מקום ברצף:** תחנה 24 (data/avoda_path.json: `birkat_kohanim`) · **זמן:** בוקר
- **הרינדור לצירוף:** TF_23_birkat_kohanim_a (shots/v50_tamid_film.json; חלופה: AP23_birkat_kohanim)
- **מקור:** רמב"ם תמידין ומוספין ו,ה; סוטה ז,ו; תמיד ז,ב (דעה אחרת בסדר)
- **שם הקובץ לתוצאה:** `GEMINI_R11_birkat_kohanim.png`

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as an ultra-photorealistic, vivid, powerful, richly coloured cinematic photograph.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object – same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not add, remove, move, resize, rotate or redesign anything. Do not add ceilings, beams, columns, cornices, towers, battlements, windows, doors, furniture, vessels, people, animals, plants, buildings or landscape that are not in the render. Do not change any material into another: gold stays gold, copper stays copper, white marble stays white marble, the whitewashed altar stays white, wood stays wood.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, polished gold with strong warm highlights, a deep clear blue sky, low golden sunrise light coming from the east with long soft shadows, saturated rich colours, crisp fine detail, high dynamic range.

Figures: give them natural white linen cloth with real folds and natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless – no recognizable faces, do not add beards, do not turn anyone toward the camera. Priests are barefoot, in plain white linen ankle-length tunics and white linen turbans with the hair hidden; do not add or recolour sashes – keep each sash as it is in the render.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps – three round curved branches on each side of a central shaft – exactly as in the render. No statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: the priests stand on the twelve porch steps with their arms raised exactly as in the render – the same number of priests, the same step for each. Their faces are small and far: keep every face a soft featureless shape, no eyes, no beards, no expression. The gold plating on the porch facade stays.

Output aspect ratio 16:9, same framing as the render.
```

## 9. R12 – ניסוך היין ועמוד העשן – מבט רחב

- **מקום ברצף:** תחנה 25 (data/avoda_path.json: `nesachim`) · **זמן:** בוקר
- **הרינדור לצירוף:** V77_azara_ashan_wide_a (frames/49012568666; בתחנה: outbox/frames_v77_run49012568666) – אחיו של R03
- **מקור:** תמיד ז,ג; סוכה ד,ט; אבות ה,ה
- **שם הקובץ לתוצאה:** `GEMINI_R12_nesachim.png`

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as an ultra-photorealistic, vivid, powerful, richly coloured cinematic photograph.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object – same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not add, remove, move, resize, rotate or redesign anything. Do not add ceilings, beams, columns, cornices, towers, battlements, windows, doors, furniture, vessels, people, animals, plants, buildings or landscape that are not in the render. Do not change any material into another: gold stays gold, copper stays copper, white marble stays white marble, the whitewashed altar stays white, wood stays wood.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, polished gold with strong warm highlights, a deep clear blue sky, low golden sunrise light coming from the east with long soft shadows, saturated rich colours, crisp fine detail, high dynamic range.

Figures: give them natural white linen cloth with real folds and natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless – no recognizable faces, do not add beards, do not turn anyone toward the camera. Priests are barefoot, in plain white linen ankle-length tunics and white linen turbans with the hair hidden; do not add or recolour sashes – keep each sash as it is in the render.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps – three round curved branches on each side of a central shaft – exactly as in the render. No statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: one perfectly straight, vertical column of pale smoke rises from the altar exactly where the render shows smoke – a pillar, not a cloud: keep it as narrow as in the render, do not let it bend or spread. Inside the porch opening keep the wall and the golden vine exactly as in the render – do NOT add a timber ceiling or beams. Keep the sky clear. No wine, no red liquid visible.

Output aspect ratio 16:9, same framing as the render.
```

## 10. R13 – שיר הלוים על הדוכן

- **מקום ברצף:** תחנה 26 (data/avoda_path.json: `shir`) · **זמן:** בוקר
- **הרינדור לצירוף:** V50_duchan_leviim (shots/v50_tamid_film.json; חלופה: TF_26_shir_a)
- **מקור:** תמיד ז,ג–ד; ערכין ב,ו
- **שם הקובץ לתוצאה:** `GEMINI_R13_shir.png`

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as an ultra-photorealistic, vivid, powerful, richly coloured cinematic photograph.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object – same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not add, remove, move, resize, rotate or redesign anything. Do not add ceilings, beams, columns, cornices, towers, battlements, windows, doors, furniture, vessels, people, animals, plants, buildings or landscape that are not in the render. Do not change any material into another: gold stays gold, copper stays copper, white marble stays white marble, the whitewashed altar stays white, wood stays wood.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, polished gold with strong warm highlights, a deep clear blue sky, low golden sunrise light coming from the east with long soft shadows, saturated rich colours, crisp fine detail, high dynamic range.

Figures: give them natural white linen cloth with real folds and natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless – no recognizable faces, do not add beards, do not turn anyone toward the camera. Priests are barefoot, in plain white linen ankle-length tunics and white linen turbans with the hair hidden; do not add or recolour sashes – keep each sash as it is in the render.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps – three round curved branches on each side of a central shaft – exactly as in the render. No statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: the Levites stand on the platform exactly as in the render – the same number, the same places – with their instruments (lyres, harps, cymbals) exactly as shown; do not add instruments and do not add people. Keep every face soft and featureless. The two priests with silver trumpets, if they are in the render, stay where they are.

Output aspect ratio 16:9, same framing as the render.
```

## 11. R14 – פנורמה – העזרה ממזרח: המזבח לפני האולם

- **מקום ברצף:** VR · תחנות 19–25 · **זמן:** בוקר
- **הרינדור לצירוף:** רינדור equirectangular חדש מהמודל: PANO_azara_east – עין אדם על ציר מזרח–מערב במזרח עזרת הכהנים, מרכז התמונה למערב (בקשה לסוכן א – T-1213)
- **מקור:** מידות ג,א; ג,ג; ג,ו; ד,ו–ז; ה,א; אבות ה,ה
- **שם הקובץ לתוצאה:** `GEMINI_R14_pano_azara.png`

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as an ultra-photorealistic, vivid, powerful, richly coloured cinematic photograph.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object – same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not add, remove, move, resize, rotate or redesign anything. Do not add ceilings, beams, columns, cornices, towers, battlements, windows, doors, furniture, vessels, people, animals, plants, buildings or landscape that are not in the render. Do not change any material into another: gold stays gold, copper stays copper, white marble stays white marble, the whitewashed altar stays white, wood stays wood.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, polished gold with strong warm highlights, a deep clear blue sky, low golden sunrise light coming from the east with long soft shadows, saturated rich colours, crisp fine detail, high dynamic range.

Figures: give them natural white linen cloth with real folds and natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless – no recognizable faces, do not add beards, do not turn anyone toward the camera. Priests are barefoot, in plain white linen ankle-length tunics and white linen turbans with the hair hidden; do not add or recolour sashes – keep each sash as it is in the render.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps – three round curved branches on each side of a central shaft – exactly as in the render. No statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: in the centre the altar stands directly in front of the gold-plated porch facade; the ramp on the south side is smooth with no steps; the copper laver stays where it is, between altar and porch, off the axis to the south; one straight vertical column of pale smoke rises from the altar high above the porch roof. Keep the court walls flat-topped, exactly as in the render.

The attached render is a full equirectangular 360 x 180 degree panorama. Output a full equirectangular panorama, aspect ratio exactly 2:1, covering the whole sphere from zenith to nadir, with the same horizon line and the same left-right wrap as the render – seamless at the side edges, no black bars, no fisheye circle, no cropping.
```

## 12. R15 – פנורמה – בתוך ההיכל: מנורה, שולחן ומזבח הזהב

- **מקום ברצף:** VR · תחנות 12, 15, 21, 22 · **זמן:** בהיכל
- **הרינדור לצירוף:** רינדור equirectangular חדש מהמודל: PANO_heichal – עין אדם באמצע ההיכל, מרכז התמונה למערב (בקשה לסוכן א – T-1213)
- **מקור:** מנחות צח,ב; רמב"ם בית הבחירה ג,יז; שמות כה,לא–מ; מידות ד,ז
- **שם הקובץ לתוצאה:** `GEMINI_R15_pano_heichal.png`

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as an ultra-photorealistic, vivid, powerful, richly coloured cinematic photograph.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object – same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not add, remove, move, resize, rotate or redesign anything. Do not add ceilings, beams, columns, cornices, towers, battlements, windows, doors, furniture, vessels, people, animals, plants, buildings or landscape that are not in the render. Do not change any material into another: gold stays gold, copper stays copper, white marble stays white marble, the whitewashed altar stays white, wood stays wood.

Change ONLY surface detail, light and atmosphere: this is the gold-plated interior of the Sanctuary, lit only by the lamp flames and by daylight entering through the open doorway behind the camera if the render shows it: deep polished gold walls with warm reflections, small steady golden lamp flames exactly where the render shows lit lamps (do not light a lamp that is unlit in the render, do not add lamps), soft warm glow, rich deep shadows, crisp fine detail, high dynamic range.

Figures: give them natural white linen cloth with real folds and natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless – no recognizable faces, do not add beards, do not turn anyone toward the camera. Priests are barefoot, in plain white linen ankle-length tunics and white linen turbans with the hair hidden; do not add or recolour sashes – keep each sash as it is in the render.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps – three round curved branches on each side of a central shaft – exactly as in the render. No statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: the lampstand stands on the south side, the table of the showbread on the north side and the small golden incense altar between them – all exactly where the render puts them, same sizes. The lampstand has exactly seven lamps on round curved branches. The loaves on the table keep their exact number and shape. The curtain at the west end stays closed and keeps exactly the colours and pattern it has in the render – do not add any figure or picture to it.

The attached render is a full equirectangular 360 x 180 degree panorama. Output a full equirectangular panorama, aspect ratio exactly 2:1, covering the whole sphere from zenith to nadir, with the same horizon line and the same left-right wrap as the render – seamless at the side edges, no black bars, no fisheye circle, no cropping.
```

---

## אפקטים לבנייה במודל (לסוכן א – T-1214)

כל מה שמבקשים כאן מן המחולל צריך להיבנות גם במודל, כדי שהפריים הנע בסרט והתמונה הצבועה יתאימו, וכדי שהמחולל יקבל רינדור שכבר יש בו האפקט במקום הנכון (ולא ימציא לו מקום). מוכנות ל-VR: חומרים סטנדרטיים (Principled), בלי לחסום ייצוא GLB; לרשום פוליגונים וגודל מרקם.

| # | אפקט לבנייה במודל | שוטים | הערה ומקור |
|---|---|---|---|
| 1 | אש המערכה הגדולה: להבות חיות וגחלים זוהרות (emission + הבהוב מונפש) | R04, R05, R09, R12, R14 (וגם R02) | ויקרא ו,ו ("אש תמיד תוקד על המזבח"); תמיד ב,ד–ה. ב-R02 המחולל הוסיף להבה שאינה במודל |
| 2 | גחלי המערכה השנייה (זוהר אדום-כתום, בלי להבה גבוהה) | R09 | תמיד ה,ה; רמב"ם תמידין ומוספין ב,ה |
| 3 | עמוד העשן: ישר, אנכי וצר, עולה מעל גג האולם (נפח או לוחות, נטייה עד 2 מעלות) | R05, R09, R12, R14 (וגם R03) | אבות ה,ה. ב-R03 המחולל עיבה את העמוד – במודל הוא דק וחיוור מדי (T-1196/T-1197) |
| 4 | חוט עשן דק בתרומת הדשן | R04 | תמיד א,ד |
| 5 | אור אש מהבהב על האבן ועל הבגדים (אור נקודתי מונפש, לילה) | R04, R05 | לפני עלות השחר – מקור האור היחיד |
| 6 | קרני אור נפחיות דרך פתח האולם ופתח ההיכל, ואבק מרחף | R07 (וגם R01) | מידות ג,ז (פתח האולם, בלי דלתות); אסתטי |
| 7 | להבות נרות המנורה: קטנות, יציבות, הבהוב עדין; מצב 5 מתוך 7 ו-7 מתוך 7 | R08, R10, R15 | תמיד ג,ט; רמב"ם תמידין ומוספין ו,ג–ד |
| 8 | עשן הקטורת: עמוד רך מעל מזבח הזהב, מתפשט תחת התקרה | R10, R15 | שמות ל,ז; תמיד ו,ג |
| 9 | חומר זהב לחזית האולם ולכתלי ההיכל: לוחות רקועים, חספוס משתנה, השתקפות חמה (בלי מסמרות בולטות – אין מקור) | R07, R08, R10, R11, R12, R14, R15 | מידות ד,א; ציפוי הזהב בחזית – כלל נעול. המחולל הוסיף מסמרות ב-R01 וב-R03 |
| 10 | בד פשתן לדמויות: קפלים ומרקם אריג, עור טבעי בידיים וברגליים; רוח קלה בשוליים | R11 וכל שוט עם דמויות קרובות (R03, R12, R13) | ב-R03 הדמויות נשארו בובתיות; רמב"ם כלי המקדש ח,א |
| 11 | שמי שחר ובוקר (HDRI רציף 360, בלי תפר): מעבר זהב-ורוד-כחול בעלות השחר; שמים נקיים בבוקר | R06, R14 | תמיד ג,ב; יומא כח,א. המחולל הוסיף עננים ב-R03 |
| 12 | ברק מתכת בכלי השיר והחצוצרות; כסף המחתה | R09, R13 | תמיד ז,ג; ערכין ב,ו; תמיד ה,ה |
| 13 | גזירי עץ ואפר התפוח: מרקם עץ מבוקע ואפר ממשי | R04, R05 (וגם R02) | תמיד ב,ב–ג |

## בדיקה אחרי כל הפקה

(א) התלכדות עם הרינדור – שום קיר, פתח, מעלה או כלי לא זז ולא נוסף; (ב) אותו מספר דמויות, אותו מקום ואותו כיוון; (ג) אין פנים מזוהות, אין זקן שנוסף; יחפים; (ד) אין דם ואין אדום חדש מלבד חוט הסקרא והאש; (ה) כבש חלק; קרנות מרובעות; (ו) מנורה 7 נרות בקנים עגולים, והנרות הדולקים – אלה שברינדור; (ז) חומר לא התחלף; (ח) זמן היום כמו ברינדור; (ט) בפנורמה – 2:1 בדיוק, כיסוי מלא, התפר מתחבר, קו האופק במקומו; (י) visual_qa ו-avnet_check; (יא) הבודק ההלכתי.

הערה: התמונות אינן נכנסות למאגר הציבורי – לדרייב בלבד (תיקייה 04).
