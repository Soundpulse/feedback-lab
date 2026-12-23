import json,sys
from classify import ROOT, Bank, request, send

def score(rows):
    tp=pred=gold=exact=0
    for g,p in rows:
        a,b=set(g),set(p)
        tp+=len(a&b);pred+=len(b);gold+=len(a);exact+=a==b
    return 2*tp/(pred+gold),exact

if __name__=='__main__':
    for name,rows in json.loads((ROOT/'scores.json').read_text()).items():
        f,n=score(rows)
        print(name,len(rows),f'{f:.2%}',n,'exact')
    if '--live' in sys.argv:
        from prepare import rows
        d=json.loads((ROOT/'results/bank.json').read_text())
        bank=Bank(d['train'])
        prompt=d['inst']+' Categories: '+', '.join(d['cats'])
        print(score((g,send(request(q,bank,d['cats'],prompt))) for q,g in rows('test')))
