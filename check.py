"""Checks public/stories.json before it goes live. Run from the project folder: python3 check.py"""
import json,os,re,sys,datetime
S=json.load(open('public/stories.json'));bad=[];K={'Politics','Science','Current affairs','Philosophy','Great books','History'}
ids=[x.get('id') for x in S]
if len(ids)!=len(set(ids)): bad.append('duplicate ids')
for x in S:
    n=x.get('id','?')
    def need(ok,why):
        if not ok: bad.append(f'{n}: {why}')
    need(re.fullmatch(r'[a-z0-9-]+',n),'bad id')
    need(x.get('k') in K,'bad topic')
    need(len(x.get('b',[]))==5,'needs 5 captions'); need(len(x.get('f',[]))==5 and all(len(p)==3 for p in x.get('f',[])),'needs 5 camera points')
    for t in('who','h','q','s','art'): need(isinstance(x.get(t),str) and x[t],f'missing {t}')
    need(all(len(c)<=230 for c in x.get('b',[])),'caption too long'); need(len(x.get('h',''))<=75,'headline too long')
    need(re.fullmatch(r'#[0-9a-f]{6}',x.get('deep','')),'bad colour'); need(isinstance(x.get('w'),int) and isinstance(x.get('h2'),int),'missing picture size')
    need(os.path.exists('public/'+x.get('img','')),'picture missing')
    need('added' not in x or re.fullmatch(r'\d{4}-\d\d-\d\d',x['added']),'bad added date')
    if x.get('au'): need(os.path.exists('public/'+x['au']) and len(x.get('cue',[]))==5 and x['cue']==sorted(x['cue']),'narration incomplete')
    if 'when' in x:
        d=datetime.date.fromisoformat(x['when']); need(d<=datetime.date.today()+datetime.timedelta(days=1),'date in future')
        need(x.get('links') and all(l[1].startswith('https://') for l in x['links']),'news needs source links')
print('\n'.join(bad) or f'OK: {len(S)} stories'); sys.exit(bool(bad))
