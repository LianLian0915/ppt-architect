"""Run against the complete offline preview of tests/demo.json."""
import json
import sys
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('google-chrome'))
    p = browser.new_page(viewport={'width':1400,'height':920})
    errors = []
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_default_timeout(15000)
    p.set_default_navigation_timeout(90000)
    p.goto(sorted((root/'samples').glob('*/index.html'))[-1].as_uri())
    assert p.locator('.gallery .viewport').count()==9
    p.screenshot(path=str(root/'samples.png'),full_page=True)
    p.goto(sorted((root/'previews').glob('*/index.html'))[-1].as_uri())
    def click(name):
        p.get_by_role('button',name=name,exact=True).click()
    assert p.locator('.thumb').count()==3
    p.locator('#props select').first.select_option('research-engineering')
    assert p.locator('#stage .el').first.evaluate('el=>el.style.top')=='246px'
    click('撤销')
    with p.expect_file_chooser() as picker:
        click('添加图片')
    picker.value.set_files(str(Path(__file__).resolve().parents[1]/'assets/templates/huayan-classic/video-case.png'))
    p.wait_for_selector('#stage img')
    click('撤销')
    p.locator('#stage .el').first.dblclick()
    p.locator('#words').fill('调整后的标题')
    p.locator('#words').press('Tab')
    click('锁定本页')
    assert not p.locator('#stage .live').count()
    p.locator('.thumb').nth(2).click()
    p.locator('#stage .el').nth(1).click()
    p.locator('#props textarea').fill('方案|漏检|误检\n方案 A|7|4\n方案 B|6|3')
    p.locator('#props textarea').press('Tab')
    click('复制页')
    click('撤销')
    p.screenshot(path=str(root/'browser.png'))
    with p.expect_download() as save:
        click('下载修改稿')
    save.value.save_as(root/'edited.json')
    pages=json.loads((root/'edited.json').read_text())['slides']
    assert len(pages)==3 and pages[0]['locked'] and pages[0]['elements'][0]['text']=='调整后的标题'
    assert pages[2]['elements'][1]['rows'][1][1]=='7'
    assert pages[2]['elements'][2]['rows']==pages[2]['elements'][1]['rows']
    assert not errors,errors
    print('Browser round trip OK')
