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
    g.click('[data-w=hint]'); assert ref() == 'Deuteronomy 32:2', ref()
    g.click('[data-w=ends]'); g.click('#more'); g.wait_for_selector('#coms button'); assert 'stub' in g.inner_text('#tt')
    name('Golda'); assert g.input_value('#he') == 'גאלדא'; g.click('[data-a="גולדה"]'); assert g.input_value('#he') == 'גולדה'
    name('Mazal Tov'); assert g.input_value('#he') == 'מזל טוב' and not g.inner_text('#chips')
    name('Chaim Leib'); assert len(g.query_selector_all('#chips button')) == 2
    g.click('#card'); g.wait_for_timeout(600); assert len(g.query_selector_all('#pickv input')) == 2
    for k, sig in (('jpg', b'\xff\xd8'), ('pdf', b'%PDF')):
        with g.expect_download() as d: g.click('#' + k)
        f = pathlib.Path(tempfile.mkdtemp()) / d.value.suggested_filename; d.value.save_as(f)
        assert f.read_bytes().startswith(sig) and f.stat().st_size > 50000, f
    g.click('#save'); g.reload(); g.wait_for_selector('#ways button'); assert 'Chaim' in g.inner_text('#slist')
    g.set_viewport_size({'width': 360, 'height': 800}); assert g.evaluate('document.documentElement.scrollWidth') <= 360
    assert not errs, errs
    b.close(); print('all passed')
