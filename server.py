import csv,re,secrets,hashlib
from urllib.parse import urlsplit
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse,JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field,StrictBool
from engine import classify,neural,ROOT,DATA,guide
from storage import database,CLOUD,MODE

app=FastAPI(title='ThaparSathi')

@app.middleware('http')
async def browser_session(request:Request,call_next):
    if request.method not in ('GET','HEAD'):
        origin=request.headers.get('origin')
        if origin and (urlsplit(origin).netloc!=request.headers.get('host') or (CLOUD and urlsplit(origin).scheme!='https')):
        
            return JSONResponse({'detail':'Use the same origin.'},403)
    cookie=request.cookies.get('sathi','')
    token=cookie if re.fullmatch('[a-f0-9]{64}',cookie) else secrets.token_hex(32)
    request.state.owner=hashlib.sha256(token.encode()).hexdigest()
    response=await call_next(request)
    if cookie!=token:
        response.set_cookie('sathi',token,secure=CLOUD,httponly=True,samesite='strict',max_age=2592000)
    response.headers['Cache-Control']='no-store'
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='DENY'
    return response

class Question(BaseModel):
    question:str=Field(min_length=1,max_length=350)
class Save(Question):
    topic:str
class Donation(Save):
    consent:StrictBool
    style:str
class Vote(BaseModel):
    topic:str
    helpful:bool

def checked(topic):
    if topic not in guide:raise HTTPException(422,'Select a listed service.')
    return topic

def clean(q):
    q=' '.join(q.split())
    if not q:raise HTTPException(422,'Please enter a question.')
    return q

@app.get('/')
def index():return FileResponse(ROOT/'web/index.html')
@app.get('/report')
def report():return FileResponse(DATA/'Report.pdf')
@app.get('/api/info')
def info():
    metrics=[]
    for name in ['ml','dnn']:
        with (DATA/'results'/f'{name}.csv').open() as f:
            for row in csv.DictReader(f):
                metrics.append({k:row[k] for k in ['model','val_f1','accuracy','macro_f1','train_s']})
    return {'guide':guide,'metrics':metrics,'storage':MODE}

@app.post('/api/ask')
def ask(q:Question):
    question=clean(q.question)
    return {**classify(question),'neural':neural(question)}

@app.get('/api/health')
def health():
    if MODE!='preview':
        with database() as db:db.execute('SELECT 1')
    return {'status':'ok','storage':MODE,'intents':len(guide)}

@app.get('/api/saved')
def saved(request:Request):
    with database() as db:
        return [dict(r) for r in db.execute('SELECT id,question,topic FROM saved WHERE owner=? ORDER BY id DESC',(request.state.owner,))]

@app.post('/api/saved')
def save(q:Save,request:Request):
    with database() as db:
        db.execute('INSERT INTO saved(owner,question,topic) VALUES(?,?,?) ON CONFLICT DO NOTHING',
                   (request.state.owner,clean(q.question),checked(q.topic)))
    return {'ok':True}

@app.delete('/api/saved/{key}')
def remove(key:int,request:Request):
    with database() as db:
        db.execute('DELETE FROM saved WHERE owner=? AND id=?',(request.state.owner,key))
    return {'ok':True}

@app.post('/api/feedback')
def feedback(v:Vote,request:Request):
    with database() as db:
        db.execute('INSERT INTO feedback VALUES(?,?,?) ON CONFLICT(owner,topic) DO UPDATE SET helpful=excluded.helpful',(request.state.owner,checked(v.topic),v.helpful))
    return {'ok':True}

@app.post('/api/contribute')
def donate(d:Donation,request:Request):
    q=clean(d.question)
    if not d.consent or d.style not in ['English','Mixed','Gurmukhi']:
        raise HTTPException(422,'Check language and consent.')
    if re.search(r'@|https?://|(?:\d[ .+-]*){7}|^[=+\-]',q):
        raise HTTPException(422,'Remove contact details, IDs, links or leading special characters.')
    with database() as db:
        db.execute('INSERT INTO participants VALUES(?,?) ON CONFLICT DO NOTHING',(request.state.owner,secrets.token_hex(12)))
        code=db.execute('SELECT code FROM participants WHERE owner=?',(request.state.owner,)).fetchone()['code']
        db.execute('INSERT INTO donations(participant,question,topic,style,consent) VALUES(?,?,?,?,?) ON CONFLICT DO NOTHING',
                   (code,q,checked(d.topic),d.style,'yes'))
    return {'ok':True}

@app.delete('/api/contribute')
def withdraw(request:Request):
    with database() as db:
        db.execute('DELETE FROM donations WHERE participant IN (SELECT code FROM participants WHERE owner=?)',(request.state.owner,))
        db.execute('DELETE FROM participants WHERE owner=?',(request.state.owner,))
    return {'ok':True}

app.mount('/web',StaticFiles(directory=ROOT/'web'),name='web')
if __name__=='__main__':
    import uvicorn
    uvicorn.run(app,host='127.0.0.1',port=8000)
