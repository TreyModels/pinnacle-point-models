import asyncio
from playwright.async_api import async_playwright
D='/tmp/claude-0/-home-claude/a557cbce-c6c0-58cf-984b-d523d473db31/scratchpad/abm/'
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/opt/pw-browsers/chromium-1194/chrome-linux/chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':1300,'height':900}, color_scheme='light')
        pg = await ctx.new_page(); logs=[]
        pg.on('console', lambda m: logs.append(m.type+': '+m.text)); pg.on('pageerror', lambda e: logs.append('PAGEERROR: '+str(e)))
        await pg.goto('file://'+D+'test.html'); await pg.wait_for_timeout(1500)
        # scenarios
        for k in ['ape','kanzi','capnorel','stair','msa','isol','nean','hol','full']:
            await pg.select_option('#scn', k); await pg.wait_for_timeout(300)
            await pg.click('#speed'); await pg.select_option('#speed','60'); await pg.click('#play')
            await pg.wait_for_timeout(1500)
            st = await pg.inner_text('#stats'); print(k, st.replace('\n',' '))
            await pg.click('#play')
        await pg.click('#tab-exp'); await pg.fill('#xTicks','600'); await pg.fill('#xReps','2')
        await pg.click('#exp-grid .run'); 
        await pg.wait_for_selector('#exp-grid .verdict:not(:empty)', timeout=120000)
        print('grid verdict', await pg.inner_text('#exp-grid .verdict'))
        await pg.click('#exp-budget .run'); await pg.wait_for_selector('#exp-budget .verdict:not(:empty)', timeout=120000)
        print('budget', await pg.inner_text('#exp-budget .verdict'))
        print('pool', await pg.inner_text('#poolinfo'))
        await pg.click('#exp-custom .run'); await pg.wait_for_selector('#exp-custom .out:not([hidden])', timeout=120000)
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=D+'s-exp.png', full_page=True)
        await pg.click('#tab-notes'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=D+'s-notes.png', full_page=True)
        print(logs)
        await b.close()
asyncio.run(main())
