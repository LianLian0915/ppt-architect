"""Run on the offline preview generated from tests/visual-story.json."""
import shutil
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('google-chrome'))
    page=browser.new_page(viewport={'width':1800,'height':1180})
    page.set_default_timeout(5000)
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto(Path(sys.argv[1]).resolve().as_uri())
    page.locator('#stage math mfrac').wait_for()
    assert page.locator('#stage math mn').all_text_contents()==['10','600']
    assert page.locator('#stage math mi').all_text_contents()==['C','n']
    assert page.locator('#stage math').evaluate('m=>m.scrollHeight<=m.parentElement.clientHeight && m.scrollWidth<=m.parentElement.clientWidth')
    assert page.evaluate("""()=>mathView('<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:nary><m:naryPr><m:chr m:val="∑"/></m:naryPr><m:sub><m:r><m:t>i</m:t></m:r></m:sub><m:sup><m:r><m:t>n</m:t></m:r></m:sup><m:e><m:r><m:t>x</m:t></m:r></m:e></m:nary></m:oMath>').querySelector('munderover mo').textContent""")=='∑'
    page.evaluate('go(1)')
    page.locator('#stage [data-id="step2"]').wait_for()
    assert not errors,errors
    browser.close()
