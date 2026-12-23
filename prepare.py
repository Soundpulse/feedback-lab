"""Build the example bank from the upstream public benchmark."""
import json, urllib.request
from classify import ROOT

def rows(split):
    url = 'https://raw.githubusercontent.com/NUSTM/ACOS/main/data/Restaurant-ACOS/rest16_quad_'+split+'.tsv'
    with urllib.request.urlopen(url,timeout=60) as r:
        lines = r.read().decode().splitlines()
    for line in lines:
        text,*items=line.split('\t')
        yield text, sorted({a.split()[1]+':'+['negative','neutral','positive'][int(a.split()[2])] for a in items})

if __name__=='__main__':
    train=list(rows('train'))
    inst,cats=(ROOT/'prompts/restaurant.txt').read_text().strip().split(' Categories: ')
    out=ROOT/'results/bank.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(dict(inst=inst,cats=cats.split(', '),train=train)))
    print(len(train),'training examples')
