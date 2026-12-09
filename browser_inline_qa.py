import asyncio,base64
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
root=Path('/mnt/data/EUROPE-UNITED-BILINGUE-CUBE-GITHUB')
def html_inline(name):
 s=BeautifulSoup((root/name).read_text(),'html.parser')
 for l in s.select('link[rel="stylesheet"]'):
  st=s.new_tag('style');st.string=(root/'style.css').read_text(); l.replace_with(st)
 for img in s.select('img[src]'):
  path=root/img['src']
  if path.exists():
   typ={'webp':'image/webp','png':'image/png','jpg':'image/jpeg','svg':'image/svg+xml'}[path.suffix.lstrip('.')]
   img['src']=f'data:{typ};base64,'+base64.b64encode(path.read_bytes()).decode()
 for script in s.select('script[src]'):
  st=s.new_tag('script');st.string=(root/'site.js').read_text();script.replace_with(st)
 return str(s)
async def main():
 async with async_playwright() as p:
  browser=await p.chromium.launch(headless=True,executable_path='/usr/bin/chromium', args=['--no-sandbox','--disable-dev-shm-usage','--disable-web-security'])
  for w,h in [(1440,900),(1024,768),(390,844),(320,700)]:
   page=await browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1)
   await page.set_content(html_inline('index.html'),wait_until='load')
   data=await page.evaluate('''() => ({title:document.title, screen:innerWidth, fullWidth:document.documentElement.scrollWidth, style: getComputedStyle(document.querySelector('.hero')).backgroundImage, langRect:(r=>({x:r.x,width:r.width,right:r.right}))(document.querySelector('.lang-toggle').getBoundingClientRect()), navRect:(r=>({x:r.x,width:r.width,right:r.right}))(document.querySelector('.nav-tools').getBoundingClientRect()), loadedLogo:document.querySelector('.cube-brand-panel img').naturalWidth>0, heroImg:document.querySelector('.hero-photo img').naturalWidth>0, mobileMenu: getComputedStyle(document.querySelector('.menu-btn')).display, missingImages:Array.from(document.images).filter(x=>!x.complete||x.naturalWidth===0).map(x=>x.src.slice(0,40))})''')
   print('IT',w,data)
   if w in (1440,390,320):await page.screenshot(path=f'/mnt/data/europe_united_it_{w}.png',full_page=(w==1440))
   if w==390:
    await page.locator('.menu-btn').click();print('menu',await page.locator('.mobile-menu').is_visible())
   await page.set_content(html_inline('en-index.html'),wait_until='load')
   print('EN',w,'main-heading',await page.locator('h1').first.inner_text(),'lang',await page.locator('html').get_attribute('lang'),'toggle',await page.locator('.lang-toggle').inner_text())
   if w in (1440,390):await page.screenshot(path=f'/mnt/data/europe_united_en_{w}.png',full_page=(w==1440))
   await page.close()
  page=await browser.new_page(viewport={'width':390,'height':844})
  await page.set_content(html_inline('en-progetti.html'),wait_until='load')
  print('filter',await page.locator('.filter-btn').all_inner_texts())
  await page.locator('.filter-btn').nth(1).click()
  print('filter-remaining',await page.locator('.filtered-projects [data-category]:visible').count())
  await page.close()
  await browser.close()
asyncio.run(main())
