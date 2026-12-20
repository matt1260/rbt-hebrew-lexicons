# RBT Hebrew Lexicons

Open data from five Hebrew lexicons of the 19th and early 20th centuries, digitized by the
[Real Bible Translation Project](https://www.realbible.tech) (RBT). Each one is linked to Strong's numbers, and
the Fürst and Gesenius entries are linked to scans of their printed pages.

The files are in the **[Releases](https://github.com/matt1260/rbt-hebrew-lexicons/releases/latest)**,
not in the git history. Browse them online in the [RBT lexicon](https://read.realbible.tech/lexicon/hebrew/).

| Dataset | Rows | What it is |
|---|---|---|
| `fuerst` | 15,556 | Julius Fürst, *A Hebrew & Chaldee Lexicon to the Old Testament* (tr. S. Davidson, 1867). Headword, pointing, transliteration, part of speech, short definition, root, Strong's numbers, page. |
| `fuerst_strongs` | 15,272 | Links from Strong's numbers to Fürst entries, with confidence and basis. |
| `gesenius_tregelles` | 7,506 | Wilhelm Gesenius, *Hebrew and Chaldee Lexicon to the Old Testament Scriptures* (tr. S. P. Tregelles, 1857). Same fields as Fürst. **Not yet proofread.** |
| `gesenius_buhl` | 17,937 | Gesenius, *Hebräisches und aramäisches Handwörterbuch*, 17th ed. by Frants Buhl (1915). Every entry's full German text, with an English translation made by AI, plus Strong's numbers. |
| `gesenius_buhl_pages` | 1,022 | The same book page by page, front matter included. |
| `bdb` | 8,037 | Brown, Driver and Briggs, *A Hebrew and English Lexicon of the Old Testament* (1906), as HTML, keyed by Strong's number. |
| `klein_strongs` | 5,336 | Links from Strong's numbers to entries of Klein's *Comprehensive Etymological Dictionary* on Sefaria. Links and headwords only. |

## The Fürst and Gesenius entries are short extracts. Use the page scans.

Each Fürst and Gesenius (Tregelles) row holds a **short extract** of the dictionary article: the headword,
grammar, and a condensed definition. The printed articles are much longer. They give cognates,
derivations, verse references, and the author's own arguments.

So every row names the page it came from:

- `source_page` is the file name of the page scan, e.g. `fuerst_lex_0276.jpg`.
- `scan_url` opens the same page in the online reader.

The full sets of page scans are release downloads:

| File | Pages | Size |
|---|---|---|
| `fuerst-1867-page-scans.zip` | 1,559 | 1.75 GB |
| `gesenius-tregelles-1857-page-scans.zip` | 729 | 1.84 GB |

Unzip and look up `source_page` in the folder (`fuerst_lex/` or `gesenius_lex/`). The Gesenius–Buhl
entries carry the full text, and their `scan` column links to the page on the
[Internet Archive](https://archive.org/details/hebrischesunda00geseuoft).

## Data files

Each release has the same tables in three formats:

- `rbt-hebrew-lexicons-jsonl.zip`: one gzipped JSON Lines file per table (every field, UTF-8), plus `manifest.json`.
- `rbt-hebrew-lexicons-csv.zip`: one CSV per table, for spreadsheets.
- `rbt-hebrew-lexicons-sqlite.zip`: one SQLite database holding every table, plus an `about` table.

```python
import gzip, json
fuerst = [json.loads(line) for line in gzip.open('fuerst.jsonl.gz', 'rt', encoding='utf-8')]
```

```sql
-- sqlite3 rbt-hebrew-lexicons.sqlite
SELECT f.hebrew_word, f.definition, f.scan_url
FROM fuerst_strongs s JOIN fuerst f ON f.id = s.fuerst_id
WHERE s.strongs = 'H1265';
```

Strong's numbers are written `H1265`. Some carry a letter, e.g. `H7280a`. All values in the SQLite
file are stored as text.

## How it was made

The Fürst and Gesenius (Tregelles) pages were read by AI with the
[AI Hebrew Lexicon Entry Extractor](https://github.com/matt1260/AI-Hebrew-Lexicon-Entry-Extractor-Tool).
A second AI pass then checked each Fürst entry against its page and corrected the ones it flagged
(`status` = `valid`). The Gesenius entries have not been through that pass yet (`unchecked`).

Gesenius–Buhl was read from the Internet Archive scan. The German was transcribed and translated into
English by AI, and its entries were linked to Strong's numbers automatically.
Expect OCR and translation errors in all of these tables. Check the page scan before you quote an entry.

`tools/export_from_rbt.py` is the script that writes the release files from the RBT database.

## Licence

- **Data and our transcriptions**: [CC BY 4.0](LICENSE). You may copy, change and reuse them for any
  purpose, including commercial use, if you credit "Real Bible Translation Project, realbible.tech".
- **Page scans**: they reproduce printed books from 1857, 1867 and 1915 that are in the public domain.
  Use them freely.
- **Klein**: only our Strong's links and the headwords are here. Klein's dictionary text on Sefaria is
  CC BY-NC and is not included.
- **Code** in `tools/`: MIT.

## Citation

See [CITATION.cff](CITATION.cff), or cite:

> Real Bible Translation Project. *RBT Hebrew Lexicons* (2026). https://github.com/matt1260/rbt-hebrew-lexicons
