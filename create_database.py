import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
DIR = ROOT / 'data/processed'
DB = ROOT / 'data/china_statistics.sqlite'
df = pd.read_csv(DIR / 'refined_table.csv', dtype=str, keep_default_na=False)
notes = pd.read_csv(DIR / 'source_notes.csv', dtype=str, keep_default_na=False)
columns = {**{f'value_{y}': ('absolute', y, y, None) for y in (1978, 2000, 2023, 2024)}, **{f'index_{y}': ('index', 2024, 2024, y) for y in (1978, 2000, 2023)}, 'avg_growth_1979_2024': ('average_growth', 1979, 2024, None), 'avg_growth_2001_2024': ('average_growth', 2001, 2024, None)}
assert df.indicator_path.is_unique and df.row_id.is_unique
assert len(df) == 109 and len(notes) == 6
long = df.melt(id_vars=['row_id', 'unit'], value_vars=list(columns), var_name='source_column', value_name='raw_value')
long['value'] = pd.to_numeric(long.raw_value.replace('', None), errors='raise')
with sqlite3.connect(DB) as con:
    con.execute('PRAGMA foreign_keys = ON')
    con.executescript('''
    CREATE TABLE IF NOT EXISTS documents (
      document_id INTEGER PRIMARY KEY, title TEXT NOT NULL,
      source_url TEXT NOT NULL, publication_year INTEGER, table_number TEXT);
    CREATE TABLE IF NOT EXISTS indicators (
      indicator_id INTEGER PRIMARY KEY, document_id INTEGER NOT NULL REFERENCES documents,
      source_row_id INTEGER NOT NULL, category TEXT, subcategory TEXT,
      parent_indicator TEXT, indicator TEXT, indicator_path TEXT NOT NULL,
      unit TEXT, unit_source TEXT, original_indicator TEXT, original_category TEXT,
      source_element_ids TEXT, UNIQUE(document_id, indicator_path));
    CREATE TABLE IF NOT EXISTS observations (
      indicator_id INTEGER NOT NULL REFERENCES indicators,
      source_column TEXT NOT NULL, measurement_type TEXT NOT NULL,
      period_start INTEGER NOT NULL, period_end INTEGER NOT NULL,
      reference_year INTEGER, value REAL, unit TEXT,
      PRIMARY KEY(indicator_id, source_column));
    CREATE TABLE IF NOT EXISTS source_notes (
      document_id INTEGER NOT NULL REFERENCES documents,
      note_number INTEGER NOT NULL, text_zh TEXT NOT NULL,
      PRIMARY KEY(document_id, note_number));
    ''')
    # Rebuild only this document, inside a transaction.
    con.execute('DELETE FROM observations WHERE indicator_id IN (SELECT indicator_id FROM indicators WHERE document_id=1)')
    con.execute('DELETE FROM indicators WHERE document_id=1')
    con.execute('DELETE FROM source_notes WHERE document_id=1')
    con.execute('INSERT OR REPLACE INTO documents VALUES (1, ?, ?, 2025, ?)', ('国民经济和社会发展总量与速度指标', 'https://www.stats.gov.cn/sj/ndsj/2025/indexch.htm', '1-2'))
    ids = {}
    fields = ['category','subcategory','parent_indicator','indicator','indicator_path','unit','unit_source','original_indicator','original_category','source_element_ids']
    for r in df.to_dict('records'):
        cur = con.execute('INSERT INTO indicators (document_id, source_row_id, '+','.join(fields)+') VALUES (1,'+','.join(['?']*11)+')', (int(r['row_id']), *(r[f] for f in fields)))
        ids[r['row_id']] = cur.lastrowid
    for r in long.to_dict('records'):
        kind, start, end, ref = columns[r['source_column']]
        con.execute('INSERT INTO observations VALUES (?,?,?,?,?,?,?,?)', (ids[r['row_id']], r['source_column'], kind, start, end, ref, None if pd.isna(r['value']) else float(r['value']), r['unit'] if kind == 'absolute' else '%'))
    con.executemany('INSERT INTO source_notes VALUES (1,?,?)', [(int(r.note_id), r.text_zh) for r in notes.itertuples()])
    assert not con.execute('PRAGMA foreign_key_check').fetchall()
    print('Database:', DB)
    for t in ['documents','indicators','observations','source_notes']:
        print(t, con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0])
    print('Non-missing values:', con.execute('SELECT COUNT(value) FROM observations').fetchone()[0])
    print('Missing values:', con.execute('SELECT COUNT(*) FROM observations WHERE value IS NULL').fetchone()[0])
    print(pd.read_sql_query('''SELECT i.indicator_path, o.period_end AS year, o.value, o.unit FROM observations o JOIN indicators i USING(indicator_id) WHERE i.indicator_path = '人口 / 总人口(年末)' AND o.measurement_type = 'absolute' ORDER BY year''', con).to_string(index=False))
