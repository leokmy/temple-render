# -*- coding: utf-8 -*-
"""T-198 (אישור מיכאל 9.12): הורדת לשון המקורות (עברית) מספריא לאימות ציטוטים – רץ בחוות (GitHub Actions), כי ספריא חסומה מן המכולה.
פלט: data/texts/<ספר>.json = {"chapters": {"1": [...]}} (מקרא/משנה/רמב"ם) או {"dafs": {"2a": [...]}} (גמרא); versions = שם הגרסה והרישיון."""
import json, os, re, sys, time, urllib.request, urllib.parse
BOOKS = ['Mishnah_Middot', 'Mishnah_Tamid', 'Mishnah_Yoma', 'Mishnah_Zevachim', 'Mishnah_Menachot', 'Mishnah_Arakhin',
         'Mishnah_Sukkah', 'Mishnah_Shekalim', 'Pirkei_Avot', 'Mishnah_Kelim', 'Mishnah_Megillah',
         'Mishneh_Torah,_The_Chosen_Temple', 'Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein',
         'Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings', 'Mishneh_Torah,_Service_on_the_Day_of_Atonement',
         'Exodus', 'Leviticus', 'Numbers', 'Psalms', 'II_Chronicles',
         # T-198 (סוכן ג, לילה כא): ספרים שמצוטטים בערכים ולא היו ברשימה
         'Deuteronomy', 'I_Kings', 'Ezekiel', 'I_Chronicles', 'Mishnah_Berakhot', 'Mishnah_Pesachim', 'Mishnah_Sotah',
         'Mishnah_Eduyot', 'Mishnah_Rosh_Hashanah', 'Mishneh_Torah,_Entering_the_Sanctuary', 'Mishneh_Torah,_Sacrificial_Procedure',
         # סוכן ג, לילה כב: ספרים שמצוטטים בערכים ועדיין "אין טקסט"
         'Isaiah', 'I_Samuel', 'Job', 'Lamentations',
         # T-481 (סוכן ג, לילה כג): הלכות תפילה ונשיאת כפיים (פרק יד – ברכת כהנים במקדש) והלכות פסולי המוקדשין
         'Mishneh_Torah,_Prayer_and_the_Priestly_Blessing', 'Mishneh_Torah,_Disqualified_Offerings',
         # T-501 (סוכן ג, לילה כד): ספרים שיש להם מיפוי ב-verify_quote ואין להם קובץ
         'Mishnah_Chagigah', 'Mishnah_Taanit', 'Mishnah_Meilah', 'Mishnah_Parah', 'Mishnah_Chullin', 'Mishnah_Bekhorot',
         'Mishnah_Kinnim', 'Mishnah_Avodah_Zarah', 'Genesis', 'II_Kings', 'Jeremiah', 'II_Samuel', 'Malachi', 'Ezra', 'Nehemiah',
         'Joel', 'Proverbs',
         # T-500 (סוכן ג, לילה כד): מפרשי מידות ג,ו ובית הבחירה ו,ד – רק נוסח פתוח (get מדלג על Copyright)
         'Bartenura_on_Mishnah_Middot', 'Tosafot_Yom_Tov_on_Mishnah_Middot', 'Rambam_on_Mishnah_Middot',
         'Kesef_Mishneh_on_Mishneh_Torah,_The_Chosen_Temple', 'Radbaz_on_Mishneh_Torah,_The_Chosen_Temple',
         # T-556 (סוכן ג, לילה כו): משנה שבת – "מאחיזין את האור במדורת בית המוקד" (שבת א,יא)
         'Mishnah_Shabbat',
         # T-641 (סוכן ג, לילה לא): ברטנורא על תמיד ושקלים, רמב"ם הלכות סנהדרין, רש"י על במדבר, ספרי במדבר
         'Bartenura_on_Mishnah_Tamid', 'Bartenura_on_Mishnah_Shekalim',
         'Mishneh_Torah,_The_Sanhedrin_and_the_Penalties_within_their_Jurisdiction', 'Rashi_on_Numbers', 'Sifrei_Bamidbar',
         # T-654 / T-657 / T-645 (סוכן ג, לילה לב): תפארת ישראל המלא על תמיד ושקלים; רש"י ורמב"ן על שמות; נושאי הכלים על תמידין ומוספין
         'Yachin_on_Mishnah_Tamid', 'Boaz_on_Mishnah_Tamid', 'Yachin_on_Mishnah_Shekalim', 'Rashi_on_Exodus', 'Ramban_on_Exodus',
         'Kesef_Mishneh_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings', 'Lechem_Mishneh_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings',
         # T-686 / T-685 / T-675 (סוכן ג, לילה לג): פירוש המשניות לרמב"ם ותוספות יום טוב על תמיד (רק נוסח פתוח)
         'Rambam_on_Mishnah_Tamid', 'Tosafot_Yom_Tov_on_Mishnah_Tamid',
         # T-735 / T-737 (סוכן ג, לילה לה): מפרשים ל"לא אומת" שנשארו; כסף משנה על עבודת יוה"כ ועל מעשה הקרבנות
         'Bartenura_on_Mishnah_Avot', 'Tosafot_Yom_Tov_on_Mishnah_Yoma', 'Bartenura_on_Mishnah_Yoma',
         'Kesef_Mishneh_on_Mishneh_Torah,_Service_on_the_Day_of_Atonement', 'Kesef_Mishneh_on_Mishneh_Torah,_Sacrificial_Procedure',
         # T-755 / T-758 (סוכן ג, לילה לו): תוי"ט על אבות (עשרה ניסים); תפארת ישראל על מידות (נוסח הצפון והדרום בלשכות) ועל יומא
         'Tosafot_Yom_Tov_on_Pirkei_Avot', 'Yachin_on_Mishnah_Middot', 'Boaz_on_Mishnah_Middot', 'Yachin_on_Mishnah_Yoma',
         # T-779 (סוכן ד, לילה לז): שמחת בית השואבה – רמב"ם הלכות שופר וסוכה ולולב (ח,יב–טו) ומפרשי משנה סוכה
         'Mishneh_Torah,_Shofar,_Sukkah_and_Lulav', 'Bartenura_on_Mishnah_Sukkah', 'Tosafot_Yom_Tov_on_Mishnah_Sukkah', 'Rambam_on_Mishnah_Sukkah', 'Yachin_on_Mishnah_Sukkah',
         # T-797 (סוכן ג, לילה לח): "לא אומת" שנשארו – ברטנורא זבחים (kevesh), משנה בבא קמא ז,ז (kriat_hagever), ירושלמי סוכה ה,א ובראשית רבה ע,ח
         # (ezrat_nashim – סגולה), משנה למלך על תמידין ומוספין ועל מעשה הקרבנות (minchat_chavitin), ברטנורא ותוי"ט על מנחות
         'Bartenura_on_Mishnah_Zevachim', 'Mishnah_Bava_Kamma', 'Jerusalem_Talmud_Sukkah', 'Bereshit_Rabbah',
         'Mishneh_LaMelech_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings',
         'Mishneh_LaMelech_on_Mishneh_Torah,_Sacrificial_Procedure', 'Bartenura_on_Mishnah_Menachot',
         # T-817 (סוכן ג, לילה לט): רש"י על יחזקאל (shaar_haheichal chain/13 – "של חוליות"), פיה"מ ערכין (magrefa),
         # טור ובית יוסף או"ח (סימן מח – סדר המערכה; shir_shel_yom), משנה למלך על כלי המקדש ופסולי המוקדשין (ספק החביתין)
         'Rashi_on_Ezekiel', 'Rambam_on_Mishnah_Arakhin', 'Tur,_Orach_Chayim', 'Beit_Yosef,_Orach_Chayim',
         'Mishneh_LaMelech_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein',
         'Mishneh_LaMelech_on_Mishneh_Torah,_Disqualified_Offerings',
         # T-817 (סוכן ג, לילה לט, ריצה שנייה): ירושלמי יומא ג,א (barkai – "להזכיר זכות אבות" בחברון)
         'Jerusalem_Talmud_Yoma',
         # T-893 (סוכן ג, לילה מב): רש"י ויקרא ו,ד – הוצאת הדשן (משנה למלך תמידין ומוספין ב,יג)
         'Rashi_on_Leviticus',
         # T-916 (סוכן ג, לילה מג): ירושלמי חגיגה פ"ג – 93 האזכרות ור' חונא (hashkaat_hatamid; ברטנורא ותוי"ט תמיד ג,ד)
         'Jerusalem_Talmud_Chagigah',
         # T-945 (סוכן ג, לילה מד): הלכות איסורי מזבח (פרק ב – המומים; bikur_hatamid)
         'Mishneh_Torah,_Things_Forbidden_on_the_Altar',
         # T-1029 (סוכן ג, לילה מז): טומאת שורפי הפרים – הלכות פרה אדומה, שאר אבות הטומאות, ופיה"מ זבחים/יומא/פרה
         'Mishneh_Torah,_Red_Heifer', 'Mishneh_Torah,_Other_Sources_of_Impurity', 'Kesef_Mishneh_on_Mishneh_Torah,_Red_Heifer',
         'Rambam_on_Mishnah_Zevachim', 'Rambam_on_Mishnah_Yoma', 'Rambam_on_Mishnah_Parah',
         # T-1126 (סוכן ג, תחנה 2): ירושלמי שקלים (ה,א – הממונים; בן גבר)
         'Jerusalem_Talmud_Shekalim',
         # T-1134 (סוכן ג, תחנה 3): כסף משנה ורדב"ז על כלי המקדש (ג,ג – המנגנים והצוערים)
         'Kesef_Mishneh_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein',
         'Radbaz_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein',
         # T-1097 (סוכן ג, תחנה 4): פיה"מ שקלים (ה,א – הממונים) והשגות הראב"ד על פרה אדומה
         'Rambam_on_Mishnah_Shekalim', 'Hasagot_HaRaavad_on_Mishneh_Torah,_Red_Heifer',
         # T-1169 (סוכן ג, תחנה 4): הרדב"ז על ספר עבודה נמצא בספריא בתוך "פירוש מהר"י קורקוס ורדב"ז" (מהדורת פרידברג, נחלת הכלל) –
         # הקובץ נקרא בשמו בספריא, כדי שדברי מהר"י קורקוס לא ייוחסו לרדב"ז
         'Commentary_of_Mahari_Kurkus_and_Radbaz_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein',
         'Commentary_of_Mahari_Kurkus_and_Radbaz_on_Mishneh_Torah,_The_Chosen_Temple',
         # T-1341 / T-1285 / T-1323 / T-1315 (סוכן ג, תחנה 8): ברכת כהנים במקדש (מפרשי סוטה ז,ו; כסף משנה תפילה יד), השגות הראב"ד
         # לכלי המקדש (ו – המעמדות), תוי"ט שקלים (ח,ח), כסף משנה איסורי מזבח (ה – המלח), רמב"ם הלכות סוטה (ג,י – לוח השיש בהיכל),
         # רש"י ורד"ק למלכים א (ו – רצפת בית ראשון). השם במאגר "Mishneh_Torah,_Sotah"; בספריא "Woman Suspected of Infidelity"
         'Rambam_on_Mishnah_Sotah', 'Tosafot_Yom_Tov_on_Mishnah_Sotah', 'Bartenura_on_Mishnah_Sotah', 'Yachin_on_Mishnah_Sotah',
         'Kesef_Mishneh_on_Mishneh_Torah,_Prayer_and_the_Priestly_Blessing',
         'Hasagot_HaRaavad_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein',
         'Tosafot_Yom_Tov_on_Mishnah_Shekalim', 'Kesef_Mishneh_on_Mishneh_Torah,_Things_Forbidden_on_the_Altar',
         'Mishneh_Torah,_Sotah', 'Rashi_on_I_Kings', 'Radak_on_I_Kings',
         # סוכן ג, תחנה 9 (data/decision_kisui_rosh.md): רמב"ם הלכות דעות (ה,ו – כיסוי הראש של תלמיד חכם)
         'Mishneh_Torah,_Human_Dispositions',
         # T-1429 / T-1433 (סוכן ג, תחנה 11): משנה נדרים (ג,ח – "נדרים ג,ח" כמשנה), משנה סנהדרין (י,א – ההוגה את השם באותיותיו).
         # לחם משנה על כלי המקדש – אינו בספריא (13.12.2026: "Could not find title"; בקישורי כלי המקדש ח אין Lechem Mishneh –
         # יש כסף משנה, משנה למלך, מהר"י קורקוס ורדב"ז, השגות הראב"ד, קרית ספר, הר המוריה, מעשה רוקח) – ולכן אינו ברשימה
         'Mishnah_Nedarim', 'Mishnah_Sanhedrin',
         # סוכן ג, תחנה 14: השגות הראב"ד על בית הבחירה (ד,ה – "שלא היה שם כותל לאולם כלל"; חזית האולם) – ToratEmet, נחלת הכלל;
         # מלאכת שלמה על מידות ותמיד (ד,ב – "שער הגדול נקרא פתחו של היכל"; ג,ז; תמיד ג,ז; ז,ב) – משניות דפוס ראם וילנא 1913, נחלת הכלל.
         # בספריא השם "Melekhet Shelomoh"; הקובץ במאגר בשם Melekhet_Shlomo_on_* (כך verify_quote מחפש אותו)
         'Hasagot_HaRaavad_on_Mishneh_Torah,_The_Chosen_Temple', 'Melekhet_Shlomo_on_Mishnah_Middot', 'Melekhet_Shlomo_on_Mishnah_Tamid']
# T-481: שם הקובץ במאגר ← שמות אפשריים בספריא (השם "Entering the Sanctuary" אינו קיים בספריא, ולכן יצא קובץ ריק)
ALIAS = {'Hasagot_HaRaavad_on_Mishneh_Torah,_The_Chosen_Temple': ['Hasagot_HaRaavad_on_Mishneh_Torah,_The_Chosen_Temple',
                                                                   "Hasagot_HaRa'avad_on_Mishneh_Torah,_The_Chosen_Temple"],   # תחנה 14
         'Melekhet_Shlomo_on_Mishnah_Middot': ['Melekhet_Shelomoh_on_Mishnah_Middot', 'Melekhet_Shlomo_on_Mishnah_Middot'],
         'Melekhet_Shlomo_on_Mishnah_Tamid': ['Melekhet_Shelomoh_on_Mishnah_Tamid', 'Melekhet_Shlomo_on_Mishnah_Tamid'],
         'Mishneh_Torah,_Sotah': ['Mishneh_Torah,_Woman_Suspected_of_Infidelity', 'Mishneh_Torah,_Sotah'],   # T-1315 (תחנה 8)
         'Kesef_Mishneh_on_Mishneh_Torah,_Prayer_and_the_Priestly_Blessing': ['Kessef_Mishneh_on_Mishneh_Torah,_Prayer_and_the_Priestly_Blessing',
                                                                           'Kesef_Mishneh_on_Mishneh_Torah,_Prayer_and_the_Priestly_Blessing'],
         'Kesef_Mishneh_on_Mishneh_Torah,_Things_Forbidden_on_the_Altar': ['Kessef_Mishneh_on_Mishneh_Torah,_Things_Forbidden_on_the_Altar',
                                                                        'Kesef_Mishneh_on_Mishneh_Torah,_Things_Forbidden_on_the_Altar'],
         'Hasagot_HaRaavad_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein': [
             'Hasagot_HaRaavad_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein',
             "Hasagot_HaRa'avad_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein"],
         'Hasagot_HaRaavad_on_Mishneh_Torah,_Red_Heifer': ["Hasagot_HaRa'avad_on_Mishneh_Torah,_Red_Heifer", 'Hasagot_HaRaavad_on_Mishneh_Torah,_Red_Heifer'],   # T-1097 (תחנה 4)
         'Mishneh_Torah,_Other_Sources_of_Impurity': ['Mishneh_Torah,_Other_Sources_of_Impurity', 'Mishneh_Torah,_Other_Sources_of_Defilement',
                                                     'Mishneh_Torah,_Other_Fathers_of_Impurity', 'Mishneh_Torah,_Shaar_Avot_HaTumot'],
         'Mishneh_Torah,_Red_Heifer': ['Mishneh_Torah,_Red_Heifer', 'Mishneh_Torah,_Parah_Adumah'],
         'Kesef_Mishneh_on_Mishneh_Torah,_Red_Heifer': ['Kessef_Mishneh_on_Mishneh_Torah,_Red_Heifer', 'Kesef_Mishneh_on_Mishneh_Torah,_Red_Heifer'],
         'Tur,_Orach_Chayim': ['Tur,_Orach_Chayim', 'Tur,_Orach_Chaim'],
         # T-1134 (סוכן ג, תחנה 3)
         'Kesef_Mishneh_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein': ['Kessef_Mishneh_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein', 'Kesef_Mishneh_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_who_Serve_Therein',
                                  'Kessef_Mishneh_on_Mishneh_Torah,_Vessels_of_the_Sanctuary_and_Those_Who_Serve_Therein'],
         # T-945 (סוכן ג, לילה מד)
         'Mishneh_Torah,_Things_Forbidden_on_the_Altar': ['Mishneh_Torah,_Things_Forbidden_on_the_Altar', 'Mishneh_Torah,_Forbidden_Things_on_the_Altar',
                                                         'Mishneh_Torah,_Things_Forbidden_on_the_Alter'],
         'Beit_Yosef,_Orach_Chayim': ['Beit_Yosef,_Orach_Chayim', 'Beit_Yosef,_Orach_Chaim'],
         'Bereshit_Rabbah': ['Bereshit_Rabbah', 'Genesis_Rabbah'],
         'Mishneh_LaMelech_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings': [
             'Mishneh_LaMelech_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings', 'Mishneh_LaMelech_on_Mishneh_Torah,_Daily_Offerings'],
         'Mishneh_LaMelech_on_Mishneh_Torah,_Sacrificial_Procedure': ['Mishneh_LaMelech_on_Mishneh_Torah,_Sacrificial_Procedure'],
         'Mishneh_Torah,_Shofar,_Sukkah_and_Lulav': ['Mishneh_Torah,_Shofar,_Sukkah_and_Lulav', 'Mishneh_Torah,_Shofar,_Sukkah,_and_Lulav'],
         'Tosafot_Yom_Tov_on_Pirkei_Avot': ['Tosafot_Yom_Tov_on_Pirkei_Avot', 'Tosafot_Yom_Tov_on_Mishnah_Avot'],
         'Bartenura_on_Mishnah_Avot': ['Bartenura_on_Pirkei_Avot', 'Bartenura_on_Mishnah_Avot'],
         'Kesef_Mishneh_on_Mishneh_Torah,_Service_on_the_Day_of_Atonement': ['Kessef_Mishneh_on_Mishneh_Torah,_Service_on_the_Day_of_Atonement',
                                                                          'Kesef_Mishneh_on_Mishneh_Torah,_Service_on_the_Day_of_Atonement'],
         'Kesef_Mishneh_on_Mishneh_Torah,_Sacrificial_Procedure': ['Kessef_Mishneh_on_Mishneh_Torah,_Sacrificial_Procedure',
                                                                  'Kesef_Mishneh_on_Mishneh_Torah,_Sacrificial_Procedure'],
         'Mishneh_Torah,_The_Sanhedrin_and_the_Penalties_within_their_Jurisdiction': [
             'Mishneh_Torah,_The_Sanhedrin_and_the_Penalties_within_their_Jurisdiction', 'Mishneh_Torah,_The_Sanhedrin_and_the_Penalties_within_Their_Jurisdiction',
             'Mishneh_Torah,_Sanhedrin_and_the_Penalties_within_their_Jurisdiction', 'Mishneh_Torah,_Sanhedrin'],
         'Sifrei_Bamidbar': ['Sifrei_Bamidbar', 'Sifrei_Numbers', 'Sifre_Bamidbar'],
         'Mishneh_Torah,_Entering_the_Sanctuary': ['Mishneh_Torah,_Admission_into_the_Sanctuary', 'Mishneh_Torah,_Entering_the_Sanctuary',
                                                   'Mishneh_Torah,_Entrance_into_the_Sanctuary'],
         'Mishneh_Torah,_Prayer_and_the_Priestly_Blessing': ['Mishneh_Torah,_Prayer_and_the_Priestly_Blessing', 'Mishneh_Torah,_Prayer_and_Priestly_Blessing'],
         'Kesef_Mishneh_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings': ['Kessef_Mishneh_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings',
                                                                                 'Kesef_Mishneh_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings'],
         'Kesef_Mishneh_on_Mishneh_Torah,_The_Chosen_Temple': ['Kessef_Mishneh_on_Mishneh_Torah,_The_Chosen_Temple',
                                                               'Kesef_Mishneh_on_Mishneh_Torah,_The_Chosen_Temple'],
         'Mishneh_Torah,_Disqualified_Offerings': ['Mishneh_Torah,_Sacrifices_Rendered_Unfit', 'Mishneh_Torah,_Disqualified_Offerings',
                                                   'Mishneh_Torah,_Offerings_Rendered_Unfit']}
TALMUD = ['Yoma', 'Tamid', 'Zevachim', 'Menachot', 'Arakhin', 'Sukkah', 'Megillah', 'Berakhot', 'Rosh_Hashanah', 'Pesachim', 'Sotah', 'Taanit',
          # T-501 (לילה כד)
          'Chagigah', 'Shabbat', 'Chullin', 'Meilah', 'Avodah_Zarah',
          # T-623 (סוכן ג, לילה ל): סנהדרין כו,א – "טלטולא דגברא" (ישעיה כב,יז)
          'Sanhedrin',
          # T-688 / T-686 / T-675 (סוכן ג, לילה לג): מפרשי הבבלי כספרים מלאים לפי דף – רש"י זבחים ויומא, תוספות סוכה, רש"י תמיד ומנחות
          'Rashi_on_Zevachim', 'Rashi_on_Yoma', 'Tosafot_on_Sukkah', 'Commentary_of_the_Rosh_on_Tamid', 'Rashi_on_Menachot',
          # T-755 (סוכן ג, לילה לו): תוספות על יומא (עשרה ניסים, הגורלות)
          'Tosafot_on_Yoma',
          # T-755 (סוכן ג, לילה לו): כריתות ו,א–ב – ברייתא פיטום הקטורת (ketoret chain/8)
          'Keritot',
          # T-797 (סוכן ג, לילה לח): רש"י ותוספות ערכין (magrefa notes/3), יבמות ז,ב ותוספות שם (shaar_nikanor)
          'Rashi_on_Arakhin', 'Tosafot_on_Arakhin', 'Yevamot', 'Tosafot_on_Yevamot',
          # T-817 (סוכן ג, לילה לט): רש"י שבת כב,ב (hatavat_hanerot – נר מערבי)
          'Rashi_on_Shabbat',
          # T-817 (סוכן ג, לילה לט, ריצה שנייה): עירובין ג,ב–ד,א (ama chain/5 – משנת כלים בסוגיית שיעורי אמה)
          'Eruvin',
          # T-893 (סוכן ג, לילה מב): חולין צ,ב ורש"י שם – הוצאת הדשן (גיד הנשה)
          'Rashi_on_Chullin',
          # T-916 (סוכן ג, לילה מג): ביצה מ,א – השקאת הבהמה סמוך לשחיטה (פיה"מ ויכין תמיד ג,ד)
          'Beitzah',
          # T-983 (סוכן ג, לילה מה): תוספות מנחות צד,א ("אי אפשר לברר…") – עד עכשיו רק דרך לחם משנה תמידין ומוספין ה,ח
          'Tosafot_on_Menachot',
          # T-1212(א) (סוכן ג, תחנה 5): חידושי הריטב"א ליומא (כב,א; כו,א) – לציטוט ממקורו בערכים payis ו-shnei_gizrei_etzim
          'Ritva_on_Yoma',
          # T-1248 (סוכן ג, תחנה 6): תוספות זבחים (נא,א; נג,ב) – "תן יסוד למזבחה של עולה", מחלוקת רב ושמואל (zrikat_dam_hatamid)
          'Tosafot_on_Zevachim',
          # T-1285 / T-1323 / T-1341 (סוכן ג, תחנה 8): רש"י פסחים (פב,א – הטמאים בשער המזרח), תענית (כו–כז – המעמדות),
          # סוכה (נד,ב – האיברים על הכבש), סוטה (לח,א – נשיאת כפיים במקדש)
          'Rashi_on_Pesachim', 'Rashi_on_Taanit', 'Rashi_on_Sukkah', 'Rashi_on_Sotah',
          # סוכן ג, תחנה 9 (data/decision_kisui_rosh.md): קידושין לא,א – רב הונא בריה דרב יהושע וכיסוי הראש
          'Kiddushin',
          # T-1393 (סוכן ג, תחנה 10): נדרים ל,ב – "אנשים זימנין דמיכסו רישייהו וזימנין דמגלו רישייהו" (decision_kisui_rosh, פרק ישראלים)
          'Nedarim',
          # T-1429 / T-1433 (סוכן ג, תחנה 11): ר"ן ורש"י (המיוחס) על נדרים (ל,ב – כיסוי הראש), תוספות סוטה (לח,א – השם המפורש במקדש)
          'Ran_on_Nedarim', 'Rashi_on_Nedarim', 'Tosafot_on_Sotah',
          # T-1492 / T-1471 (סוכן ג, תחנה 12): כתובות (קו,א – שלוש עשרה פרוכות, אורגות הפרוכות) ורש"י שם; הוריות (יג,א – סדר הקדימה: סגן, משוח מלחמה)
          'Ketubot', 'Rashi_on_Ketubot', 'Horayot', 'Rashi_on_Horayot']
# T-913 (סוכן ג, לילה מג): Rashi_on_Tamid לא הורד מעולם – השם בספריא שונה. מנסים שמות חלופיים, ואם כולם ריקים –
# מחפשים בקישורים של תמיד כח,ב/כו,א את הפירוש שעל הבבלי (index_title) ומתעדים ב-data/texts/links_diag_tamid.json.
# T-944 (סוכן ג, לילה מד): הקובץ נקרא מעתה בשמו בספריא – Commentary_of_the_Rosh_on_Tamid ("המפרש" על תמיד, דפוס וילנא),
# כדי שהשם במאגר לא ייחס אותו לרש"י. verify_quote קורא את השם החדש (ואת הישן כגיבוי).
TALIAS = {'Commentary_of_the_Rosh_on_Tamid': ['Commentary_of_the_Rosh_on_Tamid', 'Rashi_on_Tamid']}
TLINK = {'Commentary_of_the_Rosh_on_Tamid': (['Tamid.28b', 'Tamid.26a', 'Tamid.29a'], ['Rashi', 'רש"י', 'Commentary', 'פירוש', 'מפרש', 'Rosh'])}
START = {'Tamid': 25, 'Meilah': 15, 'Commentary_of_the_Rosh_on_Tamid': 25}   # בבלי תמיד מתחיל בדף כה,ב (סבב לילה כא: בלי זה הקובץ ריק)
# תחנה 14 (סוכן ג): שם לקוח כללי – שם הפרויקט אינו נשלח לשירות חיצוני
UA = 'Mozilla/5.0 (texts-fetch)'
OUT = 'data/texts'; os.makedirs(OUT, exist_ok=True)
# לילה כא (סוכן ג): ברירת המחדל של ספריא למשנה היא "Kehati Mishna" – Copyright; המאגר ציבורי, ולכן רק נוסח פתוח:
OPEN_HE = ['Torat Emet 357', 'Mishnah, ed. Romm, Vilna 1913', 'Torat Emet 363', 'Miqra according to the Masorah']
def get(ref):
    j = get1(ref)
    if j and j.get('heLicense') == 'Copyright':
        for v in OPEN_HE:
            k = get1(ref, v)
            if k and k.get('he') and k.get('heLicense') != 'Copyright': return k
        print('אין נוסח פתוח', ref, file=sys.stderr); return None
    return j
def get1(ref, version=None):
    u = 'https://www.sefaria.org/api/texts/' + urllib.parse.quote(ref) + ('/he/' + urllib.parse.quote(version.replace(' ', '_')) if version else '') + '?lang=he&context=0&pad=0&commentary=0'
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60) as r:
                return json.load(r)
        except Exception as e:
            if k == 3: print('נכשל', ref, e, file=sys.stderr); return None
            time.sleep(3 * (k + 1))
def clean(s):
    if isinstance(s, list): return [clean(x) for x in s]   # מפרשים: רשימה בתוך רשימה
    # T-1169 (תחנה 4): הערות שוליים של המהדיר (מהדורת פרידברג) אינן לשון המפרש – מוסרות, כדי שלא יקטעו ציטוט ולא ייוחסו לו
    if isinstance(s, str): s = re.sub(r'<sup[^>]*footnote-marker[^>]*>.*?</sup>\s*<i[^>]*class="footnote"[^>]*>.*?</i>', '', s, flags=re.S)
    return re.sub(r'<[^>]+>', '', s) if isinstance(s, str) else s
def ver(d, j):
    v = [j.get('heVersionTitle'), j.get('heLicense')]
    if v[0] and v not in d['versions']: d['versions'].append(v)
only = set(sys.argv[1:])
for b in BOOKS:
    if only and b not in only: continue
    for src in ALIAS.get(b, [b]):
        d = {'ref': src, 'chapters': {}, 'versions': []}; ch = 1; miss = 0
        # T-1097 (תחנה 4): במפרש (השגות הראב"ד, מהר"י קורקוס ורדב"ז) יש פרקים בלי שום דיבור – מדלגים עליהם (עד 5 רצופים)
        # ולא עוצרים בפרק הריק הראשון; בספר רגיל – כמו קודם (עצירה בפרק הראשון שאינו קיים)
        gaps = 5 if '_on_' in src else 0
        while ch < 200:
            j = get(f'{src}.{ch}')
            if not j or not j.get('he'):
                miss += 1; ch += 1
                if miss > gaps: break
                continue
            miss = 0
            he = j['he'] if isinstance(j['he'], list) else [j['he']]
            d['chapters'][str(ch)] = [clean(x) for x in he]; ver(d, j); ch += 1; time.sleep(0.4)
        if d['chapters']: break
        print('אין טקסט בשם', src, file=sys.stderr)
    if not d['chapters']: print('ריק – לא נכתב', b, file=sys.stderr); continue
    json.dump(d, open(f'{OUT}/{b}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(b, len(d['chapters']))
def links_titles(base):
    try:
        with urllib.request.urlopen(urllib.request.Request('https://www.sefaria.org/api/links/' + urllib.parse.quote(base) + '?with_text=0',
                                                           headers={'User-Agent': UA}), timeout=60) as r: L = json.load(r)
    except Exception as e:
        return {'error': str(e)}
    if not isinstance(L, list): return {'error': str(L)[:200]}
    return {'commentaries': sorted({str(l.get('index_title')) for l in L if l.get('category') in ('Commentary', 'Talmud', 'Mishnah') or 'on' in str(l.get('index_title'))}),
            'refs': sorted({str(l.get('ref')) for l in L})[:80]}
def fetch_talmud(src, b):
    d = {'ref': src, 'dafs': {}, 'versions': []}; miss = 0; n = START.get(b, 2)
    # T-1244 (סוכן ג, תחנה 6): במפרש על הבבלי יש רצפי עמודים בלי שום דיבור – עוצרים רק אחרי 12 עמודים ריקים רצופים
    # (6 דפים), לא אחרי 4; בגמרא עצמה – כמו קודם
    lim = 12 if '_on_' in src else 4
    while miss < lim and n < 200:
        for s in 'ab':
            j = get(f'{src}.{n}{s}')
            if not j or not j.get('he'): miss += 1; continue
            miss = 0; d['dafs'][f'{n}{s}'] = [clean(x) for x in j['he']]; ver(d, j); time.sleep(0.4)
        n += 1
    return d
for b in TALMUD:
    if only and b not in only: continue
    for src in TALIAS.get(b, [b]):
        d = fetch_talmud(src, b)
        if d['dafs']: break
        print('אין טקסט בשם', src, file=sys.stderr)
    if not d['dafs'] and b in TLINK:
        bases, keys = TLINK[b]; diag = {}
        for base in bases:
            diag[base] = links_titles(base)
        cands = sorted({t for v in diag.values() for t in v.get('commentaries', []) if any(k in t for k in keys) and 'Tamid' in t})
        diag['_candidates'] = cands
        for c in cands:
            d = fetch_talmud(c.replace(' ', '_'), b)
            if d['dafs']: diag['_used'] = c; break
        json.dump(diag, open(f'{OUT}/links_diag_tamid.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not d['dafs']: print('ריק – לא נכתב', b, file=sys.stderr); continue
    json.dump(d, open(f'{OUT}/{b}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(b, len(d['dafs']))

# T-500 (סוכן ג, לילה כד): כל הנוסחים העבריים שבספריא להלכה אחת (בדיקת שינויי נוסח). נוסח מוגן – רק חלון של עד 25 מילים סביב מילת המפתח.
VARIANTS = {'Mishneh_Torah,_The_Chosen_Temple.6.4': 'שלחה', 'Mishneh_Torah,_The_Chosen_Temple.6.3': 'שלחה'}
NIQ = re.compile(r'[\u0591-\u05C7]')
def window(txt, key, n=12):
    w = clean(txt).split(); k = [i for i, x in enumerate(w) if key in NIQ.sub('', x)]
    if not k: return ' '.join(w[:25])
    return ' '.join(w[max(0, k[0] - n):k[0] + n])
if not only or 'variants' in only:
    out = {}
    for ref, key in VARIANTS.items():
        u = 'https://www.sefaria.org/api/v3/texts/' + urllib.parse.quote(ref) + '?version=hebrew%7Call'
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60) as r: j = json.load(r)
        except Exception as e:
            print('נכשל', ref, e, file=sys.stderr); continue
        vs = []
        for v in j.get('versions', []):
            if v.get('actualLanguage', v.get('language')) != 'he': continue
            t = v.get('text'); t = flat_t = (' '.join(t) if isinstance(t, list) else t) or ''
            lic = v.get('license')
            vs.append({'versionTitle': v.get('versionTitle'), 'license': lic, 'source': v.get('versionSource'),
                       'text': clean(t) if lic and lic != 'Copyright' else window(t, key), 'window_only': not (lic and lic != 'Copyright')})
        out[ref] = vs
    json.dump(out, open(f'{OUT}/variants.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('variants', {k: len(v) for k, v in out.items()})

# T-399 (סוכן ג, לילה כד): מראי מקום בודדים (פרשנים, טור, דף בודד) – לאימות שורות "לא אומת" בשרשראות הערכים.
# פלט: data/texts/single_refs.json = {ref: {"he": ..., "version": ..., "license": ...}}; נוסח מוגן – לא נשמר (רק סימון).
SINGLE = ['Tur,_Orach_Chayim.48', 'Rashi_on_Exodus.28.4', 'Eruvin.46b', 'Rashi_on_Yoma.12b',
          'Rambam_on_Mishnah_Middot.2.3', 'Rambam_on_Mishnah_Middot.3.6', 'Bartenura_on_Mishnah_Middot.3.6',
          'Tosafot_Yom_Tov_on_Mishnah_Middot.3.6', 'Kessef_Mishneh_on_Mishneh_Torah,_The_Chosen_Temple.6.4',
          # T-570–T-573 (סוכן ג, לילה כז): בניין הורדוס (heichal), קומת אדם (M111), טעם ביטול עשרת הדברים, אבן משכית (hishtachavaya)
          'Bava_Batra.3b', 'Bava_Batra.4a', 'Eruvin.48a', 'Rashi_on_Berakhot.12a',
          'Mishneh_Torah,_Foreign_Worship_and_Customs_of_the_Nations.6', 'Mishneh_Torah,_Prayer_and_the_Priestly_Blessing.5',
          # T-623 (סוכן ג, לילה ל): "טלטלה גבר" (ישעיה כב,יז) אינו ביומא כ,ב–כא,א – הדרשה בסנהדרין כו,א; ורש"י על יומא כ,ב ומה,א (T-619)
          'Sanhedrin.26a', 'Sanhedrin.26b', 'Rashi_on_Isaiah.22.17', 'Rashi_on_Yoma.20b', 'Rashi_on_Yoma.45a', 'Rashi_on_Sanhedrin.26a',
          # T-641 (סוכן ג, לילה לא): תפארת ישראל (יכין/בועז) על תמיד א,ג; שקלים ו,ד; תמיד ז,ג; רש"י במדבר ח,ב; ספרי פיסקא נט–ס
          'Yachin_on_Mishnah_Tamid.1.3', 'Boaz_on_Mishnah_Tamid.1.3', 'Yachin_on_Mishnah_Shekalim.6.4', 'Yachin_on_Mishnah_Tamid.7.3',
          'Yachin_on_Mishnah_Tamid.3.9', 'Rashi_on_Numbers.8.2', 'Sifrei_Bamidbar.59', 'Sifrei_Bamidbar.60', 'Rashi_on_Yoma.24a', 'Rashi_on_Yoma.26b',
          # T-641 (לילה לא, ריצה שנייה): נושאי הכלים על תמידין ומוספין ד,ו; ד,ח (payis chain/20) ועל סנהדרין יד; ברטנורא יומא ב,ה
          'Kessef_Mishneh_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.4.6', 'Kessef_Mishneh_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.4.8', 'Radbaz_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.4.6', 'Radbaz_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.4.8', 'Mishneh_LaMelech_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.4.6', 'Mishneh_LaMelech_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.4.8', 'Lechem_Mishneh_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.4.6', 'Lechem_Mishneh_on_Mishneh_Torah,_Daily_Offerings_and_Additional_Offerings.4.8',
          'Kessef_Mishneh_on_Mishneh_Torah,_The_Sanhedrin_and_the_Penalties_within_their_Jurisdiction.14.12', 'Bartenura_on_Mishnah_Yoma.2.5',
          'Tosafot_Yom_Tov_on_Mishnah_Yoma.2.5',
          # T-838 (סוכן ג, לילה מ): בית יוסף או"ח מח (הספר המלא נעצר בסימן לג); שולחנות יחזקאל מ,לט–מב (shulchan_hachalavim, T-862);
          # מפרשי דברי הימים ב ד,ט – מי אומר "העזרה הגדולה – זו עזרת ישראל" (azarat_yisrael)
          'Beit_Yosef,_Orach_Chayim.48', 'Beit_Yosef,_Orach_Chaim.48',
          'Radak_on_Ezekiel.40.39', 'Radak_on_Ezekiel.40.41', 'Radak_on_Ezekiel.40.42', 'Metzudat_David_on_Ezekiel.40.39', 'Metzudat_David_on_Ezekiel.40.41', 'Metzudat_David_on_Ezekiel.40.42',
          'Malbim_on_Ezekiel.40.39', 'Malbim_on_Ezekiel.40.40', 'Malbim_on_Ezekiel.40.42', 'Rashi_on_Ezekiel.40.39', 'Rashi_on_Ezekiel.40.42',
          'Rashi_on_II_Chronicles.4.9', 'Metzudat_David_on_II_Chronicles.4.9', 'Metzudat_Zion_on_II_Chronicles.4.9', 'Radak_on_II_Chronicles.4.9', 'Malbim_on_II_Chronicles.4.9',
          # T-941 (סוכן ג, לילה מד): טור או"ח – שיר של יום ופסוקי דזמרה (גם כמראה מקום בודד, לתיעוד הגרסה)
          'Tur,_Orach_Chayim.133', 'Tur,_Orach_Chayim.51',
          # T-945 (סוכן ג, לילה מד): רלב"ג על התורה, תרומה – "הקרנות" של לחם הפנים (כסף משנה תמידין ומוספין ה,ט); שמות שונים בספריא
          'Ralbag_on_Torah,_Exodus.25.30', 'Ralbag_on_Torah,_Exodus.25.29', 'Ralbag_on_Exodus.25.30', 'Ralbag_on_Exodus.25.29',
          'Ralbag_Beur_HaMilot_on_Torah,_Exodus.25.29', 'Ralbag_Beur_HaMilot_on_Torah,_Exodus.25.30',
          # T-1013 (סוכן ג, לילה מו): תמורה לד,א ("ושמו – בנחת"; כסף משנה תמידין ומוספין ב,טו), תוספתא יומא (כיפורים) פ"ב
          # (בית גרמו ובית אבטינס – שמות שונים בספריא), רש"י ירמיהו לא,מ ("והדשן" – שפך הדשן)
          'Temurah.34a', 'Rashi_on_Temurah.34a', 'Rashi_on_Jeremiah.31.40', 'Rashi_on_Jeremiah.31.39',
          'Tosefta_Kippurim_(Lieberman).2', 'Tosefta_Kippurim.2', 'Tosefta_Yoma.2', 'Tosefta_Yoma_(Lieberman).2',
          # T-1095 (סוכן ג, תחנה 2): השגת הראב"ד פרה אדומה ה,ה (T-1056 – שורפי הפרים); תוספתא סוכה פ"ג–ד (T-1066 – תקיעות, שמחת בית השואבה)
          'Hasagot_HaRaavad_on_Mishneh_Torah,_Red_Heifer.5.5', 'Hasagot_HaRaavad_on_Mishneh_Torah,_Red_Heifer.5.4',
          'Hasagot_HaRaavad_on_Mishneh_Torah,_Red_Heifer.5',
          'Tosefta_Sukkah.3', 'Tosefta_Sukkah.4', 'Tosefta_Sukkah_(Lieberman).3', 'Tosefta_Sukkah_(Lieberman).4',
          # T-1126 (סוכן ג, תחנה 2): ירושלמי ופיה"מ שקלים ה,א – בן גבר (הבודק, תחנה 1: "אינם ב-data/texts")
          'Jerusalem_Talmud_Shekalim.5.1', 'Jerusalem_Talmud_Shekalim.5', 'Rambam_on_Mishnah_Shekalim.5.1', 'Bartenura_on_Mishnah_Shekalim.5.1',
          # T-1323 (סוכן ג, תחנה 8): ספרא ויקרא, דבורא דנדבה פרק יד (המלח) – ספר במבנה של שמות, לא לפי מספר פרק
          'Sifra,_Vayikra_Dibbura_DeNedavah,_Chapter_14',
          # T-1393 (סוכן ג, תחנה 10): שולחן ערוך אורח חיים ב (סעיף ו – גילוי הראש) ו-צא (סעיף ג – כיסוי הראש בתפילה); הספר כולו 697 סימנים – רק מראי מקום בודדים
          'Shulchan_Arukh,_Orach_Chayim.2', 'Shulchan_Arukh,_Orach_Chayim.91']
# T-523 (סוכן ג, לילה כה): גם כל מראי המקום של פרשנים ש-verify_quote --write_needed מצא שחסרים (data/texts/single_needed.json)
if os.path.exists(f'{OUT}/single_needed.json'):
    SINGLE += [r for r in json.load(open(f'{OUT}/single_needed.json', encoding='utf-8')) if r not in SINGLE]
if only and 'single' in only:
    out = {}
    if os.path.exists(f'{OUT}/single_refs.json'): out = json.load(open(f'{OUT}/single_refs.json', encoding='utf-8'))
    for ref in SINGLE:
        if ref in out and out[ref].get('he'): continue   # כבר הורד
        j = get1(ref)
        if not j or not j.get('he'):
            print('אין טקסט', ref, file=sys.stderr); out.setdefault(ref, {'he': None, 'version': None, 'license': None, 'missing': True}); continue
        lic = j.get('heLicense')
        out[ref] = {'he': clean(j['he']) if lic != 'Copyright' else None, 'version': j.get('heVersionTitle'), 'license': lic}
        time.sleep(0.4)
    # T-532 (סוכן ג, לילה כו): "Melekhet_Shlomo_on_Mishnah_*" ו-"Boaz_on_Mishnah_*" חזרו ריקים – שם הספר בספריא שונה או שהפירוש
    # מחולק אחרת. פותרים דרך הקישורים של המשנה עצמה (api/links): כל קישור שהכותרת הקיבוצית שלו היא הפרשן – מורידים את ה-ref שלו.
    # תיעוד הקישורים שנמצאו (כותרות בלבד) – data/texts/single_diag.json.
    COLL = {'Melekhet_Shlomo': ['Melekhet Shlomo', 'Melechet Shlomo', 'Meleches Shlomo', 'מלאכת שלמה'],
            'Boaz': ['Boaz', 'בועז'], 'Yachin': ['Yachin', 'יכין'], 'Tosafot_Yom_Tov': ['Tosafot Yom Tov', 'תוספות יום טוב'],
            'Bartenura': ['Bartenura', 'ברטנורא'], 'Rashi': ['Rashi', 'רש"י'],
            # T-619 (סוכן ג, לילה ל): נושאי הכלים על תמידין ומוספין י,ז – דרך הקישורים של ההלכה
            'Kessef_Mishneh': ['Kessef Mishneh', 'Kesef Mishneh', 'כסף משנה'], 'Lechem_Mishneh': ['Lechem Mishneh', 'לחם משנה']}
    diag = {}
    for ref in [r for r in out if out[r].get('missing')]:   # גם מראי מקום שכבר סומנו missing בריצה קודמת (אינם ב-single_needed)
        m = re.match(r'^(Melekhet_Shlomo|Boaz|Yachin|Tosafot_Yom_Tov|Bartenura|Rashi|Kessef_Mishneh|Lechem_Mishneh)_on_(.+)\.(\d+)\.(\d+)$', ref)
        if not m: continue
        base = f'{m.group(2)}.{m.group(3)}.{m.group(4)}'
        try:
            with urllib.request.urlopen(urllib.request.Request('https://www.sefaria.org/api/links/' + urllib.parse.quote(base) + '?with_text=0',
                                                               headers={'User-Agent': UA}), timeout=60) as r: links = json.load(r)
        except Exception as e:
            diag[ref] = {'error': str(e)}; continue
        if not isinstance(links, list): diag[ref] = {'error': str(links)[:200]}; continue
        names = COLL[m.group(1)]
        def is_c(l):
            ct = l.get('collectiveTitle') or {}
            s = ' '.join([str(ct.get('en', '')), str(ct.get('he', '')), str(l.get('index_title', ''))])
            return any(n in s for n in names)
        hits = sorted({l.get('ref') for l in links if is_c(l) and l.get('ref')})
        diag[ref] = {'base': base, 'hits': hits,
                     'commentaries': sorted({str(l.get('index_title')) for l in links if l.get('category') == 'Commentary'})}
        parts, vers, lic = [], set(), None
        for h in hits:
            j = get1(h); time.sleep(0.4)
            if not j or not j.get('he'): continue
            lic = j.get('heLicense'); vers.add(str(j.get('heVersionTitle')))
            if lic == 'Copyright': continue
            parts.append(clean(j['he']))
        if parts:
            out[ref] = {'he': parts, 'version': ' / '.join(sorted(vers)), 'license': lic, 'resolved_via': hits}
            print('נפתר דרך הקישורים', ref, len(hits))
        elif hits:
            out[ref].update({'resolved_via': hits, 'license': lic})
    # T-945 (סוכן ג, לילה מד): רלב"ג על שמות כה – לא ידוע שם הספר בספריא; מאתרים דרך הקישורים של הפסוקים ושומרים
    # כל קטע שכותרתו "Ralbag" (נוסח פתוח בלבד) תחת "Ralbag:<ref>".
    for base in ['Exodus.25.23', 'Exodus.25.29', 'Exodus.25.30', 'Leviticus.24.6']:
        try:
            with urllib.request.urlopen(urllib.request.Request('https://www.sefaria.org/api/links/' + urllib.parse.quote(base) + '?with_text=0',
                                                               headers={'User-Agent': UA}), timeout=60) as r: links = json.load(r)
        except Exception as e:
            diag['ralbag:' + base] = {'error': str(e)}; continue
        if not isinstance(links, list): diag['ralbag:' + base] = {'error': str(links)[:200]}; continue
        hits = sorted({l.get('ref') for l in links if l.get('ref') and ('Ralbag' in str(l.get('index_title', '')) or 'רלב' in str((l.get('collectiveTitle') or {}).get('he', '')))})
        diag['ralbag:' + base] = {'hits': hits, 'commentaries': sorted({str(l.get('index_title')) for l in links if l.get('category') == 'Commentary'})}
        for h in hits:
            k = 'Ralbag:' + h
            if k in out and out[k].get('he'): continue
            j = get1(h); time.sleep(0.4)
            if not j or not j.get('he'): continue
            lic = j.get('heLicense')
            out[k] = {'he': clean(j['he']) if lic != 'Copyright' else None, 'version': j.get('heVersionTitle'), 'license': lic, 'resolved_via': [base]}
    # T-983 (סוכן ג, לילה מה): הרא"ם (ר' אליהו מזרחי, על רש"י) לשמות כה – לחם הפנים (לחם משנה תמידין ומוספין ה,ח).
    # שם הספר בספריא אינו ודאי ("Mizrachi, Exodus" / "Mizrachi on Exodus"); מנסים ישירות, ואחר כך דרך הקישורים של
    # הפסוקים ושל רש"י עליהם. נשמר תחת "Mizrachi:<ref>" (נוסח פתוח בלבד); הקישורים – single_diag.json תחת "mizrachi:<base>".
    for ref in ['Mizrachi,_Exodus.25.29', 'Mizrachi,_Exodus.25.30', 'Mizrachi_on_Exodus.25.29', 'Mizrachi_on_Exodus.25.30',
                'Mizrachi,_Exodus.25.23', 'Mizrachi_on_Exodus.25.23']:
        k = 'Mizrachi:' + ref
        if k in out and out[k].get('he'): continue
        j = get1(ref); time.sleep(0.4)
        if not j or not j.get('he'): out.setdefault(k, {'he': None, 'version': None, 'license': None, 'missing': True}); continue
        lic = j.get('heLicense')
        out[k] = {'he': clean(j['he']) if lic != 'Copyright' else None, 'version': j.get('heVersionTitle'), 'license': lic}
    for base in ['Exodus.25.29', 'Exodus.25.30', 'Rashi_on_Exodus.25.29', 'Rashi_on_Exodus.25.30', 'Rashi_on_Exodus.25.29.1', 'Rashi_on_Exodus.25.30.1']:
        try:
            with urllib.request.urlopen(urllib.request.Request('https://www.sefaria.org/api/links/' + urllib.parse.quote(base) + '?with_text=0',
                                                               headers={'User-Agent': UA}), timeout=60) as r: links = json.load(r)
        except Exception as e:
            diag['mizrachi:' + base] = {'error': str(e)}; continue
        if not isinstance(links, list): diag['mizrachi:' + base] = {'error': str(links)[:200]}; continue
        def is_m(l):
            ct = l.get('collectiveTitle') or {}
            t = ' '.join([str(l.get('index_title', '')), str(ct.get('en', '')), str(ct.get('he', ''))])
            return 'Mizrachi' in t or 'מזרחי' in t or 'רא"ם' in t
        hits = sorted({l.get('ref') for l in links if l.get('ref') and is_m(l)})
        diag['mizrachi:' + base] = {'hits': hits, 'commentaries': sorted({str(l.get('index_title')) for l in links if l.get('category') == 'Commentary'})[:60]}
        for h in hits:
            k = 'Mizrachi:' + h
            if k in out and out[k].get('he'): continue
            j = get1(h); time.sleep(0.4)
            if not j or not j.get('he'): continue
            lic = j.get('heLicense')
            out[k] = {'he': clean(j['he']) if lic != 'Copyright' else None, 'version': j.get('heVersionTitle'), 'license': lic, 'resolved_via': [base]}
    json.dump(diag, open(f'{OUT}/single_diag.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(out, open(f'{OUT}/single_refs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('single', len(out))

# T-1352 / T-1287 (סוכן ג, תחנה 9): מפרשי משנה "שטוחים" (יכין, בועז) ממוספרים בספריא לפי דיבור בתוך הפרק, לא לפי משנה.
# מצב "mishnah_map": לכל משנה במסכת – api/links של המשנה, ומתוכם מספרי הדיבורים של המפרש השייכים לה. נשמר בקובץ המפרש:
#   "mishnah_map": {"<פרק>": {"<משנה>": [מספרי דיבורים...]}}  – רק פרקים שכל משניותיהם נענו (פרק שנכשל בו קישור – אינו נכתב,
#   ואז verify_quote בודק אותו כמו קודם, מול כל הפרק). הטקסט עצמו אינו מורד מחדש.
# שימוש: python3 tools/fetch_texts.py mishnah_map [Yachin_on_Mishnah_Tamid ...]
def links_of(base):
    u = 'https://www.sefaria.org/api/links/' + urllib.parse.quote(base) + '?with_text=0'
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60) as r:
                L = json.load(r)
            return L if isinstance(L, list) else None
        except Exception as e:
            if k == 2: print('נכשל', base, e, file=sys.stderr); return None
            time.sleep(2 * (k + 1))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mishnah_map import mishnah_map_from_links
if only and 'mishnah_map' in only:
    names = [x for x in only if x.startswith(('Yachin_on_', 'Boaz_on_'))] or \
            sorted(f[:-5] for f in os.listdir(OUT) if f.startswith(('Yachin_on_', 'Boaz_on_')) and f.endswith('.json'))
    cache = {}
    for name in names:
        p = f'{OUT}/{name}.json'
        if not os.path.exists(p): print('אין קובץ', name, file=sys.stderr); continue
        d = json.load(open(p, encoding='utf-8'))
        base = name.split('_on_', 1)[1]                      # Mishnah_Tamid
        bp = f'{OUT}/{base}.json'
        if not os.path.exists(bp): print('אין קובץ משנה', base, file=sys.stderr); continue
        mish = json.load(open(bp, encoding='utf-8'))['chapters']
        title = name.replace('_', ' ')
        mm = {}
        for ch, lst in mish.items():
            by_m, ok = {}, True
            for m in range(1, len(lst) + 1):
                ref = f'{base}.{ch}.{m}'
                if ref not in cache:
                    cache[ref] = links_of(ref); time.sleep(0.25)
                if cache[ref] is None: ok = False; break
                by_m[m] = cache[ref]
            if ok: mm[ch] = mishnah_map_from_links(by_m, title, ch)
        d['mishnah_map'] = mm
        d['mishnah_map_note'] = 'T-1352: מספרי הדיבורים (1…) של כל משנה לפי api/links של ספריא; פרק שחסר כאן – לא נענה, ונבדק מול כל הפרק'
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print('mishnah_map', name, {ch: sum(len(v) for v in m.values()) for ch, m in mm.items()})
