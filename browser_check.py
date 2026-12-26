"""Smoke-test real desktop and mobile browsers with isolated storage."""
import tempfile,subprocess,os,time,sys
from urllib.request import urlopen
from playwright.sync_api import sync_playwright,expect

base='http://127.0.0.1:8000'
with tempfile.TemporaryDirectory() as tmp:
    env={**os.environ,'SATHI_DATABASE':tmp+'/browser.db'}
    for key in ('DATABASE_URL','POSTGRES_URL','VERCEL'):env.pop(key,None)
    server=subprocess.Popen([sys.executable,'server.py'],env=env)
    try:
        for _ in range(60):
            if server.poll() is not None:raise RuntimeError('Server exited')
            try:
                with urlopen(base+'/api/health',timeout=1):break
            except OSError:time.sleep(.25)
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            for width in [390,1440]:
                page=browser.new_page(viewport={'width':width,'height':900})
                page.route('https://fonts.googleapis.com/**',lambda route:route.abort())
                page.goto(base)
                expect(page.locator('#cards button')).to_have_count(10)
                page.locator('#question').fill('ਲਾਇਬ੍ਰੇਰੀ ਦਾ ਸਮਾਂ')
                page.locator('#submit').click()
                expect(page.locator('#topic')).to_have_text('Library')
                page.locator('#comparison summary').click()
                expect(page.locator('#compare')).to_contain_text('NumPy DNN')
                page.locator('#bookmark').click()
                expect(page.locator('#count')).to_have_text('1')
                page.reload()
                page.locator('a[href="#saved"]').click()
                expect(page.locator('#collection')).to_contain_text('Library')
                page.locator('#more').click()
                expect(page.locator('#runs tr')).to_have_count(50)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.close()
            browser.close()
    finally:
        server.terminate()
        server.wait(timeout=10)
