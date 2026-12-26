import numpy as np
from optimizers import Optimizer

# Activation helpers from the uploaded Deep_NN_Scratch_HyperParameterTuning lab.
# Clip sigmoid inputs at the call site to keep exponentials finite.
def sigmoid(Z):
    return 1/(1+np.exp(-Z))

def relu(Z):
    return np.maximum(0,Z)

class Net:
    def __init__(self,dims,act='relu',init='he',drop=0,l1=0,l2=0,seed=42):
        self.rng=np.random.default_rng(seed)
        self.act,self.drop,self.l1,self.l2=act,drop,l1,l2
        self.p=[]
        for a,b in zip(dims,dims[1:]):
            scale={'he':np.sqrt(2/a),'xavier':np.sqrt(2/(a+b)),'random':.05}[init]
            self.p.extend([self.rng.normal(0,scale,(a,b)),np.zeros(b)])
    def hidden(self,z):
        if self.act=='relu': return relu(z),z>0
        if self.act=='leaky': return np.maximum(.01*z,z),np.where(z>0,1.,.01)
        if self.act=='tanh':
            h=np.tanh(z)
            return h,1-h*h
        if self.act=='sigmoid':
            h=sigmoid(z.clip(-500,500))
            return h,h*(1-h)
        raise ValueError(self.act)
    def forward(self,x,train=False):
        self.inputs=[];self.derivs=[]
        for i in range(0,len(self.p),2):
            self.inputs.append(x)
            z=x@self.p[i]+self.p[i+1]
            if i==len(self.p)-2:
                e=np.exp(z-z.max(1,keepdims=True))
                return e/e.sum(1,keepdims=True)
            x,d=self.hidden(z)
            if train and self.drop:
                mask=(self.rng.random(x.shape)>=self.drop)/(1-self.drop)
                x=x*mask;d=d*mask
            self.derivs.append(d)
    def backward(self,probs,y):
        delta=probs.copy()
        delta[np.arange(len(y)),y]-=1
        delta/=len(y)
        grads=[None]*len(self.p)
        for k in reversed(range(len(self.inputs))):
            w=self.p[2*k]
            grads[2*k]=self.inputs[k].T@delta+self.l1*np.sign(w)+self.l2*w
            grads[2*k+1]=delta.sum(0)
            if k: delta=(delta@w.T)*self.derivs[k-1]
        return grads
    def score(self,x,y):
        p=self.forward(x)
        return -np.log(p[np.arange(len(y)),y].clip(1e-15)).mean(),(p.argmax(1)==y).mean()
    def fit(self,x,y,v,t,opt='Adam',lr=.005,batch=32,epochs=50,patience=0,momentum=.9):
        batch={'Batch':len(y),'SGD':1}.get(opt,batch)
        step=Optimizer(self.p,opt,lr,momentum)
        history=[];best=np.inf
        for epoch in range(1,epochs+1):
            order=self.rng.permutation(len(y))
            for start in range(0,len(y),batch):
                j=order[start:start+batch]
                step.step(self.p,self.backward(self.forward(x[j],True),y[j]))
            loss,acc=self.score(x,y)
            vl,va=self.score(v,t)
            history.append([epoch,loss,acc,vl,va,step.t])
            if vl<best-1e-5:
                best,at=vl,epoch
                saved=[p.copy() for p in self.p]
            if patience and epoch-at>=patience: break
        if patience:self.p=saved
        return history
