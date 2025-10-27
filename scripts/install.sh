#!/bin/bash
# סקריפט התקנה מלא - שלב אחר שלב

set -e  # Stop on any error

echo "=========================================="
echo "📦 מתחיל התקנה..."
echo "=========================================="
echo ""

cd "$(dirname "$0")/.."
PROJECT_ROOT=$(pwd)

echo "📁 נמצא בתיקייה: $PROJECT_ROOT"
echo ""

# Install Data Integration Service
echo "=========================================="
echo "📦 שלב 1/2: מתקין Data Integration Service"
echo "=========================================="
echo ""

cd "$PROJECT_ROOT/backend/data-integration"

if [ -d "venv" ]; then
    echo "⚠️  תיקיית venv קיימת, מוחק ויוצר מחדש..."
    rm -rf venv
fi

echo "🔨 יוצר סביבה וירטואלית..."
python3 -m venv venv

echo "🔨 מפעיל סביבה וירטואלית..."
source venv/bin/activate

echo "📥 מוריד חבילות (זה יכול לקחת 1-2 דקות)..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
pip install -r requirements.txt

echo "✅ Data Integration Service הותקן בהצלחה!"
echo ""

deactivate

# Install Analysis Engine
echo "=========================================="
echo "📦 שלב 2/2: מתקין Analysis Engine"
echo "=========================================="
echo ""

cd "$PROJECT_ROOT/backend/analysis-engine"

if [ -d "venv" ]; then
    echo "⚠️  תיקיית venv קיימת, מוחק ויוצר מחדש..."
    rm -rf venv
fi

echo "🔨 יוצר סביבה וירטואלית..."
python3 -m venv venv

echo "🔨 מפעיל סביבה וירטואלית..."
source venv/bin/activate

echo "📥 מוריד חבילות (זה יכול לקחת 1-2 דקות)..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1

# Try to install TA-Lib (may fail, that's ok)
echo "🔨 מנסה להתקין TA-Lib..."
pip install TA-Lib > /dev/null 2>&1 || echo "⚠️  TA-Lib לא הצליח להתקין (נמשיך עם pandas-ta)"

pip install -r requirements.txt

echo "✅ Analysis Engine הותקן בהצלחה!"
echo ""

deactivate

cd "$PROJECT_ROOT"

echo "=========================================="
echo "✅ ההתקנה הושלמה בהצלחה!"
echo "=========================================="
echo ""
echo "עכשיו אפשר להריץ:"
echo "  ./start.sh"
echo ""
