import sys, asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/opt/pw-browsers/chromium-1194/chrome-linux/chrome', args=['--no-sandbox'])
        for name,(w,h),scheme in [('desk-light',(1400,1000),'light'),('desk-dark',(1400,1000),'dark'),('phone-light',(400,900),'light')]:
            ctx = await b.new_context(viewport={'width':w,'height':h}, color_scheme=scheme)
            pg = await ctx.new_page()
            logs=[]
            pg.on('console', lambda m: logs.append(m.type+': '+m.text))
            pg.on('pageerror', lambda e: logs.append('PAGEERROR: '+str(e)))
            await pg.goto('file:///tmp/claude-0/-home-claude/a557cbce-c6c0-58cf-984b-d523d473db31/scratchpad/abm/test.html')
            await pg.wait_for_timeout(2500)
            await pg.screenshot(path=f'/tmp/claude-0/-home-claude/a557cbce-c6c0-58cf-984b-d523d473db31/scratchpad/abm/s-{name}.png', full_page=True)
            sw = await pg.evaluate('document.documentElement.scrollWidth')
            print(name,'scrollWidth',sw,'logs',logs[:8])
            await ctx.close()
        await b.close()
asyncio.run(main())
