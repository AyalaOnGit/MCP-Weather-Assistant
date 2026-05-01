# 🌤️ MCP Weather Assistant

סוכן AI חכם לקבלת תחזית מזג אוויר בישראל ובארה"ב, המבוסס על פרוטוקול MCP (Model Context Protocol) ומודל Gemini של Google.

---

## 📸 צילומי מסך

### תוצאת תחזית מזג אוויר - ממשק השיחה
![תחזית מזג אוויר](weather_result.png)
---

## 🏗️ ארכיטקטורה

```
gui_host.py / host.py        ← ממשק המשתמש + לוגיקת AI (Gemini)
        │
        ├── weather_Israel.py  ← שרת MCP לישראל (Playwright + weather2day.co.il)
        └── weather_USA.py     ← שרת MCP לארה"ב (NWS API)
```

הפרויקט משתמש בפרוטוקול MCP כדי לחבר בין מודל ה-AI לבין כלים חיצוניים. כל שרת MCP רץ כתהליך נפרד ומתקשר עם ה-Host דרך stdio.

---

## ✨ יכולות

- 🇮🇱 **מזג אוויר בישראל** - גרידת נתונים בזמן אמת מ-weather2day.co.il באמצעות Playwright
- 🇺🇸 **מזג אוויר בארה"ב** - התראות ותחזיות דרך ה-API הרשמי של NWS
- 💬 **שיחה טבעית** - שאל בעברית או באנגלית, הסוכן מבין ומבצע את הפעולות הנדרשות
- 🖥️ **ממשק גרפי** - ממשק Streamlit נוח לשימוש

---

## 🚀 התקנה והרצה

### דרישות מקדימות
- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (מנהל חבילות)

### התקנה

```bash
# שכפול הפרויקט
git clone <repository-url>
cd project-template

# התקנת תלויות
uv sync

# התקנת Playwright
uv run playwright install chromium
```

### הגדרת משתני סביבה

צרי קובץ `.env` בתיקיית הפרויקט:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

קבלת מפתח API חינמי: [Google AI Studio](https://aistudio.google.com/)

### הרצה

**ממשק גרפי (מומלץ):**
```bash
uv run streamlit run gui_host.py
```

**ממשק טרמינל:**
```bash
uv run python host.py
```

---

## 💬 דוגמאות שימוש

```
מה מזג האוויר בירושלים?
כמה מעלות בתל אביב עכשיו?
האם יש התראות מזג אוויר בקליפורניה?
מה התחזית בניו יורק?
```

---

## 📁 מבנה הפרויקט

```
project-template/
├── host.py              # לוגיקת ה-AI וניהול שרתי MCP (טרמינל)
├── gui_host.py          # ממשק Streamlit
├── client.py            # לקוח MCP גנרי
├── weather_Israel.py    # שרת MCP לישראל
├── weather_USA.py       # שרת MCP לארה"ב
├── .env                 # מפתחות API (לא מועלה ל-Git)
└── pyproject.toml       # תלויות הפרויקט
```

---

## 🔧 טכנולוגיות

| טכנולוגיה | שימוש |
|-----------|-------|
| [MCP](https://modelcontextprotocol.io/) | פרוטוקול תקשורת בין AI לכלים |
| [Google Gemini](https://ai.google.dev/) | מודל השפה |
| [Playwright](https://playwright.dev/) | גרידת נתונים מהאתר הישראלי |
| [Streamlit](https://streamlit.io/) | ממשק משתמש גרפי |
| [FastMCP](https://github.com/jlowin/fastmcp) | יצירת שרתי MCP בפייתון |
