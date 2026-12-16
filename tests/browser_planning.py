"""Check the offline preview generated from tests/planning-story.json."""
import shutil
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('google-chrome'))
    page = browser.new_page(viewport={'width':1500,'height':1000})
    errors = []
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto(Path(sys.argv[1]).resolve().as_uri())
    page.set_default_timeout(3000)
    page.get_by_text('内容审阅 · 已记录审阅').click()
    page.get_by_text('连读标题与主线 · 起承转合').click()
    page.get_by_text('样本只能提示排查方向').wait_for()
    page.get_by_text('论证图 · 前提').click()
    page.get_by_text('Q + C + A → D').wait_for()
    page.get_by_text('证据与反证').click()
    page.get_by_text('教学模拟表 A-C 行').wait_for()
    page.get_by_text('角色质疑与读者测试').click()
    page.get_by_text('何时值得继续排查').wait_for()
    page.evaluate("edit(()=>deck.slides[1].notes='changed')")
    page.get_by_text('内容已编辑，重新审阅').wait_for()
    assert not page.get_by_text('内容审阅 · 已记录审阅').count()
    assert not errors, errors
    browser.close()
