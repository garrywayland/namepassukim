"""src/index.html + data + fonts + img -> index.html, the single file that GitHub Pages serves."""
import base64, gzip, json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
data = {k: json.loads((R / f'data/{k}.json').read_text(encoding='utf-8')) for k in ('siddur', 'names', 'verses', 'english', 'jps', 'metsudah', 'silverstein')}
assert len(data['verses']) == len(data['english']) == len(data['jps']) == len(data['metsudah']) == len(data['silverstein'])
z = base64.b64encode(gzip.compress(json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0)).decode()
css = ''
for fam, stem, ws in (('Assistant', 'assistant-latin', (400, 600, 700)), ('Noto Serif Hebrew', 'noto-serif-hebrew-hebrew', (500, 600))):
    for w in ws:
        b = base64.b64encode((R / f'fonts/{stem}-{w}-normal.woff2').read_bytes()).decode()
        css += f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{b}) format('woff2')}}\n"
s = (R / 'src/index.html').read_text(encoding='utf-8')
for mark, val in (('/*FONTS*/\n', css), ('TANACH_DATA', z), ('STONE_JPG', 'data:image/jpeg;base64,' + base64.b64encode((R / 'img/stone.jpg').read_bytes()).decode())):
    assert s.count(mark) == 1, mark
    s = s.replace(mark, val)
(R / 'index.html').write_text(s, encoding='utf-8')
print(f'index.html {len(s.encode()) / 1e6:.1f} MB')
