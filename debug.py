from netfree_unstrict_ssl import unstrict_ssl
unstrict_ssl()
import asyncio, os
os.environ['HTTPX_VERIFY'] = 'False'
from playwright.async_api import async_playwright

async def search_city(page, city):
    print(f"\n--- מחפש: {city} ---")
    print(f"URL לפני: {page.url}")
    
    await page.goto('https://www.weather2day.co.il/forecast', wait_until='domcontentloaded')
    print(f"URL אחרי goto: {page.url}")
    
    await page.wait_for_selector('#city_search_forecast', state='visible', timeout=8000)
    await page.fill('#city_search_forecast', '')
    await page.type('#city_search_forecast', city, delay=100)
    await asyncio.sleep(2)
    
    # בדוק אם ה-autocomplete הופיע
    items = await page.query_selector_all('.autocomplete-items div')
    print(f"הצעות autocomplete: {len(items)}")
    for item in items:
        text = await item.inner_text()
        print(f"  - {text}")
    
    if items:
        await page.click('.autocomplete-items div')
        await page.wait_for_load_state('domcontentloaded')
        await asyncio.sleep(1)
        print(f"URL אחרי בחירה: {page.url}")
        
        # בדוק אם יש טמפרטורה
        temp_el = await page.query_selector('.temperature')
        if temp_el:
            temp = await temp_el.inner_text()
            print(f"טמפרטורה: {temp}")
        else:
            print("לא נמצאה טמפרטורה!")
    else:
        print("לא הופיעו הצעות!")

async def check():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, args=['--no-sandbox'])
        page = await browser.new_page(ignore_https_errors=True)
        
        await search_city(page, 'ירושלים')
        await search_city(page, 'תל אביב')
        
        input("\npress enter to close...")
        await browser.close()

asyncio.run(check())
