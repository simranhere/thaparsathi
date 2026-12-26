"""Run only on the host. Never publish the export."""
from storage import database,MODE
from engine import ROOT
import csv
with database() as db:
    with (ROOT/'review.csv').open('x',newline='',encoding='utf-8') as f:
        w=csv.writer(f)
        w.writerow('query label group style split consent'.split())
        for r in db.execute("SELECT question,topic,participant,style,consent FROM donations"):
            w.writerow([r['question'],r['topic'],r['participant'],r['style'],'',r['consent']])
    for r in db.execute('SELECT topic,sum(helpful) AS positive,count(*) AS total FROM feedback GROUP BY topic'):
        print(r['topic'],r['positive'],'helpful out of',r['total'])
