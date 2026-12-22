"""Downloads four translations from Sefaria, one line per row of verses.json, footnotes left out:
Koren Jerusalem Bible -> english.json and the modern JPS Tanakh -> jps.json (CC BY-NC, all of Tanach),
Metsudah -> metsudah.json and R. Shraga Silverstein -> silverstein.json (CC BY, some books; empty where there is none).
Changes to the text: Hashem and G-d; ch and tz for Koren's dotted h and z, which our font lacks; k for its q (Yitzchak); plain apostrophes."""
import collections, json, pathlib, re, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
R = pathlib.Path(__file__).resolve().parent.parent
B = re.search(r"BOOKS = '([^']+)'", (R / 'tools/build_names.py').read_text(encoding='utf-8'))[1].split(',')
V = json.loads((R / 'data/verses.json').read_text(encoding='utf-8')); last = collections.Counter()
for v in V: last[v[0]] = max(last[v[0]], v[1])
def get(i, title):
    ref = urllib.parse.quote(f'{B[i]}.1-{last[i]}' if last[i] > 1 else f'{B[i]}.1')
    for go in range(4):
        try:
            with urllib.request.urlopen(f'https://www.sefaria.org/api/v3/texts/{ref}?version=english%7C{urllib.parse.quote(title)}', timeout=60) as r: x = json.load(r)['versions'][0]
            break
        except OSError:
            if go == 3: raise
            time.sleep(2)
    assert x['versionTitle'] == title, B[i]
    return x['text'] if last[i] > 1 else [x['text']]
def tidy(s):
    s = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s).replace('\xad', '')).strip()
    for a, b in (('Ĥ', 'Ch'), ('Ḥ', 'Ch'), ('ĥ', 'ch'), ('Ż', 'Tz'), ('ż', 'tz'), ('῾', '‘'), ('᾽', '’')): s = s.replace(a, b)
    # Koren's q for kuf: always before a letter other than u, and in the few names that have qu
    s = re.sub(r"\b(Laqqum|Chavaqquq|Aqquv|Chaqufa|Yequti|Qushayahu)", lambda m: m[0].replace('q', 'k').replace('Q', 'K'), s)
    s = re.sub(r'q(?!u)', 'k', re.sub(r'Q(?!u)', 'K', s))
    s = re.sub(r'\bAdonay\b', 'Hashem', s)
    s = re.sub(r'\b[Tt]he Lord\b', 'Hashem', s)
    s = re.sub(r'(?<!\bmy )(?<!\bMy )(?<!\bour )(?<!\bthy )(?<!\bhis )(?<!\btheir )(?<!\bgood )\bLord\b(?! of lords)', 'Hashem', s)
    return re.sub(r'\bGod\b', 'G-d', s)
class Text(HTMLParser):
    """Leaves out footnotes and their markers, which can have italics inside."""
    def __init__(self): super().__init__(); self.out, self.skip = [], []
    def handle_starttag(self, t, a):
        if t == 'br': self.out.append(' ')
        elif self.skip or t == 'sup' or dict(a).get('class') == 'footnote': self.skip.append(t)
    def handle_endtag(self, t):
        if self.skip and self.skip[-1] == t: self.skip.pop()
    def handle_data(self, d):
        if not self.skip: self.out.append(d)
def tidy_jps(s):
    p = Text(); p.feed(s); p.close(); assert not p.skip, s
    s = ''.join(p.out)
    for a, b in (('Ḥ', 'Ch'), ('ḥ', 'ch'), ('Ṣ', 'Tz'), ('ṣ', 'tz')): s = s.replace(a, b)
    s = re.sub(r'\b(?:[Tt]he )?LORD\b|\b[Tt]he Lord\b', 'Hashem', s)
    s = re.sub(r'\bLord GOD\b', 'Hashem G-d', s)
    s = re.sub(r'(?<!\b[Mm]y )(?<!\b[Oo]ur )(?<!\b[Yy]our )\bLord\b(?! supreme)', 'Hashem', s).replace('יהוה', 'Hashem')
    s = re.sub(r'^\{\d+\} ', '', s)  # other verse numbers, in Ezekiel 24
    s = re.sub(r'\bG(?:od|OD)\b', 'G-d', s).replace('the Hashem', 'Hashem')
    return re.sub(r'\s+', ' ', s).strip()
def tidy_rest(s):
    """Metsudah writes Adonoy and Elohim; Silverstein writes L-rd and G-d, sometimes with a space or a special hyphen."""
    p = Text(); p.feed(s); p.close(); assert not p.skip, s
    s = re.sub(r'\s+', ' ', re.sub('[\u00af\u05c0\u00ad]', '', ''.join(p.out)).replace('\u2011', '-')).strip()
    s = re.sub(r'\bL[ -]rd\b', 'Lord', s); s = re.sub(r'\bG d\b|\bGod\b', 'G-d', s)
    s = re.sub(r'\b(?:[Tt]he )?(?:Adonoy|LORD)\b|\b[Tt]he Lord\b', 'Hashem', s).replace('Elohim', 'Elokim')
    return re.sub(r'(?<!\b[Mm]y )(?<!\b[Oo]ur )(?<!\b[Yy]our )(?<!\b[Hh]is )\bLord\b(?! (?:of|over) (?:the )?lords)', 'Hashem', s)
b = B.index
# II Kings is left out of Metsudah: Sefaria doesn't know its licence
PARTS = {
    'english': (tidy, {'The Koren Jerusalem Bible': range(39)}),
    'jps': (tidy_jps, {'Tanakh: The Holy Scriptures, published by JPS': range(39)}),
    'metsudah': (tidy_rest, {'Metsudah Chumash, Metsudah Publications, 2009': range(5), 'The Metsudah Tanach series, Lakewood, N.J': range(b('Judges'), b('II Kings')),
                             'The Metsudah Five Megillot, Lakewood, N.J., 2001': range(b('Song of Songs'), b('Daniel'))}),
    'silverstein': (tidy_rest, {'The Rashi chumash by Rabbi Shraga Silverstein': range(5), 'The Rashi Ketuvim by Rabbi Shraga Silverstein': range(b('Psalms'), 39)}),
}
for name, (clean, books) in PARTS.items():
    todo = [(i, t) for t, r in books.items() for i in r]
    T = dict(zip((i for i, _ in todo), ThreadPoolExecutor(4).map(lambda x: get(*x), todo)))
    def verse(b, c, n):
        try: return clean(T[b][c - 1][n - 1] or '')
        except (KeyError, IndexError): return ''
    out = [verse(*v[:3]) for v in V]
    assert name in ('metsudah', 'silverstein') or all(out)
    (R / f'data/{name}.json').write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8')
    print(name, sum(map(bool, out)), 'verses')
