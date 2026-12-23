"""Standard library only. Default prints the request without sending it."""
import argparse, json, math, os, re, urllib.request
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent

def words(text):
    return re.findall('[a-z0-9]+', text.lower())

class Bank:
    def __init__(self, rows):
        self.rows = rows
        self.tf = [Counter(words(q)) for q, _ in rows]
        self.lengths = [sum(x.values()) for x in self.tf]
        self.avg = sum(self.lengths) / len(rows)
        if not self.avg:
            raise ValueError('English tokenizer found no terms')
        df = Counter(w for row in self.tf for w in row)
        self.idf = {w: math.log((len(rows)+1)/(n+.5)) for w,n in df.items()}

    def top(self, q, k=8):
        terms = set(words(q))
        def rank(i):
            row = self.tf[i]
            return -sum(self.idf[w]*row[w]/(row[w]+.3+.9*self.lengths[i]/self.avg)
                        for w in terms if w in row)
        return sorted((i for i,(s,_) in enumerate(self.rows) if s != q), key=rank)[:k]

def request(q, bank, categories, system, k=8):
    messages = [dict(role='system', content=system)]
    for i in bank.top(q,k):
        text, labels = bank.rows[i]
        messages.extend([dict(role='user',content=text),
                         dict(role='assistant',content=json.dumps(dict(pairs=labels)))])
    messages.append(dict(role='user',content=q))
    vals = [c+':'+p for c in categories for p in ['positive','negative','neutral']]
    schema = dict(type='object',properties=dict(pairs=dict(type='array',items=dict(type='string',enum=vals))),required=['pairs'],additionalProperties=False)
    return dict(model=os.getenv('MODEL','RadixArk/Qwen3.8-Flash-Next-NVFP4'),messages=messages,
                temperature=0,max_tokens=192,chat_template_kwargs={'enable_thinking':False},
                response_format=dict(type='json_schema',json_schema=dict(name='rest',strict=True,schema=schema)))

def send(body):
    url = os.getenv('CHAT_URL','http://localhost:8000/v1/chat/completions')
    headers = {'Content-Type':'application/json'}
    if os.getenv('API_KEY'):
        headers['Authorization'] = 'Bearer '+os.environ['API_KEY']
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req,timeout=90) as res:
        pairs = json.loads(json.load(res)['choices'][0]['message']['content'])['pairs']
    valid = body['response_format']['json_schema']['schema']['properties']['pairs']['items']['enum']
    if not isinstance(pairs,list) or not all(x in valid for x in pairs):
        raise ValueError('Invalid pairs')
    return sorted(set(pairs))

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('review')
    p.add_argument('--live',action='store_true')
    p.add_argument('--shots',type=int,choices=range(9),default=8)
    p.add_argument('--bank',type=Path,default=ROOT/'results/bank.json')
    args = p.parse_args()
    data = json.loads(args.bank.read_text(encoding='utf8'))
    body = request(args.review,Bank(data['train']),data['cats'],data['inst']+' Categories: '+', '.join(data['cats']),args.shots)
    print(json.dumps(send(body) if args.live else body,indent=2,ensure_ascii=False))
