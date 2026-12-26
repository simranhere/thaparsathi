"""Test behavior on a new Vercel project before database setup."""
import os
os.environ['VERCEL']='1'
for key in ('DATABASE_URL','POSTGRES_URL'):os.environ.pop(key,None)
from server import app
from fastapi.testclient import TestClient
with TestClient(app,base_url='https://campus.example') as c:
    assert c.get('/api/health').json()['storage']=='preview'
    assert c.get('/api/saved').status_code==503
    out=c.post('/api/ask',headers={'Origin':'https://campus.example'},json={'question':'Hostel di fees kinni aa?'})
    assert out.json()['topic']=='Hostel'
    assert 'neural' in out.json()
    assert c.post('/api/ask',headers={'Origin':'https://other.example'},json={'question':'test'}).status_code==403
    assert c.get('/report').status_code==200
    print('Preview checks passed')
