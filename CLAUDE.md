# Verse for your name

A static page that finds Tanach verses for a Hebrew name, for the custom of saying one at the end of the Amidah.
Live: https://garrywayland.github.io/namepassukim/ (GitHub Pages, branch `main`, root folder). Pushing to `main` deploys.

## Rules

- `index.html` in the root is **generated**. Edit `src/index.html` or `data/`, then build. Commit both.
- One self-contained file: no framework, no CDN, no server, no API key. It must open from disk and work offline. Only the Sefaria button uses the network, and only when pressed.
- `verses.json`, `english.json` and the other translations, `siddur.json`, `lemmas.json` and `names.json` refer to verses by **row number**. Never add, remove or reorder rows in `verses.json`.
- Keep the localStorage keys `vfn-saved`, `vfn-names` and `vfn-last` and their shapes, or migrate them. People have saved verses.
- Escape all text put into HTML with `esc()`. Text from Sefaria goes through `plain()` and `textContent`.
- Don't invent name meanings or spellings. Each meaning needs a source link in `s`; leave `m` out if none is found.
- British spelling in the interface. Write G-d and Hashem in English text.

## Commands

    python3 tools/build_names.py   # after editing data/names-source.json or verse ratings
    python3 tools/build.py         # always, writes index.html
    python3 tools/test.py          # needs playwright; set CHROME=/path/to/chrome if needed

## Files

- `src/index.html`: all markup, CSS and script. `/*FONTS*/`, `TANACH_DATA` and `STONE_JPG` are filled in by the build.
- `data/verses.json`: 23,204 rows of `[book, chapter, verse, Hebrew, tone, score]`. Book is an index into the list `B` in the script. Tone: 0 harsh, 1 plain, 2 warm. Qere reading, no cantillation, Sefaria's verse numbering (Joshua 21:36-37 omitted, as Sefaria has no text there).
- `data/english.json`: The Koren Jerusalem Bible, same row order, made by `tools/build_english.py` (needs the network; not part of a normal build). CC BY-NC: keep the credit on the page and on the download, and don't sell anything that uses it.
- `data/jps.json`, `data/metsudah.json`, `data/silverstein.json`: other translations, same row order, also made by `tools/build_english.py`. JPS (1985, CC BY-NC) has every verse. Metsudah (CC BY: Torah, Judges, Samuel, I Kings, Megillot; II Kings left out because its licence is unknown) and Silverstein (CC BY: Torah, Ketuvim) are empty where there is no text. Each verse starts in Koren; `TR` holds the switched rows, `eng()` gives the text and `tr()` draws the switch. Kept in `vfn-last` as `t` and in `vfn-names` as a third item. Wording typed in the review is translation `o`: `TX.o` holds the text and `BASE` what it started from (`o` in `vfn-last`, fourth and fifth items in `vfn-names`).
- Hashem's names are shown in the usual short forms (ה׳, אלקים, א-ל and so on) unless the reader ticks the box. `brief()` decides by the vowels which words are names; `tidy()` and `shem()` apply it. The data keeps the full spelling, and matching uses that. `vfn-last` keeps the tick as `f`.
- `data/siddur.json`: rows of the 106 verses in a modern siddur's list (pp. 718-720). Its footnote prints Psalms 77:7 for the resh-tav verse; the verse quoted is 77:17, which is what we use.
- `data/names-source.json`: **edit names here.** `en` spellings (comma and space between), `he`, `alt` spellings, `m` meaning, `w` related Hebrew words shown to users, `strongs` numbers that find hint verses, `pin` verses to put first, `s` `[site, url]` sources, `bs` `[spelling, url]` in the Beit Shmuel.
- `data/names.json`: generated from it.
- `img/stone.jpg`: the stone background of the download page, faded panel included. `paint()` draws the frame at the same place.
- `data/lemmas.json`: Strong's number to rows and word forms, from the Open Scriptures Hebrew Bible. The commonest words are left out.

## How it works

- The page goes in steps: type the full name, choose a verse for each name, review. `steps()` draws the step boxes, `show('pick'|'review')` switches between them, `goName()` opens one name. `picks` holds the chosen verses and `suggest()` gives the verse for a name nobody has chosen for yet, the same one its own step shows first.
- `vfn-last` also keeps the choices in `p`, `[[one name, [verse refs]], ...]`; older saves have no `p`.
- The list has two sections, neutral or positive and then harsh (tone 0), each in Tanach order and not ranked. `score` only decides which verse is shown first and suggested.
- `compute()` fills `R`, one map per way of matching: `ends`, `inside`, `hint`, `hidden`, `letters`. Final letters are normalised by `norm()`.
- `heb()` highlights the letters, `stage()` shows one verse, `draw()` draws the list.
- `known()` picks the name entry. Spellings can belong to two names (Rachel and Rochel), so the English box decides.
- `sef()` calls Sefaria's public API: `/api/v3/texts/` and `/api/links/`.
- `paint()` draws the download page on a canvas in units of 1/1000 of its width and shrinks the text to fit. `pdfBlob()` wraps that JPG in a one-page PDF by hand, so the PDF's text can't be selected.

## Known weak points, most useful first

1. **Tone is a word count on the old English (JPS 1917)**, so it puts some good verses in the harsh section and passes some odd ones. The page calls this an AI interpretation, at the owner's request. The siddur's list and the ten top verses for each letter pair in `names-source.json` were corrected by reading; the owner is still reviewing the harsh ones. Next: the verses below the top ten, and the other ways of matching. `KNOWN` in `src/index.html` puts a well-known verse first for one name only.
2. **Mizrachi names are thin.** Masoud, Masouda, Jamila, Farcha and Aisha rest on an informal forum. *Shem Chadash* (R. Masoud Chai Ben Shimon, Cairo) would be a better source. Iraqi, Persian and Yemenite names are mostly missing.
3. About 22 meanings have no source link and about 33 names have no meaning.
4. The history section relies on modern articles, not on the original books. *Sefer Ben Zion* (Amsterdam, 1690) hasn't been checked directly.
5. "Name in the verse" ignores vowels, so Asher also matches the word "asher".
6. Not installable yet: no manifest or service worker, so the website needs a connection the first time and may need one later.

Ideas not started: links that open on a given name or verse (use the URL hash), and more card designs.
