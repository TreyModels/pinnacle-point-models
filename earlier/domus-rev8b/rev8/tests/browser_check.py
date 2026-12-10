import asyncio, os, sys
from playwright.async_api import async_playwright
P=os.path.abspath('abm.html')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium' if os.path.exists('/opt/pw-browsers/chromium') else None)
        pg=await b.new_page(viewport={'width':1400,'height':1000})
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file://'+P); await pg.wait_for_timeout(1500)
        await pg.click('#play'); await pg.wait_for_timeout(3000); await pg.click('#play')
        print('stats:', (await pg.inner_text('#stats'))[:200].replace('\n',' | '))
        print('has maint slider:', await pg.locator('text=Upkeep crowds out exploring').count(), 'traceUse:', await pg.locator('text=Stored traces usable').count())
        await pg.click('#tab-exp'); await pg.fill('#xTicks','400'); await pg.fill('#xReps','1')
        for eid in ['budget','threshold','decouple','crowd','grid']:
            await pg.click(f'#exp-{eid} .run'); 
            await pg.wait_for_selector(f'#exp-{eid} .verdict b', timeout=240000)
            print(eid,'->',(await pg.inner_text(f'#exp-{eid} .verdict'))[:160].replace('\n',' '))
        await pg.screenshot(path='screenshots/s-exp-revised.png', full_page=False)
        await pg.click('#tab-notes'); await pg.wait_for_timeout(300)
        print('errors:',errs)
        await b.close()
asyncio.run(main())
