from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import textwrap
ml=pd.read_csv('results/ml.csv').set_index('model')
dn=pd.read_csv('results/dnn.csv').set_index('model')
h=pd.read_csv('results/history.csv')
allruns=pd.concat([ml,dn])
a,b=ml.val_f1.idxmax(),dn.val_f1.idxmax()
ch=pd.read_csv('results/challenge.csv')
ink='#143a42';teal='#00796d';gold='#db8747'
plt.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#afbfbb','text.color':ink,'axes.titlelocation':'left','axes.titleweight':'bold','axes.titlepad':9})
pdf=PdfPages('Report.pdf')
def page(n,title):
    global fig
    fig=plt.figure(figsize=(8.27,11.69))
    fig.text(.08,.945,'THAPARSATHI    /    UCS551                                      CONVERSATIONAL AI     •     TIET',color=teal,weight='bold',size=10)
    fig.text(.08,.886,title,size=21,weight='bold')
    fig.text(.08,.035,f'PRABHSIMRAN SINGH     /     INTENT CLASSIFICATION                                            {n:02d}     /     06',weight='bold',color=teal)
def para(y,s):
    fig.text(.08,y,textwrap.fill(s,91),va='top',size=10,linespacing=1.43)
def end():
    pdf.savefig(fig);plt.close(fig)
def chart(pos,title):
    ax=fig.add_axes(pos);ax.set_title(title);return ax
def table(pos,data):
    ax=fig.add_axes(pos);ax.axis('off')
    tb=ax.table(cellText=data.values,colLabels=data.columns,bbox=[0,0,1,1],cellLoc='center')
    tb.auto_set_font_size(False);tb.set_fontsize(8)
    for (r,c),cell in tb.get_celld().items():
        cell.set_edgecolor('white');cell.set_facecolor(ink if not r else '#e6f1ed' if r%2 else '#f4f7f7')
        if not r:cell.set_text_props(color='white',weight='bold')
def compare(names):
    d=allruns.loc[names,['val_f1','accuracy','macro_f1','train_s','infer_ms']].round(4).reset_index()
    d.columns=['Run','Val F1','Test acc.','Macro F1','Fit (s)','Infer (ms)']
    return d
def lines(pos,title,names,field):
    ax=chart(pos,title)
    for name in names:
        r=h[h.model==name];ax.plot(r.epoch,r[field],label=name)
    ax.legend(frameon=False,ncol=2,fontsize=7);ax.set_xlabel('Epoch')
def bars(pos,title,names,labs=None,metric='macro_f1'):
    ax=chart(pos,title)
    ax.bar(labs or names,dn.loc[names,metric],color=teal)
    if metric=='macro_f1':ax.set_ylim(0,1)
    ax.tick_params(axis='x',labelsize=7)
page(1,'Routing multilingual campus questions')
para(.84,f'The assistant routes a single query to one of ten student services. It returns an English guidance card and a TIET link. It cannot check a student record, retrieve a live deadline or calculate eligibility. Data source for this run: {df.source.iloc[0]}.')
para(.726,f'The validation-selected ML model ({a}) reached {ml.loc[a,"accuracy"]:.1%} test accuracy. The validation-selected neural network ({b}) reached {dn.loc[b,"accuracy"]:.1%}. The offline demo uses NB_Char for compact in-browser scoring. Its top-choice test accuracy was {ml.loc["NB_Char","accuracy"]:.1%} before clarification.')
ax=chart([.19,.365,.38,.22],'Queries by service')
df.label.value_counts().sort_index().plot.barh(ax=ax,color=teal);ax.set_ylabel('')
ax=chart([.69,.365,.22,.22],'Query length')
ax.hist(df.words,bins=np.arange(df.words.min()-.5,df.words.max()+1.5),color=gold,rwidth=.85);ax.set_xlabel('Whitespace tokens')
para(.285,f'{len(tr)} training, {len(va)} validation and {len(te)} test rows. The synthetic design uses 12 topic pairs per label, each expressed through four English, four mixed Roman Punjabi and four Gurmukhi frames. The first eight topics train, two validate and two test. All translations and variants of a topic stay together.')
para(.145,'TIET pages inform the service directory only. Generated labels follow each topic. Common sentence frames recur across splits, so accuracy measures recognition of related phrases. It cannot establish performance on real student traffic. See topics.txt for source URLs and the exact bilingual vocabulary.')
end()
page(2,'Which text features survive selection?')
para(.835,'Normalize Unicode to NFC, lowercase and retain Latin letters, digits and Gurmukhi. Drop empty and duplicate questions. Keep function words for short mixed queries. Fit counts, word TF-IDF or character TF-IDF (3–5 characters within words) inside three grouped training folds. Tune each classifier by macro F1, then refit on training rows.')
ax=chart([.12,.49,.79,.205],'Test macro F1 across four classifiers')
for i,f in enumerate(['NB','KNN','Tree','Forest']):
    names=[f+'_'+k+s for k in ['BoW','Word','Char'] for s in ['','_chi']]
    ax.bar(np.arange(6)+.19*(i-1.5),ml.loc[names,'macro_f1'],.18,label=f)
ax.set_xticks(range(6),['Counts','Counts + χ²','Word','Word + χ²','Char','Char + χ²']);ax.legend(ncol=4,loc='upper center',frameon=False);ax.set_ylim(0,1.16)
table([.08,.26,.84,.165],compare([ml.loc[ml.index.str.startswith(k)].val_f1.idxmax() for k in ['NB','KNN','Tree','Forest']]+[b]))
para(.215,f'Keeping the top 120 chi-square features changed character Naive Bayes test F1 from {ml.loc["NB_Char","macro_f1"]:.3f} to {ml.loc["NB_Char_chi","macro_f1"]:.3f}. Rare fragments can disappear under a tight feature budget. The neural experiments use all word TF-IDF features.')
para(.112,'Each row above maximizes validation F1 within its family. Inference covers the entire test set. ML includes vectorization, DNN uses precomputed features. Fit time excludes grid search. See results/ml.csv for parameters and cross-validation scores.')
end()
page(3,'Six ways to update the same network')
para(.84,'Each run starts with the same He weights (seed 42), hidden layers of 48 and 24 ReLU units, softmax and mean categorical cross-entropy. NumPy backpropagation starts with (probability minus one-hot target) divided by batch size. Epochs are fixed at 50. Step sizes differ, so the comparison covers these configurations only.')
opts=dn.index[:6]
lines([.12,.54,.42,.18],'Validation loss',opts,'val_loss')
bars([.625,.54,.29,.18],'Training seconds',opts,['Full','SGD','Mini','Mom','RMS','Adam'],'train_s')
d=dn.loc[opts,['lr','batch','updates','loss_jitter','macro_f1']].round(5).reset_index()
d.columns=['Optimizer','Rate','Batch','Updates','Jitter','Test F1']
table([.08,.28,.84,.185],d)
para(.238,'Jitter is the standard deviation of the last ten changes in validation loss. Flat loss alone can indicate stalled learning. Full-batch training gets only one update each epoch, while SGD updates after every example. Compare the update counts before interpreting the time gap.')
para(.126,'Momentum accumulates gradients with coefficient 0.9. RMSProp divides by a running root mean square. Adam corrects both moment estimates for initialization bias. The full epoch history includes loss and accuracy on both partitions.')
end()
page(4,'Generalization and model selection')
para(.84,'A systematic search changes one setting around Adam (0.005, batch 32) for activation, initialization, rate, batch size and regularization. Additional depth trials vary several settings jointly. Select by validation macro F1, breaking ties by run order.')
ax=chart([.12,.555,.35,.16],'Adam cross-entropy')
r=h[h.model=='Adam']
for field in ['loss','val_loss']:ax.plot(r.epoch,r[field],label=field)
ax.legend(frameon=False);ax.set_xlabel('Epoch')
lines([.57,.555,.35,.16],'Activation / validation accuracy',['Adam','tanh','sigmoid','leaky'],'val_accuracy')
bars([.12,.32,.35,.145],'Learning rate / test F1',['lr0.0001','lr0.001','Adam','lr0.01','lr0.1'],['.0001','.001','.005','.01','.1'])
bars([.57,.32,.35,.145],'Batch size / test F1',['batch16','Adam','batch64','batch128'],['16','32','64','128'])
bars([.12,.1,.35,.14],'Regularization / test F1',['Adam','L1','L2','Dropout','Early'],['Base','L1','L2','Drop','Early'])
fig.text(.55,.235,textwrap.fill(f'Adam finished at {r.accuracy.iloc[-1]:.1%} training and {r.val_accuracy.iloc[-1]:.1%} validation accuracy. A growing gap signals overfitting. We tested L1 (0.0001), L2 (0.001), inverted dropout (35%) and restoring the lowest validation loss after five stale epochs. Adam denotes ReLU in the activation plot.',41),size=9,va='top',linespacing=1.35)
end()
page(5,'Where the assistant makes mistakes')
for j,n in enumerate(['NB_Char',b]):
    ax=chart([.17+.425*j,.558,.305,.235],n+'  /  test counts')
    p=pd.read_csv('results/'+n+'.csv')
    cm=confusion_matrix(p.label,p.predicted,labels=labels)
    ax.imshow(cm,cmap='BuGn');ax.set_xticks(range(10),labels,rotation=65,ha='right',fontsize=7);ax.set_yticks(range(10),labels,fontsize=7)
    for (i,k),val in np.ndenumerate(cm):
        if val:ax.text(k,i,val,ha='center',va='center',color='white' if val>cm.max()/2 else ink,fontsize=7)
para(.464,'Rows are intended services and columns are predictions. In the synthetic run, “seat confirmation” overlapped with exam seating, while “missed classes” sounded academic. Both phrases lack the more explicit cues “admission” or “attendance”. A follow-up question could distinguish these meanings.')
para(.333,f'On 30 separately authored challenge questions, the demo returned {(ch.response==ch.label).sum()} correct replies, {(ch.response=="Clarify").sum()} clarifications and {((ch.response!=ch.label)&(ch.response!="Clarify")).sum()} incorrect routes. It asks for clarification when the top two log scores differ by less than 0.65. This heuristic is uncalibrated. The challenge is small and synthetic.')
para(.216,'Next, obtain consent for anonymous questions, group by participant and recheck labels with a second reviewer. Retain a fresh independent test set. Include genuinely ambiguous and unrelated requests to measure false routing before using the guide with students.')
para(.102,'Supporting files include raw and processed data, row-level predictions, experiment tables and the training history. All timings reflect one local run and may vary.')
end()
page(6,'Traditional ML and neural networks')
names=[ml.loc[ml.index.str.startswith(k)].val_f1.idxmax() for k in ['NB','KNN','Tree','Forest']]+['Mini','Momentum','RMSProp','Adam',b]
names=list(dict.fromkeys(names))
ax=chart([.23,.54,.68,.27],'Macro F1 by model')
idx=np.arange(len(names))
ax.barh(idx+.18,allruns.loc[names,'val_f1'],.36,label='Validation',color=gold)
ax.barh(idx-.18,allruns.loc[names,'macro_f1'],.36,label='Test',color=teal)
ax.set_yticks(idx,names);ax.set_xlim(0,1);ax.legend(loc='upper left',bbox_to_anchor=(0,-.08),ncol=2,frameon=False)
styles={}
for name in dict.fromkeys([a,b,'NB_Char']):
    p=pd.read_csv('results/'+name+'.csv')
    styles[name]=p.label.eq(p.predicted).groupby(p['style']).mean()
table([.08,.27,.84,.125],pd.DataFrame(styles).round(3).rename_axis('Style').reset_index())
para(.212,'The table reports accuracy before clarification. Mixed questions reuse English topic words inside Roman Punjabi frames. This limits what the mixed score says about free-form Punjabi. Participants may use entirely different spellings or omit the service name.')
para(.113,'The top neural run and the top traditional model are selected by validation F1. A higher test score on another row does not justify switching the selected model after evaluation.')
end()
pdf.close()
