# Verse for your name

Finds Tanach verses for a Hebrew name, for the custom of saying one at the end of the Amidah.

**Live page:** https://garrywayland.github.io/namepassukim/

You can download the name and verses as a JPG or PDF.

Everything is in `index.html`: the page, all of Tanach, the English and the fonts. It works offline. Only the "Look it up on Sefaria" button needs a connection; it uses Sefaria's public API and no key.

## Credits

- Hebrew: Miqra according to the Masorah, CC BY-SA 3.0. Changed here: qere reading only, cantillation removed.
- English: [The Koren Jerusalem Bible](https://www.korenpub.com/koren_en_usd/koren/tanakh-bible/the-koren-jerusalem-bible.html), © Koren Publishers Jerusalem, from Sefaria, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/): credit it and don't sell it. Changed to write Hashem and G-d and to spell some names more simply.
- Other English, one tap away on each verse: [Tanakh: The Holy Scriptures](https://jps.org/books/tanakh-the-holy-scriptures-blue/), © 1985 The Jewish Publication Society, from Sefaria, same licence. Changed the same way, and its notes are left out.
- Also, for the books they cover: the Metsudah Tanach (Metsudah Publications) and the translation by R. Shraga Silverstein, both from Sefaria, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), changed the same way.
- Name meanings matched with the Open Scriptures Hebrew Bible, CC BY 4.0, and Strong's dictionary.
- Fonts: Assistant and Noto Serif Hebrew, SIL Open Font License 1.1.
- Name meanings are linked on the page to their sources, mainly Chabad.org, Aish and Behind the Name.
- Yiddish and Mizrachi spellings were checked against the name lists in the *Beit Shmuel* (on Sefaria) where the name appears there. This is not guidance for writing a get or ketubah.

To change anything, start with `CLAUDE.md`. `index.html` is built from `src/` and `data/`.
