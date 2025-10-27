#!/bin/bash
# מדריך התקנה והפעלה - שלב אחר שלב

echo "=========================================="
echo "בדיקת דרישות מקדימות"
echo "=========================================="
echo ""

# Check Python
echo "🔍 בודק Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✅ Python מותקן: $PYTHON_VERSION"
else
    echo "❌ Python לא מותקן!"
    echo ""
    echo "📥 התקן Python עכשיו:"
    echo ""
    echo "Ubuntu/Debian:"
    echo "  sudo apt update"
    echo "  sudo apt install -y python3 python3-pip python3-venv"
    echo ""
    echo "macOS:"
    echo "  brew install python@3.11"
    echo ""
    exit 1
fi

# Check pip
echo ""
echo "🔍 בודק pip..."
if command -v pip3 &> /dev/null; then
    PIP_VERSION=$(pip3 --version)
    echo "✅ pip מותקן: $PIP_VERSION"
else
    echo "❌ pip לא מותקן!"
    echo "התקן עם: sudo apt install python3-pip"
    exit 1
fi

# Check Redis (optional)
echo ""
echo "🔍 בודק Redis (אופציונלי)..."
if command -v redis-server &> /dev/null; then
    echo "✅ Redis מותקן"
    if redis-cli ping &> /dev/null 2>&1; then
        echo "✅ Redis רץ"
    else
        echo "⚠️  Redis לא רץ, מנסה להפעיל..."
        redis-server --daemonize yes 2>/dev/null
        sleep 2
        if redis-cli ping &> /dev/null 2>&1; then
            echo "✅ Redis הופעל בהצלחה"
        else
            echo "⚠️  לא הצלחתי להפעיל Redis (זה בסדר, נמשיך בלי)"
        fi
    fi
else
    echo "⚠️  Redis לא מותקן (אופציונלי, הפלטפורמה תעבוד גם בלי)"
    echo "להתקנה: sudo apt install redis-server"
fi

echo ""
echo "=========================================="
echo "✅ בדיקות הושלמו!"
echo "=========================================="
echo ""
echo "מוכן להמשיך להתקנה."
echo ""
