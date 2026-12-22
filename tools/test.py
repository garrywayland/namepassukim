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
    g.goto(P); g.wait_for_selector('#ways button', timeout=60000)
    ref = lambda: g.inner_text('#ref')
    def name(n): g.fill('#en', n); g.wait_for_timeout(300)
    assert ref() == 'Proverbs 31:18' and not reqs, (ref(), reqs)
    assert 'Psalms 140:6' in g.inner_text('#sid')
    assert g.inner_text('#eng').startswith('She perceives that') and 'Koren Jerusalem Bible' in g.content()
    # the siddur's verse comes first with a badge, but a harsh one isn't chosen for you
    top = lambda: g.inner_text('#list li:first-child strong')
    assert top().startswith('Psalms 140:6') and 'Siddur' in top(), top()
    name('Chaim'); assert ref().startswith('Psalms 34:8') and 'Siddur' in ref() and top().startswith('Psalms 34:8'), ref()
    # Rachel weeping for her children is a sad verse, but it is the one people know for the name
    name('Rachel'); g.click('[data-w=inside]'); assert ref() == 'Jeremiah 31:15' and top() == ref(), ref(); g.click('[data-w=ends]')
    name('Talia'); assert ref() == 'Proverbs 31:18'
    g.click('[data-w=hint]'); assert ref() == 'Deuteronomy 32:2', ref()
    g.click('[data-w=ends]'); g.click('#more'); g.wait_for_selector('#coms button'); assert 'stub' in g.inner_text('#tt')
    name('Golda'); assert g.input_value('#he') == 'גאלדא'; g.click('[data-a="גולדה"]'); assert g.input_value('#he') == 'גולדה'
    name('Mazal Tov'); assert g.input_value('#he') == 'מזל טוב' and not g.inner_text('#chips')
    name('Chaim Leib'); assert len(g.query_selector_all('#chips button')) == 2
    g.click('#card'); g.wait_for_timeout(600); assert len(g.query_selector_all('#pickv input')) == 2
    shot = lambda: g.evaluate("document.getElementById('cv').toDataURL()")
    assert max(g.evaluate("[...document.getElementById('cv').getContext('2d').getImageData(20, 700, 1, 1).data]")[:3]) < 250  # stone, not white
    a = shot(); g.uncheck('#chow'); assert shot() != a; g.check('#chow'); assert shot() == a
    for k, sig in (('jpg', b'\xff\xd8'), ('pdf', b'%PDF')):
        with g.expect_download() as d: g.click('#' + k)
        f = pathlib.Path(tempfile.mkdtemp()) / d.value.suggested_filename; d.value.save_as(f)
        assert f.read_bytes().startswith(sig) and f.stat().st_size > 50000, f
    g.click('#save'); g.reload(); g.wait_for_selector('#ways button'); assert 'Chaim' in g.inner_text('#slist')
    # a full name keeps a verse for each part and comes back after a reload
    name('Talia Bina Moshe'); assert len(g.query_selector_all('#chips button')) == 3
    g.click('#next'); first = ref(); g.click('#chips button:nth-child(2)'); g.click('#next'); second = ref()
    g.click('#chips button:nth-child(1)'); assert ref() == first, ref()
    g.click('#savefull'); g.reload(); g.wait_for_selector('#ways button'); name('Golda')
    want = g.inner_text('#nlist p').split('\n'); assert len(want) == 3 and first in want[0] and second in want[1], want
    g.click('#nlist [data-o]'); g.wait_for_timeout(600)
    on = [x.inner_text() for x in g.query_selector_all('#pickv label') if x.query_selector('input').is_checked()]
    assert on == want, (on, want); assert g.input_value('#en') == 'Talia Bina Moshe' and len(g.input_value('#cname').split()) == 3
    with g.expect_download() as d: g.click('#pdf')
    assert 'Talia-Bina-Moshe' in d.value.suggested_filename
    # edits made in the download panel are saved too
    g.query_selector_all('#pickv input')[1].uncheck(); g.fill('#cname', 'טליה בת משה'); g.click('#savename')
    assert len(g.query_selector_all('#nlist li')) == 1 and len(g.inner_text('#nlist p').split('\n')) == 2
    g.reload(); g.wait_for_selector('#ways button'); g.click('#nlist [data-o]'); g.wait_for_timeout(600)
    assert g.input_value('#cname') == 'טליה בת משה' and len(g.query_selector_all('#pickv input:checked')) == 2
    g.click('#nlist [data-x]'); assert not g.query_selector_all('#nlist li')
    g.set_viewport_size({'width': 360, 'height': 800}); assert g.evaluate('document.documentElement.scrollWidth') <= 360
    assert not errs, errs
    b.close(); print('all passed')
