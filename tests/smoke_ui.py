from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import time, argparse, tempfile
parser=argparse.ArgumentParser(description='Browser smoke test: run against a disposable local database only.')
parser.add_argument('--base-url', default='http://127.0.0.1:8081')
parser.add_argument('--browser-executable', default=None)
parser.add_argument('--screenshots', type=Path, default=None)
args=parser.parse_args()
root=args.screenshots or Path(tempfile.mkdtemp(prefix='module-insight-ui-'));root.mkdir(parents=True,exist_ok=True)
errors=[]
stamp=str(int(time.time()))
def say(msg):print(msg,flush=True)
def snap(page,name):page.wait_for_timeout(300);page.screenshot(path=str(root/f'{name}.png'),animations='disabled')
def click_text(page,text):page.get_by_text(text,exact=True).filter(visible=True).last.click(timeout=8000)
def tab(page,text):page.get_by_text(text,exact=True).filter(visible=True).last.click(timeout=8000);page.wait_for_timeout(350)
def visible(page,text):expect(page.get_by_text(text,exact=True).filter(visible=True).first).to_be_visible(timeout=12000)
def active_control(page,role,name):
 for loc in page.get_by_role(role,name=name).all():
  try:
   if loc.evaluate("""e=>{const r=e.getBoundingClientRect();const t=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return t===e||e.contains(t)}"""):
    return loc
  except Exception:pass
 raise AssertionError('No active '+name)
def dark(page):
 active_control(page,'switch','Dark mode').click(timeout=5000);page.wait_for_timeout(300)
def logout(page):
 active_control(page,'button','Log out').click(timeout=5000)
def pick(page,placeholder,choice,multi=False):
 page.get_by_text(placeholder,exact=True).filter(visible=True).first.click()
 visible(page,choice)
 click_text(page,choice)
 if multi:
  # DropDownPicker modal's close button has default touchable without label; inspect DOM for dialog and use close image.
  if page.get_by_text(choice,exact=True).count()>1: pass
  dialog=page.get_by_role('dialog')
  say('MULTI MODAL '+str(dialog.count()))
  # react-native dropdown modal close button with icon, in header right
  if dialog.count():
   buttons=dialog.get_by_role('button');say('dialog buttons='+str(buttons.count()))
   if buttons.count():buttons.first.click()
   else:
    dialog.locator('[data-testid="modal-close"]').click(timeout=1000)
  else:
   page.keyboard.press('Escape')
 page.wait_for_timeout(300)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=args.browser_executable,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
 page=b.new_page(viewport={'width':390,'height':844})
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('dialog',lambda dialog:dialog.accept())
 page.on('console',lambda x:say('CONSOLE ERROR '+x.text) if x.type=='error' else None)
 try:
  page.goto(args.base_url);visible(page,'Create an account');snap(page,'student-registration')
  page.get_by_label('Email',exact=True).fill('student-'+stamp+'@example.invalid')
  page.get_by_label('Password',exact=True).fill('DemoPass123!')
  page.get_by_label('Name',exact=True).fill('Demo Student')
  click_text(page,'Select your year');visible(page,'Final year');snap(page,'student-year-dropdown');click_text(page,'Final year')
  visible(page,'Final year');click_text(page,'Register');visible(page,'Your saved modules');say('PASS student registration, final year dropdown')
  snap(page,'student-dashboard-empty')
  tab(page,'Search');page.get_by_label('Search modules').fill('Machine Learning');visible(page,'Machine Learning')
  snap(page,'student-search');page.get_by_role('button',name='Add module',exact=True).first.click();visible(page,'Module added to your saved modules.');say('PASS save module')
  tab(page,'Dashboard');visible(page,'Machine Learning');snap(page,'student-dashboard')
  page.get_by_role('button',name='View module').first.click();visible(page,'Student review summary');visible(page,'Most discussed topic');visible(page,'Original summary (unvalidated)');expect(page.locator('body')).to_contain_text('Most reviews are positive');expect(page.get_by_role('tab',name='Analysis',exact=True)).to_have_count(0);expect(page.get_by_text('Changes over time',exact=True)).to_have_count(0);snap(page,'module-summary');click_text(page,'Topics');visible(page,'Grading');click_text(page,'Grading');visible(page,'Topic summary');expect(page.locator('body')).to_contain_text('Overlapping topic labels have not been revalidated.');visible(page,'Original summary (unvalidated)');expect(page.locator('body')).to_contain_text('Most recent sentiment: positive');expect(page.locator('body')).to_contain_text("For the topic 'Grading' in 'Machine Learning':");expect(page.get_by_role('tab',name='Analysis',exact=True)).to_have_count(0);expect(page.get_by_text('View Zoomed Image',exact=True)).to_have_count(0);snap(page,'topic-summary');page.get_by_role('button',name='Go back').click();visible(page,'Grading');page.get_by_role('button',name='Go back').click();visible(page,'Your saved modules');say('PASS module and topic details, restored original summaries, excluded time-series views, and back stack')
  tab(page,'Generator');visible(page,'Find your best-fit modules');snap(page,'student-generator')
  dark(page);snap(page,'student-generator-dark')
  pick(page,'Select an option','Student feedback → Subject area → Module aspects')
  pick(page,'Select an option','Very important')
  # Multi-select modal retains its selected choice until the existing close control is pressed.
  page.get_by_text('Select an option',exact=True).filter(visible=True).first.click();visible(page,'AI & Machine Learning')
  snap(page,'generator-dropdown-dark')
  page.get_by_role('dialog').get_by_text('AI & Machine Learning',exact=True).click()
  page.get_by_role('dialog').locator('img').first.click()
  page.wait_for_timeout(300)
  page.get_by_text('Select an option',exact=True).filter(visible=True).first.click();visible(page,'Utility and Usefulness')
  page.get_by_role('dialog').get_by_text('Utility and Usefulness',exact=True).click()
  page.get_by_role('dialog').locator('img').first.click()
  click_text(page,'Generate module recommendations')
  visible(page,'Recommendations are available in Personal.')
  tab(page,'Personal');visible(page,'Recommended modules');visible(page,'Applied Machine Learning in Python')
  snap(page,'student-recommendations-dark');say('PASS student recommendation generation and dark mode across tabs')
  click_text(page,'Hide');visible(page,'Show');click_text(page,'Show');visible(page,'Hide')
  dark(page);snap(page,'student-recommendations')
  tab(page,'Settings');visible(page,'Edit your details');snap(page,'settings')
  dark(page);snap(page,'settings-dark')
  page.get_by_label('Name',exact=True).filter(visible=True).fill('Demo Student Updated')
  click_text(page,'Update details');visible(page,'Your details have been updated.')
  tab(page,'Personal');visible(page,'Demo Student Updated')
  logout(page)
  visible(page,'You have been logged out.');snap(page,'logged-out-dark')
  dark(page);snap(page,'login')
  page.get_by_label('Email',exact=True).fill('student-'+stamp+'@example.invalid')
  page.get_by_label('Password',exact=True).fill('DemoPass123!')
  click_text(page,'Log in');visible(page,'Your saved modules')
  say('PASS settings edit, logout and real login')
  logout(page);visible(page,'You have been logged out.')
  click_text(page,'Sign up');visible(page,'Create an account')
  page.get_by_label('Email',exact=True).fill('teacher-'+stamp+'@example.invalid')
  page.get_by_label('Password',exact=True).fill('DemoPass123!')
  page.get_by_label('Name',exact=True).fill('Demo Teacher')
  click_text(page,'Teacher');expect(page.get_by_text('Select your year',exact=True)).to_have_count(0)
  snap(page,'teacher-registration')
  click_text(page,'Register');visible(page,'Modules you teach')
  tab(page,'Search');page.get_by_label('Search modules').filter(visible=True).fill('Python Functions, Files, and Dictionaries')
  visible(page,'Python Functions, Files, and Dictionaries');snap(page,'teacher-search')
  click_text(page,'Add to teaching');visible(page,'Module added to your taught modules.')
  tab(page,'Dashboard');visible(page,'Python Functions, Files, and Dictionaries');snap(page,'teacher-dashboard')
  tab(page,'Generator');visible(page,'Generate teaching feedback');visible(page,'Python Functions, Files, and Dictionaries');snap(page,'teacher-generator')
  click_text(page,'Generate feedback');visible(page,'Recommendations are available in Personal.')
  tab(page,'Personal');visible(page,'Teaching feedback');expect(page.locator('body')).to_contain_text('Illustrative AI-generated advice',timeout=12000);expect(page.locator('body')).not_to_contain_text('Time Trend:')
  snap(page,'teacher-feedback-short')
  click_text(page,'Long form');visible(page,'Long form')
  expect(page.locator('body')).to_contain_text('Specific & Actionable Recommendations:',timeout=8000)
  snap(page,'teacher-feedback-long')
  # Ensure the specific malformed source Markdown was rendered as normal text.
  assert 'Time Trend:' not in page.locator('body').inner_text()
  dark(page);snap(page,'teacher-feedback-dark');click_text(page,'Short form');snap(page,'teacher-feedback-short-dark')
  tab(page,'Generator');snap(page,'teacher-generator-dark')
  # The previously unbound teacher detail button now uses the same stack/detail flow.
  active_control(page,'button','View module').click();visible(page,'Student review summary')
  snap(page,'module-summary-dark');click_text(page,'Topics');click_text(page,'Grading');visible(page,'Topic summary');visible(page,'Original summary (unvalidated)');expect(page.locator('body')).to_contain_text('Most recent sentiment: positive');snap(page,'topic-summary-dark')
  active_control(page,'button','Go back').click();active_control(page,'button','Go back').click();visible(page,'Generate teaching feedback')
  tab(page,'Settings');visible(page,'Edit your details');expect(page.get_by_text('Year of study',exact=True).filter(visible=True)).to_have_count(0);snap(page,'teacher-settings-dark')
  say('PASS teacher register, taught module, generator, Markdown short and long feedback, dark mode and detail navigation')
  logout(page);visible(page,'You have been logged out.')
  assert not errors, errors
  say('PASS all focused journeys; no unhandled page errors')

 except Exception as e:
  say('TEST ERROR '+str(e));say(page.locator('body').inner_text()[:3000]);page.screenshot(path=str(root/'failure.png'));raise
 finally:
  say('PAGE ERRORS '+str(errors));b.close()
