import pandas as pd, re,unicodedata,json
from pathlib import Path

def clean(s):
    return re.sub(r'[^a-z0-9\u0a00-\u0a7f]+',' ',unicodedata.normalize('NFC',s).lower()).strip()

def prepare():
    lines=Path('topics.txt').read_text().splitlines()
    rows=[]; guide={}
    for i in range(0,len(lines),3):
        label,url,answer=lines[i].split('|')
        guide[label]=[url,answer]
        for j,(en,pa) in enumerate(zip(lines[i+1].split(','),lines[i+2].split(','),strict=True)):
            group=f'{label}-{j}'
            split='train' if j<8 else 'validation' if j<10 else 'test'
            for style,topic,frames in [
                ('English',en,['Tell me about {}','Where can I check {}?','Any update on {}?','I need help with {}']),
                ('Mixed',en,['{} baare dasso','{} da ki scene aa?','{} di info kithon milu?','mainu {} bare daso']),
                ('Gurmukhi',pa,['{} ਬਾਰੇ ਦੱਸੋ','{} ਦੀ ਜਾਣਕਾਰੀ ਕਿੱਥੋਂ ਮਿਲੇਗੀ','{} ਬਾਰੇ ਕੋਈ ਖ਼ਬਰ ਹੈ?','ਮੈਨੂੰ {} ਬਾਰੇ ਜਾਣਨਾ ਹੈ'])]:
                for f in frames: rows.append([f.format(topic),label,group,style,split,'synthetic',url])
    df=pd.DataFrame(rows,columns='query label group style split source topic_url'.split())
    if Path('survey.csv').exists():
        s=pd.read_csv('survey.csv',dtype=str)
        assert s.consent.eq('yes').all() and s.label.isin(guide).all()
        assert s.split.isin(['train','validation','test']).all() and not s.isna().any().any()
        s['source']='survey';s['topic_url']='';s['group']='survey-'+s.group
        df=s[df.columns]
    df.to_csv('raw.csv',index=False)
    df['text']=df['query'].fillna('').map(clean)
    df=df[df.text!=''].copy()
    assert df.groupby('text').label.nunique().max()==1,'Resolve conflicting labels'
    assert df.groupby('group').split.nunique().max()==1
    df=df.drop_duplicates('text').copy()
    df['words']=df.text.str.split().str.len()
    assert set(df.label)==set(guide) and df.groupby('label').split.nunique().min()==3
    df.to_csv('processed.csv',index=False)
    Path('guide.json').write_text(json.dumps(guide,ensure_ascii=False,indent=2))
    print(df.groupby(['label','split']).size().unstack(),df.words.describe())
    return df
if __name__=='__main__': prepare()
