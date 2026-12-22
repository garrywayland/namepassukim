"""Opens the built index.html from disk in Chromium and checks the main paths. Sefaria is stubbed.
Needs: pip install playwright && playwright install chromium (or set CHROME=/path/to/chrome)."""
import json, os, pathlib, tempfile
from playwright.sync_api import sync_playwright
P = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME'), args=['--no-sandbox'])
    g = b.new_page(viewport={'width': 1000, 'height': 900}); errs = []; reqs = []
    g.on('pageerror', lambda e: errs.append(str(e)))
    g.on('request', lambda r: reqs.append(r.url) if r.url.startswith('http') else None)
    def sefaria(r):
        o = [{'ref': 'Malbim on Proverbs 31:18:1'}] if '/links/' in r.request.url else {'versions': [{'versionTitle': 'Test', 'actualLanguage': 'en', 'languageFamilyName': 'english', 'text': 'stub'}]}
        r.fulfill(status=200, headers={'Access-Control-Allow-Origin': '*'}, content_type='application/json', body=json.dumps(o))
    g.route('https://www.sefaria.org/**', sefaria)
    ref = lambda: g.inner_text('#ref')
    def name(n): g.fill('#en', n); g.wait_for_timeout(300)
    def step(k): g.click(f'#sl li:nth-child({k}) button'); g.wait_for_timeout(100)
    def review(): g.click('#sl [data-r]'); g.wait_for_timeout(600)
    def reload(): g.reload(); g.wait_for_selector('#ways button', state='attached')
    rows = lambda: [x.inner_text().split('\n')[0] for x in g.query_selector_all('#pickv label') if x.query_selector('input').is_checked()]
    # a first visit shows only the name box
    g.goto(P); g.wait_for_function("document.querySelector('#known option')", timeout=60000)
    assert not g.is_visible('#stage') and not g.is_visible('#steps') and g.is_visible('#en')
    name('Talia'); assert ref() == 'Proverbs 31:18' and not reqs, (ref(), reqs)
    assert 'Psalms 140:6' in g.inner_text('#sid')
    assert g.inner_text('#eng').startswith('She perceives that') and 'Koren Jerusalem Bible' in g.content() and 'perceiveth' not in g.content()
    # two sections in Tanach order, harsh ones underneath; the siddur's verse is suggested unless it is harsh
    order = lambda l: g.evaluate("l => [...document.querySelectorAll(l + ' button[data-i]')].map(b => +b.dataset.i)", l)
    for l in ('#list', '#hlist'): assert len(order(l)) > 1 and order(l) == sorted(order(l)), l
    assert 'Psalms 140:6' in g.inner_text('#hlist') and 'Psalms 140:6' not in g.inner_text('#list') and 'AI interpretation' in g.inner_text('#hs')
    name('Chaim'); assert ref().startswith('Psalms 34:8') and 'Siddur' in ref(), ref()
    # any verse can be switched between Koren and the modern JPS, in the list and at the top alike
    name('Gavriel'); i = g.evaluate("[...document.querySelectorAll('#list button[data-i]')].find(b => b.innerText.includes('II Samuel 5:2')).dataset.i")
    line = lambda: g.inner_text(f'#list [data-e="{i}"]')
    assert 'thou wast he' in line(); at = ref(); g.click(f'#list [data-t="{i}"][data-v="j"]'); assert 'it was you who led' in line() and ref() == at
    g.click(f'#list button[data-i="{i}"]'); assert 'it was you who led' in g.inner_text('#eng')
    g.click('#etr [data-v="k"]'); assert 'thou wast he' in g.inner_text('#eng') and 'thou wast he' in line()
    # Metsudah and Silverstein are offered only where they have the verse
    opts = lambda i: g.evaluate("i => [...document.querySelectorAll(`#list [data-tr='${i}'] button`)].map(b => b.innerText)", i)
    assert opts(i) == ['Koren', 'JPS', 'Metsudah'], opts(i)
    g.click(f'#list [data-t="{i}"][data-v="m"]'); assert 'Yisroel, and Hashem said to you' in line(), line()
    psalm = g.evaluate("[...document.querySelectorAll('#list button[data-i]')].find(b => b.innerText.includes('Psalms 71:22')).dataset.i"); assert opts(psalm) == ['Koren', 'JPS', 'Silverstein']
    isaiah = g.evaluate("[...document.querySelectorAll('#list button[data-i]')].find(b => b.innerText.includes('Isaiah 47:4')).dataset.i"); assert opts(isaiah) == ['Koren', 'JPS']
    # Rachel weeping for her children is a sad verse, but it is the one people know for the name
    name('Rachel'); g.click('[data-w=inside]'); assert ref() == 'Jeremiah 31:15', ref()
    # a new name starts again at first and last letter
    name('Talia'); assert ref() == 'Proverbs 31:18' and g.get_attribute('#ways .on', 'data-w') == 'ends'
    g.fill('#word', '!!'); g.wait_for_timeout(500); assert g.inner_text('#ways .on b') == '0'
    g.fill('#word', ''); g.wait_for_timeout(500); g.click('[data-w=hint]'); assert ref() == 'Deuteronomy 32:2', ref()
    g.click('[data-w=ends]'); g.click('#more'); g.wait_for_selector('#coms button'); assert 'stub' in g.inner_text('#tt')
    name('Golda'); assert g.input_value('#he') == 'גאלדא'; g.click('[data-a="גולדה"]'); assert g.input_value('#he') == 'גולדה'
    name('Mazal Tov'); assert g.input_value('#he') == 'מזל טוב' and len(g.query_selector_all('#sl li')) == 2
    name('Talia Xyzzy'); assert 'Xyzzy' in g.inner_text('#msg') and 'Talia' not in g.inner_text('#msg')
    # choose a verse for each name in turn, then review
    name('Talia Bina Moshe'); assert len(g.query_selector_all('#sl li')) == 4 and 'Verse 1 of 3' in g.inner_text('#sh')
    g.click('#next'); first = ref().split('Siddur')[0].strip(); assert '✓' not in g.inner_text('#sl')  # looking is not choosing
    g.click('#use'); assert 'Verse 2 of 3' in g.inner_text('#sh'); g.click('#next'); second = ref().split('Siddur')[0].strip()
    g.click('#use'); assert 'Verse 3 of 3' in g.inner_text('#sh') and g.inner_text('#use').endswith('review')
    step(1); assert ref().startswith(first), ref()
    reload(); assert first in g.inner_text('#sl') and second in g.inner_text('#sl')  # choices survive a reload
    review(); assert g.is_visible('#cv') and not g.is_visible('#stage') and 'Suggested' in g.inner_text('#pickv')
    g.click('#pickv .pv:nth-child(3) button'); assert 'Verse 3 of 3' in g.inner_text('#sh'); g.click('#use'); g.wait_for_timeout(600)
    assert g.is_visible('#review') and 'Suggested' not in g.inner_text('#pickv')
    shot = lambda: g.evaluate("document.getElementById('cv').toDataURL()")
    assert max(g.evaluate("[...document.getElementById('cv').getContext('2d').getImageData(20, 700, 1, 1).data]")[:3]) < 250  # stone, not white
    a = shot(); g.uncheck('#chow'); assert shot() != a; g.check('#chow'); assert shot() == a
    for k, sig in (('jpg', b'\xff\xd8'), ('pdf', b'%PDF')):
        with g.expect_download() as d: g.click('#' + k)
        f = pathlib.Path(tempfile.mkdtemp()) / d.value.suggested_filename; d.value.save_as(f)
        assert 'Talia-Bina-Moshe' in f.name and f.read_bytes().startswith(sig) and f.stat().st_size > 50000, f
    g.click('#admire'); g.wait_for_selector('#full img'); assert g.is_visible('#full'); g.click('#full button'); assert not g.is_visible('#full')
    a = shot(); g.click('#pickv .pv:nth-child(1) [data-v="j"]'); assert shot() != a; g.click('#savename'); g.click('#pickv .pv:nth-child(1) [data-v="k"]'); assert shot() == a
    reload(); g.click('#nlist [data-o]'); g.wait_for_timeout(600); assert g.get_attribute('#pickv .pv:nth-child(1) [data-v="j"]', 'aria-pressed') == 'true'
    g.click('#pickv .pv:nth-child(1) [data-v="k"]')
    # the English can be typed over, and the translations are still there to go back to
    a = shot(); g.click('#pickv .pv:nth-child(2) [data-ed]'); was = g.input_value('#pickv textarea'); g.fill('#pickv textarea', 'My <b>own</b> words')
    assert shot() != a and g.inner_text('#pickv .pv:nth-child(2) .tr .on') == 'My wording'
    g.click('#savename'); reload(); review(); assert g.inner_text('#pickv .pv:nth-child(2) .tr .on') == 'My wording'
    step(2); assert g.inner_text('#eng') == 'My <b>own</b> words'; review()
    g.click('#pickv .pv:nth-child(2) [data-v="k"]'); assert shot() == a
    g.click('#nlist [data-o]'); g.wait_for_timeout(600); assert g.inner_text('#pickv .pv:nth-child(2) .tr .on') == 'My wording'
    g.click('#pickv .pv:nth-child(2) [data-ed]'); g.fill('#pickv textarea', ''); assert g.inner_text('#pickv .pv:nth-child(2) .tr .on') == 'Koren' and shot() == a
    g.click('#nlist [data-x]'); g.click('#pickv .pv:nth-child(2) [data-ed]')
    # Hashem's name is short unless asked for, and the choice is kept
    assert not g.is_checked('#cshem') and 'יְהֹוָה' not in g.inner_text('#list'); g.check('#cshem'); step(1); assert g.is_checked('#shem')
    reload(); assert g.is_checked('#shem'); name('Chaim'); assert 'ה׳' not in g.inner_text('#big') and 'יְהֹוָה' in g.inner_text('#big')
    g.uncheck('#shem'); assert 'ה׳' in g.inner_text('#big') and 'יְהֹוָה' not in g.inner_text('#big')
    # the other names are shortened too, and ordinary words that look like them are not
    name('Gavriel'); big = lambda: g.evaluate("document.querySelector('#big').textContent.replace(/[\u0591-\u05bd\u05bf-\u05c7]/g, '')")
    assert 'אלקי' in big() and 'אלהי' not in big(), big(); g.check('#shem'); assert 'אלהי' in big(); g.uncheck('#shem')
    # a name hidden across a word break is found even when it is also a whole word earlier in the verse
    name('Miriam'); g.click('[data-w="hidden"]'); g.wait_for_timeout(300)
    for more in ('#all', '#hall'):
        while g.is_visible(more): g.click(more)
    assert g.locator('#find [data-i="4691"]').count() == 1
    # the list comes before the Previous and Next buttons
    assert g.evaluate("!!(document.querySelector('#list').compareDocumentPosition(document.querySelector('#next')) & 4)")
    name('Talia Bina Moshe')
    for v in (first, second):
        while not ref().startswith(v): g.click('#next')
        g.click('#use')
    g.click('#use'); g.wait_for_timeout(600)
    # saved, reopened after a reload, edited and removed
    want = rows(); assert len(want) == 3 and first in want[0] and second in want[1], want
    g.click('#savename'); assert 'Saved' in g.inner_text('#cmsg'); name('Golda'); reload(); g.click('#nlist [data-o]'); g.wait_for_timeout(600)
    assert rows() == want, (rows(), want); assert g.input_value('#en') == 'Talia Bina Moshe'
    g.query_selector_all('#pickv input')[1].uncheck(); g.fill('#cname', 'טליה בת משה'); assert 'בינה' in g.inner_text('#cmsg'); g.click('#savename')
    assert len(g.query_selector_all('#nlist li')) == 1 and len(g.inner_text('#nlist p').split('\n')) == 2
    reload(); g.click('#nlist [data-o]'); g.wait_for_timeout(600)
    assert g.input_value('#cname') == 'טליה בת משה' and len(rows()) == 2
    g.click('#nlist [data-x]'); assert not g.query_selector_all('#nlist li')
    # a name with no first and last letter verse still gets one in a full name, the same as on its own
    name('Amos'); own = ref().split('Siddur')[0].strip(); name('Talia Amos'); review(); assert len(rows()) == 2 and own in rows()[1], (own, rows())
    name('Judah'); own = ref().split('Siddur')[0].strip(); name('Talia Judah'); review(); assert own in rows()[1], (own, rows())
    step(1); g.click('#save'); reload(); assert 'Talia' in g.inner_text('#slist')
    # says so when the browser can't save
    g.evaluate("void (Storage.prototype.setItem = () => { throw new Error('full') })"); review(); g.click('#savename'); assert 'Couldn’t save' in g.inner_text('#cmsg')
    assert g.evaluate('document.documentElement.scrollWidth') <= 1000
    g.set_viewport_size({'width': 360, 'height': 800}); assert g.evaluate('document.documentElement.scrollWidth') <= 360
    step(1); assert g.evaluate('document.documentElement.scrollWidth') <= 360
    assert not errs, errs
    b.close(); print('all passed')
