# מדריך הפעלה מהירה - Stock Analysis Platform

## דרישות מקדימות

לפני שמתחילים, ודא שיש לך:

- Python 3.11 ומעלה
- pip (מנהל חבילות Python)
- Redis (אופציונלי, מומלץ לביצועים)

### התקנת Python (אם אין לך)

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3.11 python3-pip python3-venv
```

**macOS:**
```bash
brew install python@3.11
```

**Windows:**
הורד מ- https://www.python.org/downloads/

### התקנת Redis (אופציונלי)

**Ubuntu/Debian:**
```bash
sudo apt install redis-server
sudo systemctl start redis
```

**macOS:**
```bash
brew install redis
brew services start redis
```

## הפעלה מהירה

### שלב 1: הפעל את השירותים

```bash
cd /home/user/Stocks_analysis
./start.sh
```

הסקריפט יבצע:
1. התקנת כל החבילות הנדרשות
2. הפעלת שירות אינטגרציית הנתונים (פורט 8002)
3. הפעלת מנוע הניתוח (פורט 8001)

⏱️ זה ייקח כ-2-3 דקות בפעם הראשונה (התקנת חבילות)

### שלב 2: בדוק שהשירותים רצים

פתח בדפדפן:
- http://localhost:8002/docs - ממשק ה-API של שירות הנתונים
- http://localhost:8001/docs - ממשק ה-API של מנוע הניתוח

אתה אמור לראות ממשק Swagger עם כל ה-endpoints.

### שלב 3: הרץ דוגמה של ניתוח NVDA

```bash
python3 scripts/test_nvda.py
```

זה יבצע ניתוח מלא של מניית NVIDIA ויראה:
- מחיר נוכחי ושינויים
- אינדיקטורים טכניים (RSI, MACD, Moving Averages וכו')
- דפוסים בגרף
- רמות תמיכה והתנגדות
- **איתות מסחר** עם:
  - נקודת כניסה
  - Stop Loss
  - Take Profit (3 רמות)
  - יחס סיכון/תגמול

### שלב 4: עצור את השירותים

```bash
./stop.sh
```

## בדיקה ידנית עם curl

אם אתה רוצה לבדוק endpoints ספציפיים:

### קבל מחיר אחרון של NVDA:
```bash
curl http://localhost:8002/api/v1/price/NVDA/latest
```

### קבל נתונים היסטוריים:
```bash
curl "http://localhost:8002/api/v1/price/NVDA?timeframe=1D&limit=30"
```

### חפש מניה:
```bash
curl "http://localhost:8002/api/v1/search?query=Apple&limit=5"
```

### בצע ניתוח טכני (צריך POST):
```bash
curl -X POST http://localhost:8001/api/v1/technical/analyze \
  -H "Content-Type: application/json" \
  -d @sample_request.json
```

## טיפים

### הפעלה ידנית (אם start.sh לא עובד)

**Terminal 1 - Data Integration:**
```bash
cd backend/data-integration
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --port 8002 --reload
```

**Terminal 2 - Analysis Engine:**
```bash
cd backend/analysis-engine
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --port 8001 --reload
```

### צפייה ב-Logs

```bash
# אם הרצת עם start.sh, הלוגים נמצאים ב-background
# הרץ שוב עם output:
cd backend/data-integration
source venv/bin/activate
uvicorn app.main:app --port 8002
```

### בעיות נפוצות

**Port already in use:**
```bash
# מצא מה משתמש בפורט
lsof -i :8002
# או
netstat -tulpn | grep 8002

# עצור את התהליך
kill -9 <PID>
```

**Module not found:**
```bash
# ודא שהתקנת את החבילות
cd backend/data-integration
pip install -r requirements.txt
```

**Redis connection error:**
```bash
# התחל Redis אם יש לך
redis-server

# או ערוך .env והסר Redis (יעבוד גם בלי)
```

## מה הלאה?

1. **נסה מניות שונות** - ערוך את `scripts/test_nvda.py` ושנה את `symbol = "NVDA"` ל-`"AAPL"`, `"MSFT"`, `"GOOGL"` וכו'

2. **צפה בדוקומנטציה המלאה**:
   - `docs/API_INTEGRATION_GUIDE.md` - כל ה-endpoints
   - `docs/NVDA_EXAMPLE_USE_CASE.md` - דוגמה מפורטת
   - `docs/DEPLOYMENT_GUIDE.md` - איך לפרוס לייצור

3. **בנה Frontend** - השירותים מוכנים, אפשר לבנות ממשק משתמש עם React/Next.js

4. **הוסף מפתחות API** - לנתונים אמיתיים בזמן אמת:
   ```bash
   # ערוך .env
   ALPHA_VANTAGE_API_KEY=your_key
   POLYGON_API_KEY=your_key
   ```

## קבלת עזרה

- בעיות טכניות: ראה `docs/DEPLOYMENT_GUIDE.md`
- דוגמאות קוד: ראה `docs/NVDA_EXAMPLE_USE_CASE.md`
- ארכיטקטורה: ראה `ARCHITECTURE.md`
