# RBT Hebrew Lexicons

Open data from five Hebrew lexicons of the 19th and early 20th centuries, digitized by the
[Real Bible Translation Project](https://www.realbible.tech) (RBT). Each one is linked to Strong's numbers, and
the Fürst and Gesenius entries are linked to scans of their printed pages.

**New in 2.0.0:** Julius Fürst's lexicon in full. All 1,511 pages of the lexicon and its grammatical appendix are now
text: every article with its etymology, cognates and verse references, in place of the short extracts of 1.0.0.

The files are in the **[Releases](https://github.com/matt1260/rbt-hebrew-lexicons/releases/latest)**,
not in the git history. Browse them online in the [RBT lexicon](https://read.realbible.tech/lexicon/hebrew/),
or read [Fürst page by page](https://read.realbible.tech/library/fuerst/) beside the scans.

| Dataset | Rows | What it is |
|---|---|---|
| `fuerst` | 12,293 | Julius Fürst, *A Hebrew & Chaldee Lexicon to the Old Testament* (tr. S. Davidson, 1867). **Every article in full**: Hebrew, Aramaic, Arabic, Syriac and Greek as printed, first meaning, Strong's numbers, pages. |
| `fuerst_strongs` | 8,818 | Links from 8,651 Strong's numbers to the articles. |
| `fuerst_appendix` | 616 | Fürst's "Grammatical and analytical appendix": verb forms whose root is hard to find, each explained. |
| `fuerst_pages` | 1,511 | The same book page by page, as printed. |
| `fuerst_short` | 15,556 | The first digitization (version 1.0.0's `fuerst`): short extracts with transliteration, part of speech and root. |
| `fuerst_short_strongs` | 15,272 | Links from Strong's numbers to the short extracts, with confidence and basis. |
| `gesenius_tregelles` | 7,506 | Wilhelm Gesenius, *Hebrew and Chaldee Lexicon to the Old Testament Scriptures* (tr. S. P. Tregelles, 1857). Same fields as `fuerst_short`. **Not yet proofread.** |
| `gesenius_buhl` | 17,937 | Gesenius, *Hebräisches und aramäisches Handwörterbuch*, 17th ed. by Frants Buhl (1915). Every entry's full German text, with an English translation made by AI, plus Strong's numbers. |
| `gesenius_buhl_pages` | 1,022 | The same book page by page, front matter included. |
| `bdb` | 8,037 | Brown, Driver and Briggs, *A Hebrew and English Lexicon of the Old Testament* (1906), as HTML, keyed by Strong's number. |
| `klein_strongs` | 5,336 | Links from Strong's numbers to entries of Klein's *Comprehensive Etymological Dictionary* on Sefaria. Links and headwords only. |

## The full Fürst

Each row of `fuerst` is one article, joined across page breaks:

- `id`: printed page and place on it, e.g. `P0005-01`.
- `headword`, `homonym` (Fürst's I, II, III as a number), `language` (`heb` or `arc`), `gloss` (his first meaning).
- `text`: plain text with light marks. `_..._` is italics, `{...}` describes a sign that cannot be typed, a new line
  begins a new stem or section.
- `html`: the same article as HTML. Verses open in the RBT reader; a link like `#P0189-11` points to another row's `id`.
- `strongs`: Strong's numbers, separated by spaces. In `fuerst_strongs`, `method` says how sure a link is: `pointed`
  (same spelling with vowels) and `manual` (matched by eye), `close` (nearly the same spelling, matched by meaning),
  `inside` (the word is treated inside a related article).
- `pages`, `source_page`, `scan_url`: the printed pages, the scan's file name, and the scan online.
- `fuerst_short_ids`: the rows of `fuerst_short` taken from this article.

The text follows the print, down to its wrong verse numbers. Only obvious slips in the English spelling were
corrected, and a vowel mark that had dropped out of the type was put back where the form is certain. Fürst's etymologies are the scholarship of 1867.

## The Gesenius (Tregelles) entries are short extracts. Use the page scans.

Each `gesenius_tregelles` row, like each `fuerst_short` row, holds a **short extract** of the dictionary article: the
headword, grammar, and a condensed definition. The printed articles are much longer. So every row names the page it
came from:

- `source_page` is the file name of the page scan, e.g. `gesenius_lex_0276.jpg`.
- `scan_url` opens the same page in the online reader.

The full sets of page scans have not changed since version 1.0.0 and are downloaded from that release:

| File | Pages | Size |
|---|---|---|
| [`fuerst-1867-page-scans.zip`](https://github.com/matt1260/rbt-hebrew-lexicons/releases/download/v1.0.0/fuerst-1867-page-scans.zip) | 1,559 | 1.75 GB |
| [`gesenius-tregelles-1857-page-scans.zip`](https://github.com/matt1260/rbt-hebrew-lexicons/releases/download/v1.0.0/gesenius-tregelles-1857-page-scans.zip) | 729 | 1.84 GB |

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
SELECT f.headword, f.gloss, f.text, f.scan_url
FROM fuerst_strongs s JOIN fuerst f ON f.id = s.fuerst_id
WHERE s.strongs = 'H1265';
```

Strong's numbers are written `H1265`. Some carry a letter, e.g. `H7280a`. All values in the SQLite
file are stored as text.

## How it was made

The full Fürst was transcribed page by page from the scans by AI (Claude, December 2026), which then compared doubtful
words with enlarged images of the print. Articles were joined and linked to Strong's numbers by spelling and meaning.

The short Fürst extracts and the Gesenius (Tregelles) entries were read earlier with the
[AI Hebrew Lexicon Entry Extractor](https://github.com/matt1260/AI-Hebrew-Lexicon-Entry-Extractor-Tool).
A second AI pass then checked each short Fürst entry against its page and corrected the ones it flagged
(`status` = `valid`). The Gesenius entries have not been through that pass yet (`unchecked`).

Gesenius–Buhl was read from the Internet Archive scan. The German was transcribed and translated into
English by AI, and its entries were linked to Strong's numbers automatically.
Expect reading and translation errors in all of these tables. Check the page scan before you quote an entry.

`tools/export_from_rbt.py` is the script that writes the release files from the RBT database.

## Changes

- **2.0.0** (2026-12-26): full text of Fürst (`fuerst`, `fuerst_appendix`, `fuerst_pages`) with new Strong's links. The old
  `fuerst` and `fuerst_strongs` tables are now `fuerst_short` and `fuerst_short_strongs`. Links inside
  `gesenius_buhl_pages` are now complete web addresses.
- **1.0.0** (2026-12-21): first release.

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
