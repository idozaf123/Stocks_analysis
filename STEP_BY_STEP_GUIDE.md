# 📋 מדריך הפעלה מלא - שלב אחר שלב

## שלב 0: לפני שמתחילים

פתח טרמינל (Terminal/Command Line) במחשב שלך.

---

## שלב 1️⃣: עבור לתיקיית הפרויקט

העתק והדבק את הפקודה הזו (לחץ Enter):

```bash
cd /home/user/Stocks_analysis
```

**מה זה עושה?** נכנס לתיקייה שבה הקוד נמצא.

---

## שלב 2️⃣: בדוק שיש לך את כל מה שצריך

הרץ:

```bash
./scripts/check_requirements.sh
```

**מה זה עושה?** בודק שיש לך Python ו-pip מותקנים.

### אם אתה מקבל שגיאה "Python לא מותקן":

**ב-Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv
```

**ב-macOS:**
```bash
brew install python@3.11
```

**אחרי ההתקנה, הרץ שוב את הבדיקה:**
```bash
./scripts/check_requirements.sh
```

---

## שלב 3️⃣: התקן את כל החבילות

זה השלב שלוקח הכי הרבה זמן (2-3 דקות):

```bash
./scripts/install.sh
```

**מה זה עושה?**
- יוצר סביבה וירטואלית לכל שירות
- מוריד ומתקין את כל הספריות הנדרשות (pandas, numpy, fastapi וכו')

**המתן עד שתראה:**
```
✅ ההתקנה הושלמה בהצלחה!
```

### אם יש שגיאה:

**שגיאת הרשאות:**
```bash
chmod +x scripts/*.sh
```

**ואז נסה שוב:**
```bash
./scripts/install.sh
```

---

## שלב 4️⃣: הפעל את השירותים

עכשיו נפעיל את שני השרתים:

```bash
./start.sh
```

**מה זה עושה?**
- מפעיל את שירות הנתונים (Data Integration) על פורט 8002
- מפעיל את מנוע הניתוח (Analysis Engine) על פורט 8001

**תראה פלט כזה:**
```
🚀 Starting Stock Analysis Platform...
📦 Installing Data Integration Service dependencies...
🔄 Starting Data Integration Service on port 8002...
📦 Installing Analysis Engine dependencies...
🔄 Starting Analysis Engine on port 8001...

✅ Services are starting up...

📊 Access the services:
   - Data Integration API: http://localhost:8002/docs
   - Analysis Engine API: http://localhost:8001/docs
```

**המתן 10-15 שניות** עד שהשירותים מוכנים.

---

## שלב 5️⃣: בדוק שהשירותים רצים

פתח דפדפן (Chrome/Firefox/Safari) וגש לכתובות הבאות:

### בדיקה 1: שירות הנתונים
```
http://localhost:8002/docs
```

**מה אתה אמור לראות?**
ממשק Swagger UI עם רשימה של כל ה-APIs:
- `/api/v1/asset/{symbol}` - קבל מידע על מניה
- `/api/v1/price/{symbol}` - קבל נתוני מחירים
- `/api/v1/search` - חפש מניות

### בדיקה 2: מנוע הניתוח
```
http://localhost:8001/docs
```

**מה אתה אמור לראות?**
ממשק Swagger UI עם:
- `/api/v1/technical/analyze` - ניתוח טכני
- `/api/v1/signals/generate` - יצירת איתותי מסחר
- `/api/v1/fundamental/analyze` - ניתוח פונדמנטלי

### אם אתה לא רואה את הממשק:

חזור לטרמינל ובדוק אם יש שגיאות. אם יש, הרץ:
```bash
./stop.sh
./start.sh
```

---

## שלב 6️⃣: הרץ ניתוח דוגמה של NVIDIA

פתח **טרמינל חדש** (זה חשוב! השרתים רצים בטרמינל הישן):

```bash
cd /home/user/Stocks_analysis
python3 scripts/test_nvda.py
```

**מה זה עושה?**
מבצע ניתוח מלא של מניית NVIDIA (NVDA) ומציג:

```
============================================================
📊 STOCK ANALYSIS PLATFORM - NVDA EXAMPLE
============================================================

🔍 Searching for 'NVDA'...
✅ Found: NVIDIA Corporation

📋 Fetching company information...
   Company: NVIDIA Corporation
   Exchange: NASDAQ
   Sector: Technology

💰 Fetching latest price...
   Current Price: $502.30
   Change: ▲ $12.30 (2.51%)

🔬 Performing technical analysis...
   📊 Technical Indicators:
   ├─ Trend: BULLISH
   ├─ RSI(14): 62.5 [NEUTRAL]
   ├─ MACD Crossover: BULLISH 🎯

🎯 Generating trading signal...
   🟢 BUY SIGNAL
   Confidence: 78%

   📍 Entry Price: $502.30
   🛑 Stop Loss: $485.00 (-3.45%)

   🎯 Take Profit Targets:
   ├─ TP1: $528.25 (+5.17%)
   ├─ TP2: $545.50 (+8.60%)
   └─ TP3: $571.50 (+13.78%)
```

---

## שלב 7️⃣: נסה מניות אחרות

ערוך את הקובץ:

```bash
nano scripts/test_nvda.py
```

מצא את השורה:
```python
symbol = "NVDA"
```

שנה ל:
```python
symbol = "AAPL"  # או "MSFT", "GOOGL", "TSLA"
```

שמור (Ctrl+O, Enter, Ctrl+X) והרץ שוב:
```bash
python3 scripts/test_nvda.py
```

---

## שלב 8️⃣: כשגמרת - עצור את השירותים

בטרמינל המקורי (שבו השרתים רצים), לחץ:

```bash
Ctrl+C
```

או בטרמינל חדש:
```bash
cd /home/user/Stocks_analysis
./stop.sh
```

---

## 🎉 סיימת!

אתה יודע עכשיו איך:
- ✅ להתקין את הפלטפורמה
- ✅ להפעיל את השירותים
- ✅ להריץ ניתוחים
- ✅ לעצור הכל

---

## 🆘 פתרון בעיות נפוצות

### שגיאה: "Port already in use"

```bash
# עצור הכל ונסה שוב
./stop.sh
./start.sh
```

### שגיאה: "Module not found"

```bash
# התקן שוב את החבילות
./scripts/install.sh
```

### שגיאה: "Cannot connect to services"

```bash
# בדוק שהשירותים רצים
curl http://localhost:8002/
curl http://localhost:8001/

# אם לא, הפעל מחדש
./stop.sh
./start.sh
```

### השירותים לא מתחילים

הרץ ידנית בטרמינל נפרד לכל אחד:

**טרמינל 1:**
```bash
cd /home/user/Stocks_analysis/backend/data-integration
source venv/bin/activate
uvicorn app.main:app --port 8002
```

**טרמינל 2:**
```bash
cd /home/user/Stocks_analysis/backend/analysis-engine
source venv/bin/activate
uvicorn app.main:app --port 8001
```

---

## 📞 צריך עזרה?

1. בדוק את `QUICKSTART.md` - מדריך מהיר
2. ראה `docs/API_INTEGRATION_GUIDE.md` - כל ה-APIs
3. ראה `docs/NVDA_EXAMPLE_USE_CASE.md` - דוגמה מפורטת

---

## 🎯 מה הלאה?

1. **נסה APIs שונים** - גש ל-http://localhost:8002/docs ונסה APIs ידנית
2. **ערוך את הסקריפט** - שנה מניות, timeframes, פרמטרים
3. **בנה Frontend** - השרתים מוכנים, אפשר לבנות ממשק משתמש

המערכת שלך עובדת! 🎊
