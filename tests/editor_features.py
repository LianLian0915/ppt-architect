"""Optional local Chrome regression. Input is a generated demo preview and a test MP4."""
import sys
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('google-chrome'))
    p=browser.new_page(viewport={'width':1500,'height':1000})
    p.set_default_timeout(9000)
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.goto(sorted((root/'previews').glob('*/index.html'))[-1].as_uri())
    def hit(name):
        p.get_by_role('button',name=name,exact=True).click()
    hit('新增页')
    hit('添加公式')
    p.locator('#props label').filter(has_text='符号 1').locator('input').fill('y')
    p.keyboard.press('Tab')
    assert p.locator('#stage math').text_content()=='y'
    for tag,children,output in [('f',['num','den'],'mfrac'),('sSubSup',['e','sub','sup'],'msubsup'),
                                ('rad',['e'],'msqrt'),('m',['mr'],'mtable')]:
        contents=''.join(f'<m:{t}><m:r><m:t>x</m:t></m:r></m:{t}>' for t in children)
        xml=f'<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:{tag}>{contents}</m:{tag}></m:oMath>'
        assert p.evaluate('(x)=>!!mathView(x[0]).querySelector(x[1])',[xml,output])
    with p.expect_file_chooser() as picker:
        hit('添加图片')
    picker.value.set_files(str(root/'pic.png'))
    el=p.locator('#props label').filter(has_text='裁左').locator('input')
    el.fill('15')
    el.press('Tab')
    assert '15%' in p.locator('#stage img').evaluate('n=>n.style.clipPath')
    hit('添加视频')
    with p.expect_file_chooser() as picker:
        hit('嵌入 MP4')
    picker.value.set_files(str(root/'test.mp4'))
    p.wait_for_selector('#stage video')
    p.locator('.thumb').nth(2).click()
    p.locator('#stage .el').nth(1).click()
    p.locator('#stage .el').nth(3).click(modifiers=['Shift'])
    hit('顶')
    assert p.evaluate("current().elements[1].y===current().elements[3].y")
    hit('连接首项到次项')
    assert p.evaluate('current().links.length')==1
    with p.expect_file_chooser() as picker:
        hit('打开草稿')
    picker.value.set_files(str(root/'deck.json'))
    p.wait_for_function('deck.slides.length===3')
    # Test the queued writer with an in-memory stand-in; never overwrite a local file.
    p.evaluate('''() => {window.captured='';
      syncFile={createWritable:async()=>({write:async data=>window.captured=data,close:async()=>{}})};
      edit(()=>current().notes='同步测试');
    }''')
    p.wait_for_function("window.captured && JSON.parse(window.captured).slides[0].notes==='同步测试'")
    assert not errors,errors
    print('Editor features OK')
