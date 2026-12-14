import json
import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'data/china_statistics.sqlite'
st.set_page_config(page_title='China Statistics Explorer', layout='wide')
st.title('China Statistics Explorer')
st.caption('China Statistical Yearbook 2025 · Table 1-2')
if not DB.is_file():
    st.error('Database not found. Run create_database.py first.')
    st.stop()

def query(sql, params=()):
    con = sqlite3.connect(DB.as_uri() + '?mode=ro', uri=True)
    try:
        return pd.read_sql_query(sql, con, params=params)
    finally:
        con.close()

indicators = query('SELECT indicator_id, category, indicator_path, unit FROM indicators WHERE document_id=1 ORDER BY source_row_id')
counts = query('SELECT COUNT(*) AS total, COUNT(value) AS available FROM observations JOIN indicators USING(indicator_id) WHERE document_id=1').iloc[0]
a,b,c,d = st.columns(4)
a.metric('Indicators', len(indicators))
b.metric('Categories', indicators.category.nunique())
c.metric('Available values', int(counts.available))
d.metric('Missing values', int(counts.total-counts.available))
explore, metadata, quality = st.tabs(['Data Explorer', 'Source & Metadata', 'Data Quality'])
with explore:
    categories = ['All categories'] + indicators.category.dropna().unique().tolist()
    category = st.selectbox('Category', categories)
    search = st.text_input('Search indicator (Chinese)')
    subset = indicators.copy()
    if category != 'All categories':
        subset = subset[subset.category == category]
    if search.strip():
        subset = subset[subset.indicator_path.str.contains(search.strip(), case=False, regex=False, na=False)]
    if subset.empty:
        st.info('No matching indicators.')
    else:
        labels = subset.set_index('indicator_id').indicator_path.to_dict()
        selected = st.selectbox('Indicator', list(labels), format_func=labels.get)
        kind = st.radio('Measurement type', ['absolute','index','average_growth'], format_func={'absolute':'Absolute values','index':'2024 index by reference year','average_growth':'Average growth (%)'}.get, horizontal=True)
        data = query('''SELECT i.indicator_path, o.measurement_type, o.period_start, o.period_end, o.reference_year, o.value, o.unit, o.source_column FROM observations o JOIN indicators i USING(indicator_id) WHERE o.indicator_id=? AND o.measurement_type=? ORDER BY o.period_start, o.reference_year''', (int(selected), kind))
        if kind == 'absolute':
            data['period'] = data.period_end.astype(str)
        elif kind == 'index':
            data['period'] = data.reference_year.astype('Int64').astype(str) + ' = 100'
        else:
            data['period'] = data.period_start.astype(str) + '–' + data.period_end.astype(str)
        st.subheader(labels[selected])
        st.caption('Unit: ' + str(data.unit.iloc[0]) if not data.empty else '')
        valid = data.dropna(subset=['value'])
        if not valid.empty:
            st.bar_chart(valid.set_index('period')['value'])
        else:
            st.info('No numerical values available.')
        st.dataframe(data[['period','value','unit']], hide_index=True)
        st.download_button('Download selected data (CSV)', data.to_csv(index=False).encode('utf-8-sig'), 'selected_statistics.csv', 'text/csv')
        st.caption('Only selected years are available. Missing values are not imputed. Consult the source notes before comparing years.')
        with st.expander('Data provenance'):
            st.dataframe(query('SELECT source_row_id, original_indicator, original_category, unit_source, source_element_ids FROM indicators WHERE indicator_id=?', (int(selected),)), hide_index=True)
with metadata:
    for row in query('SELECT * FROM documents WHERE document_id=1').itertuples():
        st.subheader(row.title)
        st.write(f'Publication year: {row.publication_year} · Table: {row.table_number}')
        st.markdown(f'[Original yearbook]({row.source_url})')
    st.subheader('Methodological notes (original Chinese)')
    for row in query('SELECT note_number, text_zh FROM source_notes WHERE document_id=1 ORDER BY note_number').itertuples():
        st.write(f'{row.note_number}. {row.text_zh}')
with quality:
    st.subheader('OCR evaluation')
    metrics_path = ROOT / 'data/evaluation/metrics.json'
    if metrics_path.exists():
        metrics = json.loads(metrics_path.read_text(encoding='utf-8'))
        st.metric('Exact match accuracy (sample)', f"{metrics['exact_match_accuracy']:.1%}")
        st.write(f"Verified sample: {metrics['sample_size']} detected elements")
    else:
        st.info('OCR evaluation metrics file not found.')
    st.caption('Sample-based recognition accuracy does not measure missed detections or table reconstruction accuracy.')
    st.subheader('Completeness by source column')
    completeness = query('''SELECT source_column, COUNT(*) AS total, COUNT(value) AS available, COUNT(*)-COUNT(value) AS missing FROM observations JOIN indicators USING(indicator_id) WHERE document_id=1 GROUP BY source_column''')
    st.dataframe(completeness, hide_index=True)
    st.caption('NULL values may reflect missing source data or extraction limitations.')
