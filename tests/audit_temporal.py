"""Reproduce original notebook failure modes without executing notebook or ML calls.
Requires pandas (research dependency, not needed to run the app).
Fixture rows are artificial solely for testing; never used in the application.
"""
import ast
import json
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'backend'))
from feedback_display import module_summary, educator_advice, TREND, DEMO_MODULES

notebook = json.loads((root / 'Data_Preprocessing_Labelling/app_data_preprocessing.ipynb').read_text())

def original_function(name, cell_number):
    source = ''.join(notebook['cells'][cell_number]['source'])
    # Parse just one function: the original cell contains unrelated malformed code.
    match = re.search(r'^def '+re.escape(name)+r'\(',source,re.M)
    assert match, name
    tail = source[match.start():]
    end = re.search(r'^def ',tail[1:],re.M)
    if end:
        tail = tail[:end.start()+1]
    return ast.parse(tail).body[0]

topic_function = original_function('plot_time_series_sentiment_topic', 30)
# Execute only the exact first original filtering assignment, not plotting.
filter_assignment = next(n for n in topic_function.body if isinstance(n, ast.Assign))
filter_code = compile(ast.Module(body=[filter_assignment], type_ignores=[]), '<original topic filter>', 'exec')
fixture = pd.DataFrame([
    ('Module A', "['Course Material']", '2020-01', 'positive'),
    ('Module A', "['Course Material and Understanding']", '2020-01', 'negative'),
    ('Module B', "['Course Material']", '2020-01', 'positive'),
    ('Module A', "['Course Engagement and Course Feelings(Sentiment)']", '2020-02', 'positive'),
], columns=['name','topic_summary','month','sentiment_label_from_review'])

def original_filter(topic):
    env = {'df': fixture.copy(), 'module_name': 'Module A', 'topic': topic}
    exec(filter_code, env)
    return env['df']

def exact_filter(topic):
    return fixture[(fixture.name == 'Module A') &
                   fixture.topic_summary.map(lambda raw: topic in ast.literal_eval(raw))]

assert len(original_filter('Course Material')) == 2
assert len(exact_filter('Course Material')) == 1
# Parentheses interpreted as regex syntax rather than literal label.
label = 'Course Engagement and Course Feelings(Sentiment)'
assert len(original_filter(label)) == 0
assert len(exact_filter(label)) == 1
assert len(exact_filter('Course Material').query("name != 'Module A'")) == 0
print('PASS: original substring and regex topic errors reproduced (exact label counterexample)')

# Extract notebook function in isolation and demonstrate it counts reviews.
fn = original_function('count_consecutive_months', 30)
env = {}
exec(compile(ast.Module(body=[fn],type_ignores=[]), '<original consecutive months>', 'exec'),env)
rows = pd.DataFrame({'month':['2020-01']*4,'sentiment':['positive']*4})
assert env['count_consecutive_months'](rows,'2020-01','sentiment') == 4
assert rows.month.nunique() == 1
series = pd.Series([0.0,2.0,0.5], index=['2020-01','2020-02','2020-03'])
assert series[series>0].idxmax() == '2020-02' and series[series>0].index.max() == '2020-03'
print('PASS: original consecutive-month count and largest-vs-last improvement errors reproduced')

# Confirm both source aggregation problems are still present in the preserved notebook.
for name,cell in [('plot_time_series_emotion',27),('plot_time_series_sentiment',27),('plot_time_series_emotion_topic',30)]:
    src = ast.unparse(original_function(name,cell))
    assert 'full_df_need.groupby' in src
src = ''.join(notebook['cells'][27]['source'])
assert 'Positive feedback consistently increased throughout the semester' in src
print('PASS: preserved original full-data aggregation and hard-coded educator prompt identified')

with sqlite3.connect(root/'backend/seed/database4.db') as db:
    modules = db.execute('SELECT name,summary,teacher_feedback_recommendation_shortform,teacher_feedback_recommendation FROM module').fetchall()
    assert len(modules) == 36
    assert sum(name in DEMO_MODULES for name,*_ in modules) == 11
    for name, summary, short, long in modules:
        projected = module_summary(summary,name)
        assert projected is None if name in DEMO_MODULES else projected.startswith('Most discussed topic: ')
        for advice in (short,long):
            display = educator_advice(advice)
            assert display and not TREND.search(display), name
    assert db.execute('SELECT COUNT(*) FROM topic_by_module').fetchone()[0]==343
assert not list((root/'frontend/MyApp/images').rglob('*timeseries*'))
for screen in ('ModulePageScreen.js','ModuleCategoryScreen.js'):
    text = (root/'frontend/MyApp/Screens'/screen).read_text()
    assert 'analysis_plots' not in text and 'View Zoomed Image' not in text
assert module_summary('Unknown narrative. Most recent sentiment: positive','Course') is None
print('PASS: 36 module projections, 72 feedback forms, original 343 topic records, no bundled time-series images')
