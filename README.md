[![GitHub Release](https://img.shields.io/github/release/tzagim/ims-weathercloud.svg?style=for-the-badge)](https://github.com/tzagim/ims-weathercloud/releases)
[![License](https://img.shields.io/github/license/tzagim/ims-weathercloud.svg?style=for-the-badge)](LICENSE)
[![marketplace_badge](https://img.shields.io/badge/Marketplace-Default-cyan.svg?style=for-the-badge)](https://github.com/hacs/default)
[![Project Maintenance](https://img.shields.io/badge/maintainer-tzagim-purple.svg?style=for-the-badge)](https://github.com/tzagim)
![Github](https://img.shields.io/github/followers/tzagim.svg?style=for-the-badge)
[![GitHub Activity](https://img.shields.io/github/last-commit/tzagim/ims-weathercloud?style=for-the-badge)](https://github.com/tzagim/ims-weathercloud/commits/main)

<div dir="rtl">

# IMS + Weathercloud

אינטגרציה אחת ל-Home Assistant שמאחדת שני מקורות מזג אוויר:

- **IMS** (השירות המטאורולוגי)
- **Weathercloud**

אם מוזן מזהה תחנת Weathercloud שלך או של השכנים הנחמדים שלך, הוא ידרוס את הנתונים הרלוונטיים שמתקבלים משירות המטארולוגי. ניתן לראות בהמשך אלו נתונים ידרסו.

אם לא הוזנה תחנת Weathercloud הכל יגיע מ-IMS.

הרכיב הוא עטיפה דקה סביב שתי ספריות PyPI מתוחזקות ([`weatheril`](https://github.com/t0mer/py-weatheril), [`weathercloud`](https://github.com/MauroDruwel/weathercloud-py)).

## התקנה (Marketplace)
ההרחבה נמצאת בקטלוג הרשמי של Marketplace:

1. Marketplace ← לחפש **IMS + Weathercloud**.
2. לפתוח את ההרחבה וללחוץ על **הורדה** (Download).

או ללחוץ על הכפתור הבא, שפותח את ההרחבה ישירות ב-Marketplace:

[![Add to Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?category=integration&repository=ims-weathercloud&owner=tzagim)

<details>
<summary><strong>אם ההרחבה לא מופיעה בחיפוש: הוספה כמאגר מותאם אישית</strong></summary>

1. Marketplace ← Menu (⋮) ← **Custom repositories**.
2. יש להדביק את הכתובת ```https://github.com/tzagim/ims-weathercloud```, קטגוריה **Integration**, והוספה.
3. לחפש את **IMS + Weathercloud** וללחוץ על **הורדה**.

</details>

לאחר ההתקנה יש לבצע **הפעלה מחדש** של Home Assistant.

כאשר המערכת עלתה שוב יש ללחוץ על הכפתור הבא:

[![Open your Home Assistant instance and show your integrations.](https://my.home-assistant.io/badges/integrations.svg)](https://my.home-assistant.io/redirect/integrations/)

ללחוץ על "הוספת שילוב" ולחפש את "IMS + Weathercloud".

## הגדרה

- **יישוב** - מציג את היישוב בו נמצאת תחנת ניטור של השירות המטאורולוגי. נבחר מרשימה שנשאבת מ-IMS בשפה שנבחרה, ולכן ההגדרה דורשת חיבור ל-IMS. אם הרשימה לא נטענת, תוצג הודעה ואפשר לשלוח שוב.
- **שפת נתונים** - עברית / אנגלית.
- **מזהה תחנת Weathercloud** (אופציונלי) - המספר בסוף כתובת התחנה (`app.weathercloud.net/d3930075612` → `3930075612`).
- **שם משתמש + סיסמה** (אופציונלי) - רק לחיישני פנים של תחנה בבעלותך.
- **תדירויות עדכון** - IMS (ברירת מחדל 60 דקות) ו-Weathercloud (ברירת מחדל 10 דקות), ניתנות לשינוי ב-**הגדרות**.

### שינויים אחרי ההתקנה

- **החלפת יישוב, תחנה או פרטי התחברות** - בעמוד השילוב, בתפריט ⋮ של הרשומה: **הגדרה מחדש**. אפשר לבחור יישוב IMS אחר, להוסיף תחנת Weathercloud, להחליף אותה, להסיר אותה (רק IMS), או לעדכן שם משתמש וסיסמה. סיסמה ריקה שומרת את הקיימת. הישויות נשארות עם אותם מזהים, כך שאוטומציות וכרטיסים ממשיכים לעבוד.
- **סיסמה שהשתנתה** - אם Weathercloud דוחה את הסיסמה השמורה, תופיע התראה לאימות מחדש. עד שתעודכן, נתוני התחנה הציבוריים ממשיכים להגיע, ורק חיישני הפנים מושהים.
- **מיקום התחנה על המפה** - כשמוגדרת תחנת Weathercloud, ישות מזג האוויר מקבלת את שם התחנה, העיר, הגובה והמיקום שלה (`latitude`/`longitude`), כך שאפשר להציג אותה בכרטיס מפה. המיקום נלקח מהדף הציבורי של התחנה פעם אחת בטעינה. אפשר לכבות את הצגת המיקום ב-**הגדרות**.
- **דיווח תקלה** - בתפריט ⋮ של הרשומה: **הורדת אבחון**. הקובץ לא כולל את שם המשתמש, הסיסמה ומיקום התחנה.

## מאיפה כל חיישן נלקח

השירות המטאורולוגי הוא הבסיס הראשוני עבור כל החיישנים הרלוונטיים.
כאשר מוגדר Weathercloud הוא דורס ערכים נוכחיים ומדווח את הנתונים שלהם.

לכל חיישן יש מאפיין `source` שמראה בזמן ריצה מאיפה הערך הגיע.

| חיישן | מקור | דריסת Weathercloud |
|---|---|---|
| טמפרטורה, מרגיש כמו, לחות, רוח, משב, כיוון רוח, גשם, UV, נקודת טל | IMS | ✅ |
| מהירות/כיוון רוח ממוצעים, לחץ אוויר, עוצמת גשם, קרינה סולארית, חיישני פנים | Weathercloud בלבד | - |
| סיכוי לגשם, PM10, יישוב, מצב נוכחי, תחזית יומית ושעתית | IMS בלבד | - |
| עדכון אחרון IMS / Weathercloud | אבחון | - |

## לוגו
לצורך הלוגו נדרש Home Assistant **2026.3.x** ומעלה.

בגרסאות ישנות יותר לא יוצג אייקון.

# אייקונים מותאמים אישית

ניתן להגדיר באמצעות ההרחבה אייקונים מותאמים אישית, טרם הפעלת אפשרות זו יש לוודא הוספה השורות הבאות לקובץ ```configuration.yaml```:

```yaml
frontend:
  themes: !include_dir_merge_named themes/
```
לאחר ההוספה יש להפעיל מחדש את Home Assistant.

כשהאפשרות מופעלת, ההרחבה יוצרת ערכת נושא משלה בשם `weather_animation_icons`, בקובץ `themes/weather_animation_icons.yaml`. את ערכת הנושא בוחרים בפרופיל המשתמש.

ההרחבה לא משנה קובצי ערכות נושא אחרים. היא כותבת ומוחקת רק את הקובץ שהיא עצמה יצרה: הקובץ נמחק כשמכבים את האפשרות או כשמסירים את ההרחבה.

כדי להשתמש באייקונים בתוך ערכת נושא משלך, יש להעתיק את השורות הבאות אל תוך ערכת הנושא (תחת שם ערכת הנושא). השורות מופיעות גם בהתראה שמתקבלת בהפעלת האפשרות:

```yaml
  weather-icon-clear-night: url("/ims_weathercloud/weather_icons/clear-night.svg")
  weather-icon-cloudy: url("/ims_weathercloud/weather_icons/cloudy.svg")
  weather-icon-exceptional: url("/ims_weathercloud/weather_icons/exceptional.svg")
  weather-icon-fog: url("/ims_weathercloud/weather_icons/fog.svg")
  weather-icon-hail: url("/ims_weathercloud/weather_icons/hail.svg")
  weather-icon-lightning: url("/ims_weathercloud/weather_icons/lightning.svg")
  weather-icon-lightning-rainy: url("/ims_weathercloud/weather_icons/lightning.svg")
  weather-icon-partlycloudy: url("/ims_weathercloud/weather_icons/partlycloudy.svg")
  weather-icon-pouring: url("/ims_weathercloud/weather_icons/pouring.svg")
  weather-icon-rainy: url("/ims_weathercloud/weather_icons/rainy.svg")
  weather-icon-snowy: url("/ims_weathercloud/weather_icons/snowy.svg")
  weather-icon-snowy-rainy: url("/ims_weathercloud/weather_icons/snowy-rainy.svg")
  weather-icon-sunny: url("/ims_weathercloud/weather_icons/sunny.svg")
  weather-icon-windy: url("/ims_weathercloud/weather_icons/windy.svg")
  weather-icon-windy-variant: url("/ims_weathercloud/weather_icons/windy-variant.svg")
```

> משדרגים מגרסה 1.2.1 ומטה והאייקונים הוזרקו לערכת נושא קיימת? השורות שהוזרקו נשארות בקובץ ולא יוסרו אוטומטית. אפשר למחוק אותן ידנית (השורות שמתחילות ב-`weather-icon-` וההערה `# Animated weather icons` שמעליהן).

להלן האייקונים שיוצגו:

| | | | |
| - | - | - | - |
| <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/clear-night.svg" width="128"><br>לילה בהיר  | <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/cloudy.svg" width="128"><br>מעונן | <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/exceptional.svg" width="128"><br>קיצוני | <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/fog.svg" width="128"><br>ערפל |
| <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/hail.svg" width="128"><br>ברד | <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/lightning.svg" width="128"><br>ברקים | <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/partlycloudy.svg" width="128"><br>מעונן חלקית | <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/pouring.svg" width="128"><br>גשם שוטף |
| <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/rainy.svg" width="128"><br>גשום | <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/snowy-rainy.svg" width="128"><br>גשם ושלג | <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/snowy.svg" width="128"><br>מושלג | <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/sunny.svg" width="128"><br>שמשי |
| <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/windy-variant.svg" width="128"><br>מעונן ורוחות | <img src="https://raw.githubusercontent.com/tzagim/ims-weathercloud/main/custom_components/ims_weathercloud/weather_icons/windy.svg" width="128"><br>רוחות

לצורך הפעלת אפשרות זו ההרחבה ניגשת אל ```http```

## תודות

- [GuyKh](https://github.com/GuyKh) & [t0mer](https://github.com/t0mer).
- [MauroDruwel](https://github.com/MauroDruwel).

שמרו ייחוס למקורות.

</div>
