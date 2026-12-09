import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
root=Path('/mnt/data/EUROPE-UNITED-BILINGUE-CUBE-GITHUB')
async def main():
 async with async_playwright() as p:
  browser=await p.chromium.launch(headless=True,executable_path='/usr/bin/chromium', args=['--no-sandbox','--disable-dev-shm-usage'])
  for w,h in [(1440,900),(1024,768),(390,844),(320,700)]:
   page=await browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1)
   url='http://127.0.0.1:8843/index.html'
   await page.goto(url,wait_until='load')
   await page.wait_for_timeout(120)
   data=await page.evaluate('''() => ({title:document.title, screen:innerWidth, fullWidth:document.documentElement.scrollWidth, style: getComputedStyle(document.querySelector('.hero')).backgroundImage, langRect:(r=>({x:r.x,width:r.width,right:r.right}))(document.querySelector('.lang-toggle').getBoundingClientRect()), navRect:(r=>({x:r.x,width:r.width,right:r.right}))(document.querySelector('.nav-tools').getBoundingClientRect()), loadedLogo:document.querySelector('.cube-brand-panel img').naturalWidth>0, heroImg:document.querySelector('.hero-photo img').naturalWidth>0, mobileMenu: getComputedStyle(document.querySelector('.menu-btn')).display, missingImages:Array.from(document.images).filter(x=>!x.complete||x.naturalWidth===0).map(x=>x.src)})''')
   print('IT',w,data)
   await page.screenshot(path=f'/mnt/data/europe_united_it_{w}.png',full_page=(w==1440))
   await page.locator('.lang-toggle a').click()
   await page.wait_for_load_state('load')
   print('EN',w,'url',page.url.split('/')[-1],'main-heading',await page.locator('h1').first.inner_text(),'lang',await page.locator('html').get_attribute('lang'))
   if w in (1440,390):await page.screenshot(path=f'/mnt/data/europe_united_en_{w}.png',full_page=(w==1440))
   if w==390:
    await page.locator('.menu-btn').click();print('menu',await page.locator('.mobile-menu').is_visible())
    await page.locator('.mobile-menu a[href="en-progetti.html"]').click()
    print('projects',page.url.split('/')[-1],len(await page.locator('.filtered-projects [data-category]').all()))
    print('filter buttons:', await page.locator('.filter-btn').all_inner_texts())
    if await page.locator('.filter-btn').count()>1:
     await page.locator('.filter-btn').nth(1).click()
     print('visible filtered:',await page.locator('.filtered-projects [data-category]:visible').count())
   await page.close()
  await browser.close()
asyncio.run(main())
