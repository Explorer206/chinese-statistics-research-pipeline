import pandas as pd
import re
from pathlib import Path

DIR = Path('data/processed')
df = pd.read_csv(DIR / 'structured_table.csv', keep_default_na=False)
ocr = pd.read_csv(DIR / 'ocr_baseline.csv', dtype={'text': str}, keep_default_na=False)
assert len(df) == 109, 'First change the upper Y boundary to 4600 and rerun build_table.py.'

df['original_category'] = df['category']
df['original_indicator'] = df['indicator']
df['subcategory'] = ''
df['parent_indicator'] = ''

mapping = {
    '主要能源产品产量': ('能源', '主要能源产品产量'),
    '主要农产品产量': ('农业', '主要农产品产量'),
    '主要工业产品产量': ('工业', '主要工业产品产量'),
    '主要指标': ('工业', '规模以上工业企业 / 主要指标'),
    '专任教师数': ('教育', '专任教师数'),
    '在校生数': ('教育', '在校生数'),
}
for old, (category, subcategory) in mapping.items():
    mask = df['original_category'].eq(old)
    df.loc[mask, ['category', 'subcategory']] = [category, subcategory]

df.loc[df['indicator'].eq('教育经费支出'), 'subcategory'] = ''

# Parent indicators verified against the audited row order.
parents = {12: [13,14,15], 6: [7,8,9], 33: [34], 36: [37,38],
           66: [67], 68: [69], 72: [73], 77: [78,79,80,81],
           82: [83,84,85,86,87], 89: [90]}
for parent, children in parents.items():
    label = df.loc[df.row_id.eq(parent), 'indicator'].iloc[0]
    label = re.sub(r'[（(]万平方米[）)]$', '', label)
    df.loc[df.row_id.isin(children), 'parent_indicator'] = label

mask = df['indicator'].str.endswith('（万平方米）')
df.loc[mask, 'indicator'] = df.loc[mask, 'indicator'].str.replace('（万平方米）', '', regex=False)
df.loc[mask, 'unit'] = '万平方米'
df.loc[mask, 'unit_source'] = 'explicit_inline'
df['indicator'] = df['indicator'].str.lstrip('#').str.strip()
df['indicator_path'] = df.apply(lambda r: ' / '.join(str(r[c]) for c in ['category','subcategory','parent_indicator','indicator'] if r[c]), axis=1)

notes = []
for _, row in ocr[ocr.y_center > 4600].sort_values(['y_center','x_center']).iterrows():
    text = row['text'].strip()
    match = re.match(r'^(?:注[：:]\s*)?([1-6])[.．、]\s*(.*)', text)
    if match:
        notes.append({'note_id': int(match.group(1)), 'text_zh': match.group(2)})
    elif notes:
        notes[-1]['text_zh'] += text
    else:
        raise ValueError(f'Unassigned note: {text}')

assert len(notes) == 6, 'Unexpected number of notes'
df.to_csv(DIR / 'refined_table.csv', index=False, encoding='utf-8-sig')
pd.DataFrame(notes).to_csv(DIR / 'source_notes.csv', index=False, encoding='utf-8-sig')
print('Indicators:', len(df))
print('Categories:', df.category.nunique())
print('Duplicate paths:', df.indicator_path.duplicated().sum())
print('Notes:', len(notes))
print(df[['row_id','indicator_path','unit']].to_string(index=False))
