from common import *
from prepare import clean
m=Pipeline(features('Char',False)+[('nb',MultinomialNB(**{'alpha':json.loads(pd.read_csv('results/ml.csv').set_index('model').loc['NB_Char','params'].replace("'",'"'))['model__alpha']}))])
m.fit(tr.text,y)
d=pd.read_csv('challenge.csv')
p=m.predict_log_proba(d['query'].map(clean))
d['predicted']=[labels[i] for i in p.argmax(1)]
d['margin']=np.sort(p)[:,-1]-np.sort(p)[:,-2]
d['response']=d.predicted.where(d.margin>=.65,'Clarify')
d.to_csv('results/challenge.csv',index=False)
print((d.response==d.label).sum(),(d.response=='Clarify').sum())
