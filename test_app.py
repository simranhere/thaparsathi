"""Integration tests with a temporary SQLite database. Run python test_app.py."""
import os,tempfile,csv
from pathlib import Path
from fastapi.testclient import TestClient
from engine import DATA,classify

def run():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ['SATHI_DATABASE']=str(Path(tmp)/'test.sqlite3')
        if not os.getenv('TEST_POSTGRES'):
            for key in ('DATABASE_URL','POSTGRES_URL','VERCEL'):os.environ.pop(key,None)
        from server import app,database
        with TestClient(app) as a, TestClient(app) as b:
            for path in ['/','/web/style.css','/web/app.js','/report']:
                assert a.get(path).status_code==200
            data=a.get('/api/info').json()
            assert len(data['metrics'])==50 and len(data['guide'])==10
            with (DATA/'results/NB_Char.csv').open() as f:
                rows=list(csv.DictReader(f))
            with (DATA/'results/L1.csv').open() as f:
                deep=list(csv.DictReader(f))
            for i,row in enumerate(rows):
                reply=a.post('/api/ask',json={'question':row['query']}).json()
                assert reply['neural']==deep[i]['predicted'],(row,reply)
                assert reply['ranked']==row['predicted'],row
            print('Matching predictions:',len(rows))
            assert a.post('/api/ask',json={'question':'  '}).status_code==422
            assert a.post('/api/ask',json={'question':'???'}).json()['topic'] is None
            assert a.post('/api/ask',headers={'Origin':'https://example.org'},json={'question':'hi'}).status_code==403
            q={'question':'Hostel di fees kinni aa?','topic':'Hostel'}
            assert a.post('/api/ask',json=q).json()['topic']=='Hostel'
            assert a.get('/api/saved').json()==[]
            for _ in range(2): assert a.post('/api/saved',json=q).is_success
            entries=a.get('/api/saved').json()
            assert len(entries)==1 and b.get('/api/saved').json()==[]
            key=entries[0]['id']
            b.delete(f'/api/saved/{key}')
            assert len(a.get('/api/saved').json())==1
            a.delete(f'/api/saved/{key}')
            assert a.get('/api/saved').json()==[]
            for value in (False,True):
                assert a.post('/api/feedback',json={'topic':'Hostel','helpful':value}).is_success
            body=dict(q,style='Mixed',consent=False)
            assert a.post('/api/contribute',json=body).status_code==422
            body['consent']=True
            assert a.post('/api/contribute',json=dict(body,question='1234567890')).status_code==422
            assert a.post('/api/contribute',json=body).is_success
            b.delete('/api/contribute')
            with database() as db:
                assert db.execute('select count(*) as n from donations').fetchone()['n']==1
                assert db.execute('select sum(helpful) as n from feedback').fetchone()['n']==1
            a.delete('/api/contribute')
            with database() as db: assert not db.execute('select * from donations').fetchall()
            print('API, ownership, validation, feedback and withdrawal checks passed.')
if __name__=='__main__':run()
