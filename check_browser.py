"""Run from repo root with Playwright and Microsoft Edge installed. Optional argument: deployed URL."""
import sys,threading,http.server,functools,pathlib
from playwright.sync_api import sync_playwright

class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory='docs'))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:%s/'%server.server_port
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge')
 for theme,w in [('light',1300),('dark',390)]:
  page=b.new_page(viewport=dict(width=w,height=980),color_scheme=theme)
  page.on('pageerror',lambda e:print(str(e)[:300]))
  page.on('console',lambda e:print(e.text[:300]) if e.type=='error' else None)
  page.set_default_timeout(15000)
  page.goto(url)
  L=lambda x:page.locator('#'+x)
  L('cards').wait_for()
  assert '5,300' in L('cards').inner_text()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  for month,val in [('01','1,000'),('02','1,850'),('03','2,450')]:
   L('period').select_option('2026-'+month);assert val in L('cards').inner_text()
  L('period').select_option('')
  for report,val in [('Monthly','2,450'),('Order lines','101'),('Above average','107'),('Customers','Leela'),('Products','Desk lamp')]:
   L('report').select_option(report);assert val in L('body').inner_text(),report
  L('measure').select_option('Units');assert '6 units' in L('bars').inner_text()
  L('search').fill('lamp')
  with page.expect_download() as dl:L('download').click()
  assert '1800.00' in dl.value.path().read_text() and 'Notebook' not in dl.value.path().read_text()
  page.locator('summary').first.click();assert L('sql').is_visible()
  page.locator('summary').last.click()
  for n in [2,3,1]:L('quiz').get_by_text(str(n)).click();assert ('Correct' in L('answer').inner_text())==(n==1)
  L('upload').click();L('close').click()
  with page.expect_download() as dl:page.get_by_text('Download sample CSV').click()
  data=dl.value.path().read_bytes()
  L('upload').click()
  for bad in [b'wrong',data.replace(b'2026-01',b'2026-13'),data.replace(b',150,',b',-1,'),data+data.splitlines()[1]]:
   L('file').set_input_files(dict(name='test.csv',mimeType='text/csv',buffer=bad));L('apply').click();L('error').wait_for();assert L('modal').is_visible()
  L('file').set_input_files('docs/template.csv');L('apply').click();L('modal').wait_for(state='hidden')
  assert '999.5' in L('cards').inner_text()
  L('upload').click();L('file').set_input_files(dict(name='test.csv',mimeType='text/csv',buffer=data.replace(b'Paid',b'Cancelled')));L('apply').click();L('modal').wait_for(state='hidden')
  assert 'No paid orders' in L('insight').inner_text()
  L('reset').click();assert '5,300' in L('cards').inner_text()
  print(theme,w,'passed',flush=True)
  page.set_default_timeout(4500)
  L('add').click();assert L('fresh').is_checked()
  L('cancel').click();L('add').click()
  for k,v in [('buyer','Test'),('item','Pen'),('day','2026-04-10'),('qty','2'),('price','10.25')]:L(k).fill(v)
  assert '20.5' in L('amount').inner_text()
  L('save').click();assert '20.5' in L('cards').inner_text(), L('problem').text_content()
  L('add').click()
  for k,v in [('oid','1'),('buyer','Test'),('item','Pen'),('day','2026-04-10'),('price','9.50')]:L(k).fill(v)
  L('save').click();assert 'duplicate' in L('problem').inner_text()
  L('item').fill('Bag');L('save').click();assert '30' in L('cards').inner_text()
  L('manage').click();L('find').fill('Pen')
  edit=page.locator('#lineList button').first
  edit.click();L('buyer').fill('Revised');L('payment').select_option('Cancelled');L('save').click()
  L('find').fill('Revised');assert page.locator('.line').count()==2
  assert 'No paid orders' in L('insight').text_content()
  edit.click();L('payment').select_option('Paid');L('price').fill('20');L('save').click()
  L('done').click();assert '49.5' in L('cards').inner_text()
  with page.expect_download() as dl:L('backup').click()
  copy=dl.value.path().read_bytes();assert b'2026-04-10' in copy
  L('manage').click()
  delete=page.locator('#lineList .danger').first
  page.once('dialog',lambda d:d.dismiss());delete.click();assert page.locator('.line').count()==2
  for i in range(2):
   page.once('dialog',lambda d:d.accept());delete.click()
  L('done').click();assert L('backup').is_disabled() and 'No paid orders' in L('insight').inner_text()
  L('upload').click();L('file').set_input_files(dict(name='restore.csv',mimeType='text/csv',buffer=copy))
  page.once('dialog',lambda d:d.accept());L('apply').click();L('modal').wait_for(state='hidden')
  assert '49.5' in L('cards').inner_text()
  L('manage').click();edit.click();L('qty').fill('3');L('save').click();L('done').click()
  assert '69.5' in L('cards').inner_text()
  page.once('dialog',lambda d:d.dismiss());L('reset').click();assert '69.5' in L('cards').inner_text()
  page.once('dialog',lambda d:d.accept());L('reset').click();assert '5,300' in L('cards').inner_text()
  print('sales workflow passed',w,flush=True)
