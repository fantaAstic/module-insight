import os, sys, json, tempfile, shutil
from pathlib import Path
# Use a fresh temporary backend, preserving the user's local database.
repo = Path(__file__).resolve().parents[1]
temporary = tempfile.TemporaryDirectory(prefix='module-insight-test-')
test_backend = Path(temporary.name) / 'backend'
shutil.copytree(repo / 'backend', test_backend, ignore=shutil.ignore_patterns('instance', '__pycache__', '.env'))
sys.path.insert(0, str(test_backend))
os.environ["CORS_ORIGINS"] = "http://localhost:8081,http://127.0.0.1:8081"
from app import app
from models import db, Module, TopicByModule
from routes.recommendation_routes import filter_by_feelings,filter_by_aspect
app.config.update(TESTING=True)
# The database is a disposable copy of the account-free seed.
with app.app_context():
 assert Module.query.count()==36
 assert TopicByModule.query.count()==343
 modules=Module.query.all()
 shortlist=[m.name for m in modules]
 expected=[m.name for m in modules if m.positive_reviews>=70]
 assert filter_by_feelings(shortlist,1)==expected
 assert len(shortlist)==36
 topic='Exams'
 expected=[m.name for m in modules if any(t.positive_reviews_topic>=70 for t in TopicByModule.query.filter_by(name=m.name,topic=topic).all())]
 assert filter_by_aspect(shortlist,[topic])==expected and len(shortlist)==36
 print('PASS: seeded database counts, both recommendation filter regression tests')
with app.test_client() as c:
 r=c.get('/modules/modules_all',headers={'Origin':'http://localhost:8081'})
 assert r.status_code==200 and len(r.json)==36
 assert r.headers['Access-Control-Allow-Credentials']=='true'
 assert r.headers['Access-Control-Allow-Origin']=='http://localhost:8081'
 assert c.get('/modules/modules_all',headers={'Origin':'https://untrusted.example'}).headers.get('Access-Control-Allow-Origin') is None
 assert all(m['analysis_refs'] is None for m in r.json)
 assert all(m['summary'] is None or m['summary'].startswith('Most discussed topic: ') for m in r.json)
 assert sum(m['is_demo'] for m in r.json)==11
 assert all(m['summary'] is None for m in r.json if m['is_demo'])
 with app.app_context():
  assert {m['name']:m['original_summary'] for m in r.json} == {m.name:m.summary for m in Module.query.all()}
 for m in r.json:
  assert m['teacher_feedback_recommendation'] and m['teacher_feedback_recommendation_shortform']
 with app.app_context():
  pairs=[(t.name,t.topic,t.topic_summary) for t in TopicByModule.query.all()]
 for name,topic,original in pairs:
  t=c.get('/modules/topics_modules',query_string={'name':name,'topic':topic})
  assert t.status_code==200 and t.json['topic']==topic and t.json['name']==name
  assert t.json['topic_summary']==original and original.strip()
  assert t.json['summary_validated'] is False and t.json['analysis_ref_topic'] is None
 print('PASS: module list, credentialed origin allowlist, all 343 original topic summaries and 36 module summaries restored, plot references suppressed')
 student={'email':'demo-backend-student@example.invalid','password':'Local-test-12345!','name':'Test Student','role':'Student','year':'Final'}
 r=c.post('/auth/register',json=student);assert r.status_code==200,r.json
 assert c.post('/modules/saved_modules/add',json={'module_name':'Machine Learning'}).status_code==200
 r=c.get('/modules/saved_modules2');assert r.status_code==200 and 'Machine Learning' in str(r.json)
 r=c.post('/recommendations/generate_recommendations_student',json={'user_priority':[1,2,3],'selected_importance':1,'selected_categories':['AI & Machine Learning'],'selected_aspects':['Exams']}); assert r.status_code==200,r.json
 assert c.get('/modules/recommended_retrieve').status_code==200
 assert c.post('/auth/update_user',json={'institution_email':'someone-else@example.invalid','name':'Not allowed'}).status_code==403
 assert c.post('/auth/update_user',json={'institution_email':student['email'],'name':'Updated Test Student','year_of_study':'Third'}).status_code==200
 assert c.post('/auth/logout').status_code==200
 assert c.post('/auth/update_user',json={'institution_email':student['email'],'name':'Not allowed'}).status_code!=200
 assert c.post('/auth/login',json={'email':student['email'],'password':student['password']}).json['user']['name']=='Updated Test Student'
 print('PASS: student register, saved module, recommendation, own profile update, logout/login')
with app.test_client() as c:
 r=c.post('/auth/register',json={'email':'demo-backend-teacher@example.invalid','password':'Local-test-12345!','name':'Test Teacher','role':'Teacher'});assert r.status_code==200,r.json
 r=c.post('/modules/taught_modules/add',json={'module_name':'Machine Learning'});assert r.status_code==200,r.json
 r=c.get('/modules/taught_modules');assert r.status_code==200 and 'Machine Learning' in str(r.json)
 r=c.get('/modules/modules_all',query_string={'module_name':'Machine Learning'});assert r.status_code==200 and len(r.json)>0 and any(m['teacher_feedback_recommendation'] for m in r.json)
 print('PASS: teacher register, taught modules and existing educator feedback')

temporary.cleanup()
