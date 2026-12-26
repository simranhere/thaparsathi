"""Run against your own deployment. Makes no persistent record changes."""
import sys,json
from urllib.request import Request,urlopen
from http.cookiejar import CookieJar
from urllib.request import build_opener,HTTPCookieProcessor
base=sys.argv[1].rstrip('/')
client=build_opener(HTTPCookieProcessor(CookieJar()))
def call(path,body=None):
    request=Request(base+path,data=json.dumps(body).encode() if body else None,
                    headers={'Content-Type':'application/json'})
    with client.open(request,timeout=30) as r:return json.load(r)
status=call('/api/health')
print(status)
assert status['intents']==10 and status['status']=='ok'
assert len(call('/api/info')['metrics'])==50
assert call('/api/ask',{'question':'Hostel di fees kinni aa?'})['topic']=='Hostel'
assert call('/api/ask',{'question':'ਲਾਇਬ੍ਰੇਰੀ ਦਾ ਸਮਾਂ'})['topic']=='Library'
if status['storage']=='preview':sys.exit('Set DATABASE_URL and redeploy for persistent features.')
assert call('/api/saved')==[]
print('Chat, metrics and storage responded.')
