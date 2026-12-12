import asyncio, time
from playwright.async_api import async_playwright
import os; D=os.path.abspath(os.path.join(os.path.dirname(__file__), '..')) + '/'
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/opt/pw-browsers/chromium-1194/chrome-linux/chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':1300,'height':900}); pg = await ctx.new_page(); logs=[]
        pg.on('pageerror', lambda e: logs.append('PAGEERROR: '+str(e)))
        await pg.goto('file://'+D+'test.html'); await pg.click('#tab-exp')
        t=time.time(); await pg.click('#runAll')
        for id in ['grid','budget','capture','slack','constrain','threshold','decouple','adol','fire']:
            await pg.wait_for_selector(f'#exp-{id} .verdict:not(:empty)', timeout=600000)
            print(round(time.time()-t), id, '|', (await pg.inner_text(f'#exp-{id} .verdict')).replace('\n',' ')[:420])
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=D+'s-expall.png', full_page=True)
        print(logs); await b.close()
asyncio.run(main())
