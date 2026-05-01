from mcp.server.fastmcp import FastMCP
from playwright.async_api import TimeoutError as PlaywrightTimeout
from playwright.async_api import async_playwright
import asyncio
import sys

# הגדרת כתובת האתר
FORECAST_URL = "https://www.weather2day.co.il/forecast"

# יצירת שרת ה-MCP
mcp = FastMCP("weather-Israel")

_playwright = None
_browser = None
_page = None

@mcp.tool()
async def open_weather_forecast_israel() -> str:
    global _playwright, _browser, _page
    if _page is None:
        _playwright = await async_playwright().start()
        _browser = await _playwright.chromium.launch(headless=True, args=["--no-sandbox", "--disable-setuid-sandbox"])
        _page = await _browser.new_page(ignore_https_errors=True)
    
    # אם אנחנו כבר בדף הנכון, אין צורך לטעון מחדש
    if _page.url != FORECAST_URL:
        await _page.goto(FORECAST_URL, wait_until="domcontentloaded")
    return "הדפדפן מוכן באתר weather2day."

@mcp.tool()
async def enter_weather_forecast_city_israel(city: str) -> str:
    global _page
    if _page is None:
        await open_weather_forecast_israel()
    try:
        search_input = "#city_search_forecast"
        # תמיד חוזרים לדף החיפוש לפני הקלדה חדשה
        await _page.goto(FORECAST_URL, wait_until="domcontentloaded")
        await _page.wait_for_selector(search_input, state="visible", timeout=8000)
        await _page.click(search_input)
        await _page.fill(search_input, "")
        await _page.type(search_input, city, delay=100)
        return f"העיר '{city}' הוזנה בשדה החיפוש."
    except Exception as e:
        return f"שגיאה בהזנת העיר: {str(e)}"

@mcp.tool()
async def select_weather_forecast_city_israel() -> str:
    global _page
    if _page is None: return "שגיאה: הדף אינו פתוח."
    try:
        await _page.wait_for_selector(".autocomplete-items div", state="visible", timeout=5000)
        await _page.click(".autocomplete-items div")
        await _page.wait_for_load_state("domcontentloaded")
        await asyncio.sleep(1)
        return "העיר נבחרה והדף נטען."
    except Exception as e:
        return f"שגיאה בבחירת העיר: {str(e)}"
    
@mcp.tool()
async def extract_weather_page_content() -> str:
    """
    מחלץ מידע ממוקד על מזג האוויר כדי לחסוך במכסת ה-API (TPM).
    """
    global _page
    if _page is None:
        return "שגיאה: אין דף פתוח."

    try:
        selectors = [".current-weather .temperature", ".current-weather .time", ".weather-details", ".weather-detail"]
        found_content = []
        
        for selector in selectors:
            elements = await _page.query_selector_all(selector)
            for el in elements:
                text = await el.inner_text()
                if text.strip():
                    found_content.append(text.strip())
        
        final_output = "\n".join(found_content)[:800]
        return final_output if final_output else "לא נמצא מידע ספציפי."
        
    except Exception as e:
        return f"שגיאה בחילוץ תוכן הדף: {str(e)}"

@mcp.tool()
async def debug_page_html() -> str:
    """מחזיר את ה-HTML של הדף הנוכחי לצורך דיבוג"""
    global _page
    if _page is None: return "שגיאה: אין דף פתוח."
    html = await _page.content()
    return html[:3000]

@mcp.tool()
async def get_weather_data_israel() -> str:
    global _page
    if _page is None: return "שגיאה: יש לנווט קודם לעיר ספציפית."
    try:
        await _page.wait_for_selector(".current-weather .temperature", timeout=5000)
        temp = await _page.inner_text(".current-weather .temperature")
        time_el = await _page.query_selector(".current-weather .time")
        time_text = await time_el.inner_text() if time_el else ""
        return f"טמפרטורה: {temp.strip()}, {time_text.strip()}"
    except Exception as e:
        return f"שגיאה בשליפת הנתונים: {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="stdio")