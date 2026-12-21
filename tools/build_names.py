"""data/names-source.json -> data/names.json: finds the verses that hint at each name's meaning."""
import json, pathlib, re
D = pathlib.Path(__file__).resolve().parent.parent / 'data'
load = lambda f: json.loads((D / f).read_text(encoding='utf-8'))
BOOKS = 'Genesis,Exodus,Leviticus,Numbers,Deuteronomy,Joshua,Judges,I Samuel,II Samuel,I Kings,II Kings,Isaiah,Jeremiah,Ezekiel,Hosea,Joel,Amos,Obadiah,Jonah,Micah,Nahum,Habakkuk,Zephaniah,Haggai,Zechariah,Malachi,Psalms,Proverbs,Job,Song of Songs,Ruth,Lamentations,Ecclesiastes,Esther,Daniel,Ezra,Nehemiah,I Chronicles,II Chronicles'.split(',')
V, LEM = load('verses.json'), dict(load('lemmas.json'))
AT = {f'{BOOKS[v[0]]} {v[1]}:{v[2]}': i for i, v in enumerate(V)}
con = lambda x: re.sub('[^א-ת]', '', x)
words = lambda i: {con(w) for w in re.split('[ ־]+', V[i][3])}
out = []
for n in load('names-source.json'):
    hit, forms = {}, set()
    for num in n.get('strongs', []):
        for i, *f in LEM.get(num, []):
            hit.setdefault(i, set()).add(num); forms.update(f)
    pin = [AT[p] for p in n.get('pin', []) if AT[p] in hit]
    ids = pin + sorted(set(hit) - set(pin), key=lambda i: (-(V[i][5] + 4 * (len(hit[i]) - 1)), i))
    ids = [i for i in ids if V[i][4] > 0][:60] + [i for i in ids if V[i][4] == 0][:12]
    seen = set().union(*map(words, ids)) if ids else set()
    e = {k: n[k] for k in ('en', 'he', 'alt', 's', 'bs') if k in n}
    out.append({**e, 'm': n.get('m', ''), 'w': n.get('w', ''), 'f': sorted(forms & seen), 'v': ids})
(D / 'names.json').write_text('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in out) + '\n]\n', encoding='utf-8')
print(len(out), 'names')
