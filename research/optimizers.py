import numpy as np

class Optimizer:
    def __init__(self, params, name, lr, momentum):
        self.m=[np.zeros_like(x) for x in params]
        self.v=[np.zeros_like(x) for x in params]
        self.name,self.lr,self.beta,self.t=name,lr,momentum,0
    def step(self,params,grads):
        self.t+=1
        for i,(p,g) in enumerate(zip(params,grads)):
            if self.name=='Momentum':
                self.m[i]=self.beta*self.m[i]+g
                g=self.m[i]
            elif self.name=='RMSProp':
                self.v[i]=.9*self.v[i]+.1*g*g
                g=g/(np.sqrt(self.v[i])+1e-8)
            elif self.name=='Adam':
                self.m[i]=.9*self.m[i]+.1*g
                self.v[i]=.999*self.v[i]+.001*g*g
                g=(self.m[i]/(1-.9**self.t))/(np.sqrt(self.v[i]/(1-.999**self.t))+1e-8)
            elif self.name not in ('Batch','SGD','Mini'): raise ValueError(self.name)
            p-=self.lr*g
