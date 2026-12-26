from common import *
from network import Net

def run():
    vec=Pipeline(features('Word',False))
    x=vec.fit_transform(tr.text,y).toarray()
    z=vec.transform(va.text).toarray()
    test=vec.transform(te.text).toarray()
    curves=[];runs=[]
    def trial(name,opt='Adam',lr=.005,batch=32,epochs=50,layers=(48,24),patience=0,momentum=.9,**kw):
        net=Net([x.shape[1],*layers,len(labels)],**kw)
        start=time.perf_counter()
        hist=net.fit(x,y,z,v,opt,lr,batch,epochs,patience,momentum)
        duration=time.perf_counter()-start
        vf=f1_score(v,net.forward(z).argmax(1),average='macro')
        curves.extend([[name,*r] for r in hist])
        info=dict(opt=opt,lr=lr,batch={'Batch':len(y),'SGD':1}.get(opt,batch),epochs=len(hist),budget=epochs,updates=hist[-1][-1],layers=str(layers),act=net.act,init=kw.get('init','he'),drop=net.drop,l1=net.l1,l2=net.l2,patience=patience,momentum=momentum,loss_jitter=np.std(np.diff(np.array(hist)[:,3])[-10:]))
        runs.append((name,net,duration,vf,info))
    for opt,rate in zip(['Batch','SGD','Mini','Momentum','RMSProp','Adam'],[.5,.02,.2,.05,.002,.005]):
        trial(opt,opt,rate)
    for a in ['tanh','sigmoid','leaky']:trial(a,act=a)
    for init in ['random','xavier']:trial(init,init=init)
    trial('L1',l1=.0001);trial('L2',l2=.001);trial('Dropout',drop=.35);trial('Early',patience=5)
    for lr in [.0001,.001,.01,.1]:trial('lr'+str(lr),lr=lr)
    for b in [16,64,128]:trial('batch'+str(b),batch=b)
    for i,(layers,epochs,mom) in enumerate([((16,),50,.8),((64,32),100,.9),((64,32,16),100,.99),((128,64,32,16),200,.9)]):
        trial('depth'+str(i+1),'Momentum',.03,layers=layers,epochs=epochs,momentum=mom,patience=8)
    best=max(runs,key=lambda r:r[3])
    print('Selected by validation',best[0])
    rows=[]
    for name,net,duration,vf,info in runs:
        rows.append(evaluate(name,lambda:net.forward(test),duration,vf,info))
    pd.DataFrame(rows).to_csv('results/dnn.csv',index=False)
    pd.DataFrame(curves,columns='model epoch loss accuracy val_loss val_accuracy updates'.split()).to_csv('results/history.csv',index=False)
if __name__=='__main__':run()
