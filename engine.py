"""Inference with the exact character TF-IDF and NB weights from research/ml.py."""
import json, math, re, unicodedata
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'research'
model=json.loads((DATA/'model.json').read_text())
guide=model['guide']

def classify(query):
    words=re.findall('[a-z0-9\u0a00-\u0a7f]+',unicodedata.normalize('NFC',query).lower())
    counts=Counter()
    for word in words:
        s=' '+word+' '
        for n in range(3,6):
            for j in range(max(1,len(s)-n+1)):
                idx=model['vocab'].get(s[j:j+n])
                if idx is not None: counts[idx]+=1
            if n>=len(s):break
    features={k:v*model['idf'][k] for k,v in counts.items()}
    norm=math.sqrt(sum(v*v for v in features.values())) or 1
    scores=[prior+sum(v*weights[k]/norm for k,v in features.items())
            for prior,weights in zip(model['prior'],model['weights'])]
    ids=sorted(range(len(scores)),key=scores.__getitem__,reverse=True)
    labels=[model['labels'][i] for i in ids]
    return {'topic':labels[0] if scores[ids[0]]-scores[ids[1]]>=.65 else None,
            'choices':labels[:3] if counts else [],'ranked':labels[0]}

network=json.loads((DATA/'l1.json').read_text())

def neural(query):
    """Run the scratch L1 ReLU network without installing the training stack."""
    words=re.findall('[a-z0-9\u0a00-\u0a7f]+',unicodedata.normalize('NFC',query).lower())
    counts=Counter(network['vocab'][w] for w in words if w in network['vocab'])
    x=[counts[i]*idf for i,idf in enumerate(network['idf'])]
    norm=math.sqrt(sum(v*v for v in x))
    x=[v/(norm or 1) for v in x]
    params=network['params']
    for layer in range(0,len(params),2):
        w,b=params[layer:layer+2]
        out=b.copy()
        for scale,row in zip(x,w):
            if scale:
                for i,value in enumerate(row):out[i]+=scale*value
        x=[max(0,z) for z in out] if layer+2<len(params) else out
    # Argmax of logits and softmax give the same decision.
    return network['labels'][x.index(max(x))] if norm else None
