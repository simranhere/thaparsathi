import numpy as np
from network import Net
import pandas as pd
from pathlib import Path

x=np.random.default_rng(2).normal(size=(6,4))
y=np.arange(6)%3
for act in ['relu','leaky','tanh','sigmoid']:
    net=Net([4,5,3],act=act)
    grads=net.backward(net.forward(x),y)
    for p,g in zip(net.p,grads):
        for ix in np.ndindex(p.shape):
            old=p[ix]
            p[ix]=old+1e-6
            plus=net.score(x,y)[0]
            p[ix]=old-1e-6
            minus=net.score(x,y)[0]
            p[ix]=old
            assert abs((plus-minus)/2e-6-g[ix])<1e-6,act
print('All four gradients passed')
d=pd.read_csv('processed.csv')
assert d.text.is_unique and d.groupby('group').split.nunique().max()==1
for file in ['ml','dnn']:
    for row in pd.read_csv('results/'+file+'.csv').itertuples():
        preds=pd.read_csv(f'results/{row.model}.csv')
        assert preds['query'].tolist()==d[d.split=='test']['query'].tolist()
        assert np.isclose((preds.label==preds.predicted).mean(),row.accuracy)
print('Test identities and accuracies verified')
