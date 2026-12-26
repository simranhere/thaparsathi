from common import *
def run():
    rows=[]
    folds=list(StratifiedGroupKFold(3,shuffle=True,random_state=42).split(tr.text,y,tr.group))
    for kind in ['BoW','Word','Char']:
        for select in (False,True):
            for name,model,grid in [
                ('NB',MultinomialNB(),{'model__alpha':[.1,1]}),
                ('KNN',KNeighborsClassifier(metric='cosine'),{'model__n_neighbors':[3,9]}),
                ('Tree',DecisionTreeClassifier(random_state=42),{'model__max_depth':[12,None]}),
                ('Forest',RandomForestClassifier(n_estimators=40,random_state=42),{'model__max_features':['sqrt',.2]})]:
                tag=name+'_'+kind+('_chi' if select else '')
                pipe=Pipeline(features(kind,select)+[('model',model)])
                search=GridSearchCV(pipe,grid,cv=folds,scoring='f1_macro',error_score='raise')
                search.fit(tr.text,y)
                m=search.best_estimator_
                vf=f1_score(v,m.predict(va.text),average='macro')
                rows.append(evaluate(tag,lambda:m.predict_proba(te.text),search.refit_time_,vf,dict(cv=search.best_score_,params=str(search.best_params_))))
                if tag=='NB_Char':
                    vector=m[0];nb=m[-1]
                    data=dict(labels=labels,guide=json.load(open('guide.json')),vocab=vector.vocabulary_,idf=vector.idf_.tolist(),weights=nb.feature_log_prob_.tolist(),prior=nb.class_log_prior_.tolist())
                    open('model.json','w').write(json.dumps(data,default=int,ensure_ascii=False))
    pd.DataFrame(rows).to_csv('results/ml.csv',index=False)
if __name__=='__main__':run()
