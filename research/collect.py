"""Local volunteer intake. Review and label the exported file before analysis."""
import csv,secrets
from pathlib import Path
print('UCS551 campus question study. Participation is voluntary. Your anonymous example may be shared with instructors in the project ZIP. Do not include personal or sensitive details. Stop before saving at any time.')
if input('Consent to this use? Type yes to continue: ').strip().lower()!='yes':quit()
group=secrets.token_hex(6)
target=Path('intake.csv')
while True:
    question=input('Type a campus question, or press Enter to finish: ').strip()
    if not question:break
    if question.startswith(('=','+','-','@')) or '@' in question or any(len(s)>=7 and s.isdigit() for s in question.split()):
        print('Please remove identifiers or leading special characters.');continue
    if input('Checked for personal details? Type save: ')!='save':continue
    new=not target.exists()
    with target.open('a',newline='',encoding='utf-8') as f:
        w=csv.writer(f)
        if new:w.writerow('query label group style split consent'.split())
        w.writerow([question,'',group,'','','yes'])
