"""Refit the fixed L1 experiment from the lab pipeline and check predictions."""
from common import *
from network import Net
from pathlib import Path

def export():
    vec=Pipeline(features('Word',False))
    X=vec.fit_transform(tr.text,y).toarray()
    net=Net([X.shape[1],48,24,len(labels)],l1=.0001)
    net.fit(X,y,vec.transform(va.text).toarray(),v)
    predicted=net.forward(vec.transform(te.text).toarray()).argmax(1)
    expected=pd.read_csv('results/L1.csv').predicted.tolist()
    assert [labels[i] for i in predicted]==expected
    Path('l1.json').write_text(json.dumps({
        'vocab':vec[0].vocabulary_,'idf':vec[0].idf_.tolist(),
        'labels':labels,'params':[p.tolist() for p in net.p]
    },default=int,ensure_ascii=False))
if __name__=='__main__': export()
