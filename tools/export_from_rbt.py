"""
Export the RBT lexicon datasets from the RBT working database into open files.

    cd webapp_psg && .venv/bin/python manage.py shell < ../rbt-hebrew-lexicons/tools/export_from_rbt.py

Fürst's full articles (fuerst), his appendix of hard forms and his pages come from the library schema; fuerst_short
is the older table of short extracts. Fürst and Gesenius (Tregelles) rows carry source_page (the file name of the page
scan in the scan downloads) and scan_url (the same page in the online reader). Links from one Fürst article to another
become "#<id>", so the HTML stands on its own.

Writes data/<name>.jsonl.gz (every field), data/<name>.csv (flat, for spreadsheets) and
data/rbt-hebrew-lexicons.sqlite (all tables). Relative site links in HTML are made absolute.
"""
import csv
import gzip
import json
import os
import re
import sqlite3

from django.db import connection

OUT = os.environ.get('LEX_OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__ if '__file__' in dir() else '.')), '..', 'data')
OUT = os.path.abspath(os.environ.get('LEX_OUT', OUT))
os.makedirs(OUT, exist_ok=True)
READER = 'https://read.realbible.tech'


def fuerst_link(m):
    quote, page, anchor = m.group(1), int(m.group(2)), m.group(3)
    target = f'#{anchor}' if anchor else f'{READER}/lexicon/fuerst/fuerst_lex_{page + 40:04d}.jpg'
    return f'href={quote}{target}{quote}'


def absolute(html):
    """Site links made absolute, in HTML and in HTML inside JSON (where the quotes are escaped)."""
    if not isinstance(html, str):
        return html
    html = re.sub(r'href=(\\?")/library/fuerst/(\d+)/(?:#([\w-]+))?\\?"', fuerst_link, html)
    return re.sub(r'href=(\\?")/(?!/)', rf'href=\1{READER}/', html)


def fuerst_piece(c):
    """One piece of a printed page: an article (or the rest of one), a letter heading, or the appendix's introduction."""
    out = {k: c[k] for k in ('letter', 'title', 'headword', 'homonym', 'continued') if c.get(k) is not None}
    if c.get('id'):
        out = {'id': c['id'].removesuffix('-c'), **out}
    if c.get('strongs'):
        out['strongs'] = [f"H{s['n']}" for s in c['strongs']]
    if 'html' in c:
        out['html'] = c['html']
    return out


def rows(sql):
    with connection.cursor() as cur:
        cur.execute(sql)
        cols = [c[0] for c in cur.description]
        # some source columns hold the literal text 'None' for a missing value
        return cols, [dict(zip(cols, [None if v == 'None' else absolute(v) if isinstance(v, str) else v for v in r]))
                      for r in cur.fetchall()]


def fuerst_page(expr):
    return f"'fuerst_lex_' || lpad((({expr})::int + 40)::text, 4, '0') || '.jpg'"


FIRST = fuerst_page('e.page')
SCAN = "'https://read.realbible.tech/lexicon/fuerst/' || "

TABLES = {
    'fuerst': ('Julius Fürst, A Hebrew & Chaldee Lexicon to the Old Testament, tr. Samuel Davidson (1867): every article in full',
               "SELECT e.source_id AS id, e.headword, e.cons_key AS headword_consonantal, e.homonym, e.lang_code AS language, "
               "e.gloss, e.raw->>'text' AS text, e.body_html AS html, "
               "(SELECT string_agg(es.strongs, ' ' ORDER BY es.strongs) FROM library.entry_strongs es WHERE es.entry_id = e.id) AS strongs, "
               "(e.raw->>'see')::boolean AS is_cross_reference, "
               "(SELECT string_agg(p, ' ') FROM jsonb_array_elements_text(e.raw->'pages') p) AS pages, "
               f"{FIRST} AS source_page, {SCAN}{FIRST} AS scan_url, "
               "(SELECT string_agg(o, ' ') FROM jsonb_array_elements_text(e.raw->'old') o) AS fuerst_short_ids "
               "FROM library.entry e WHERE e.work = 'fuerst' AND e.section <> 'appendix' ORDER BY e.source_id"),
    'fuerst_strongs': ('Links from Strong\'s numbers to the full Fürst articles',
                       "SELECT es.strongs, e.source_id AS fuerst_id, es.method FROM library.entry_strongs es "
                       "JOIN library.entry e ON e.id = es.entry_id WHERE e.work = 'fuerst' ORDER BY substring(es.strongs from '[0-9]+')::int, es.strongs, 2"),
    'fuerst_appendix': ('Fürst 1867, "Grammatical and analytical appendix": verb forms whose root is hard to find, each explained',
                        f"SELECT e.source_id AS id, e.headword AS forms, e.raw->>'text' AS text, e.body_html AS html, e.page, "
                        f"{FIRST} AS source_page, {SCAN}{FIRST} AS scan_url "
                        "FROM library.entry e WHERE e.work = 'fuerst' AND e.section = 'appendix' ORDER BY e.source_id"),
    'fuerst_pages': ('Fürst 1867 page by page: the text on every printed page of the lexicon and its appendix',
                     f"SELECT p.seq AS page, p.section, p.first_head, p.last_head, {fuerst_page('p.seq')} AS source_page, "
                     f"{SCAN}{fuerst_page('p.seq')} AS scan_url, p.chunks FROM library.page p WHERE p.work = 'fuerst' ORDER BY p.seq"),
    'fuerst_short': ('Fürst 1867, short extracts: transliteration, part of speech and a condensed definition (the first digitization)',
               'SELECT id, hebrew_word, hebrew_consonantal, transliteration, part_of_speech, definition, root, is_root, '
               'strongs_numbers, source_page, '
               "CASE WHEN source_page <> '' THEN 'https://read.realbible.tech/lexicon/fuerst/' || source_page END AS scan_url, "
               'status FROM old_testament.fuerst_lexicon ORDER BY substring(id from 2)::int'),
    'fuerst_short_strongs': ('Links from Strong\'s numbers to the short Fürst extracts',
                       'SELECT l.strongs, lf.fuerst_id, lf.confidence, lf.mapping_basis FROM old_testament.lexeme_fuerst lf '
                       'JOIN old_testament.lexemes l ON l.lexeme_id = lf.lexeme_id ORDER BY 1, 2'),
    'gesenius_tregelles': ('Wilhelm Gesenius, Hebrew and Chaldee Lexicon, tr. S. P. Tregelles (1857)',
                           'SELECT id, "hebrewWord" AS hebrew_word, "hebrewConsonantal" AS hebrew_consonantal, transliteration, '
                           '"partOfSpeech" AS part_of_speech, definition, root, "isRoot" AS is_root, "strongsNumbers" AS strongs_numbers, '
                           '"sourcePage" AS source_page, '
                           "CASE WHEN \"sourcePage\" <> '' THEN 'https://read.realbible.tech/lexicon/gesenius/' || \"sourcePage\" END AS scan_url, "
                           'status FROM old_testament.gesenius_lexicon ORDER BY id'),
    'bdb': ('Brown, Driver and Briggs, A Hebrew and English Lexicon of the Old Testament (1906), by Strong\'s number',
            'SELECT strongs_num AS strongs, bdb_html AS html FROM old_testament.bdb_lexicon ORDER BY strongs_num'),
    'gesenius_buhl': ('Gesenius, Hebräisches und aramäisches Handwörterbuch, 17th ed. by Frants Buhl (1915): German text and English translation',
                      "SELECT e.id, e.headword, e.base, e.cons_key, e.homonym, e.lang_code, e.morph, e.gloss AS gloss_en, "
                      "e.body_html AS entry_en, e.original_html AS entry_de, e.section, e.page, e.source_link AS scan, "
                      "(SELECT string_agg(es.strongs, ' ' ORDER BY es.strongs) FROM library.entry_strongs es WHERE es.entry_id = e.id) AS strongs "
                      "FROM library.entry e WHERE e.work = 'gesenius-buhl' ORDER BY e.id"),
    'gesenius_buhl_pages': ('Gesenius-Buhl 1915: front matter and page texts (German with English)',
                            "SELECT seq, label, section, running_head, scan_url, chunks FROM library.page WHERE work = 'gesenius-buhl' ORDER BY seq"),
    'klein_strongs': ('Links from Strong\'s numbers to entries of Klein\'s Comprehensive Etymological Dictionary on Sefaria (links only; the text is Sefaria\'s, CC BY-NC)',
                      "SELECT es.strongs, e.source_id AS sefaria_id, e.headword, es.method FROM library.entry_strongs es "
                      "JOIN library.entry e ON e.id = es.entry_id WHERE e.work = 'klein' ORDER BY 1, 2"),
}

db_path = os.path.join(OUT, 'rbt-hebrew-lexicons.sqlite')
if os.path.exists(db_path):
    os.remove(db_path)
db = sqlite3.connect(db_path)
summary = {}
for name, (title, sql) in TABLES.items():
    cols, data = rows(sql)
    for r in data:
        if name == 'fuerst_pages':
            r['chunks'] = [fuerst_piece(c) for c in (json.loads(r['chunks']) if isinstance(r['chunks'], str) else r['chunks'])]
        if isinstance(r.get('chunks'), (list, dict)):
            r['chunks'] = absolute(json.dumps(r['chunks'], ensure_ascii=False))
    with gzip.open(os.path.join(OUT, f'{name}.jsonl.gz'), 'wt', encoding='utf-8') as fh:
        for r in data:
            fh.write(json.dumps(r, ensure_ascii=False, default=str) + '\n')
    with open(os.path.join(OUT, f'{name}.csv'), 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in data:
            w.writerow(['' if r[c] is None else r[c] for c in cols])
    db.execute(f'CREATE TABLE {name} ({", ".join(f"{c} TEXT" for c in cols)})')
    db.executemany(f'INSERT INTO {name} VALUES ({",".join("?" * len(cols))})',
                   [[None if r[c] is None else str(r[c]) for c in cols] for r in data])
    summary[name] = {'title': title, 'rows': len(data), 'columns': cols}
    print(f'{name}: {len(data)} rows')
db.execute('CREATE TABLE about (name TEXT, title TEXT, rows INTEGER)')
db.executemany('INSERT INTO about VALUES (?, ?, ?)', [(k, v['title'], v['rows']) for k, v in summary.items()])
db.commit()
db.close()
with open(os.path.join(OUT, 'manifest.json'), 'w', encoding='utf-8') as fh:
    json.dump(summary, fh, ensure_ascii=False, indent=1)
