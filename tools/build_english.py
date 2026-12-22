"""Downloads the Koren Jerusalem Bible (CC BY-NC) from Sefaria -> data/english.json, one line per row of verses.json.
Changes to the text: Hashem and G-d; ch and tz for Koren's dotted h and z, which our font lacks; k for its q (Yitzchak); plain apostrophes."""
import collections, json, pathlib, re, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parent.parent
B = re.search(r"BOOKS = '([^']+)'", (R / 'tools/build_names.py').read_text(encoding='utf-8'))[1].split(',')
V = json.loads((R / 'data/verses.json').read_text(encoding='utf-8')); last = collections.Counter()
for v in V: last[v[0]] = max(last[v[0]], v[1])
def get(i):
    ref = urllib.parse.quote(f'{B[i]}.1-{last[i]}' if last[i] > 1 else f'{B[i]}.1')
    for go in range(4):
        try:
            with urllib.request.urlopen(f'https://www.sefaria.org/api/v3/texts/{ref}?version=english%7CThe%20Koren%20Jerusalem%20Bible', timeout=60) as r: x = json.load(r)['versions'][0]
            break
        except OSError:
            if go == 3: raise
            time.sleep(2)
    assert x['versionTitle'] == 'The Koren Jerusalem Bible', B[i]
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
T = list(ThreadPoolExecutor(3).map(get, range(len(B))))
out = [tidy(T[b][c - 1][n - 1]) for b, c, n, *_ in V]
assert all(out)
(R / 'data/english.json').write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8')
print(len(out), 'verses')
