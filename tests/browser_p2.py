"""Run against previews from tests/presentation.json and an optional extracted project."""
import shutil
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('google-chrome'))
    page=browser.new_page(viewport={'width':1500,'height':1000},reduced_motion='no-preference')
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_default_timeout(45000)
    page.goto(sorted((root/'previews').glob('*/index.html'))[-1].as_uri())
    def hit(name):
        page.get_by_role('button',name=name,exact=True).click()
    assert page.locator('#props select').first.locator('option').count()==7
    page.locator('.thumb').nth(1).click()
    page.locator('section details summary').click()
    page.locator('section details button').first.click()
    assert page.evaluate('selected')=='headline'
    hit('预览动效')
    assert page.locator('#stage .paper').evaluate('el=>el.getAnimations({subtree:true}).length')>=3
    hit('演示')
    page.wait_for_function('document.fullscreenElement && pendingSteps.length===2')
    page.keyboard.press('ArrowRight')
    page.wait_for_function('pendingSteps.length===1 && index===1')
    page.keyboard.press('Space')
    page.wait_for_function('pendingSteps.length===0 && index===1')
    page.keyboard.press('ArrowRight')
    page.wait_for_function('index===2')
    page.evaluate('document.exitFullscreen()')
    page.wait_for_function('!document.fullscreenElement')
    page.locator('#stage [data-id="headline"]').click()
    page.locator('#props label').filter(has_text='入场效果').locator('select').select_option('wipe')
    assert page.evaluate('current().animations[0].effect')=='wipe'
    hit('撤销')
    if len(sys.argv)>2:
        page.goto(sorted((Path(sys.argv[2]).resolve()/'previews').glob('*/index.html'))[-1].as_uri())
        assert page.locator('#props label').filter(has_text='母版版式').locator('option').count()==2
        assert 'base64' in page.locator('#stage .paper').evaluate('el=>el.style.backgroundImage')
    assert not errors,errors
    print('P2 preview, presentation, scoring and template controls OK')
