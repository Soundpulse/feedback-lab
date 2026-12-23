"""Audit historical attribution for generic comments. No network calls."""
import argparse
import csv
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from source_route import GENERIC

ACTIVITY = ('stay', 'dining', 'gaming')
LABELS = ('area', 'department', 'subcategory')
MISSING = {'', 'null', 'none', 'n/a', 'nan', '[]'}


def clean(s):
    return unicodedata.normalize('NFKC', s or '').strip().casefold()


def phrase(s):
    return re.sub(r'[.!?,。]+$', '', clean(s)).strip()


def summarize(counts):
    n = sum(counts.values())
    top = max(counts.values())
    return dict(n=n, counts=dict(counts.most_common()),
                leaders=sorted(x for x, c in counts.items() if c == top),
                top_share=top/n,
                entropy_bits=-sum(c/n*math.log2(c/n) for c in counts.values()))


def audit(rows, phrases) -> dict:
    """Return aggregate counts, conditional distributions and path frequencies."""
    paths = Counter()
    total = 0
    for row in rows:
        total += 1
        if not phrase(row['comment']) or phrase(row['comment']) not in phrases:
            continue
        pattern = ' + '.join(k.title() for k in ACTIVITY if clean(row[k]) not in MISSING) or 'Blank'
        labels = tuple((row[k] or '').strip() if clean(row[k]) not in MISSING else '(missing)' for k in LABELS)
        paths[(pattern, *labels)] += 1
    if not paths:
        raise ValueError('No generic matches. Check the phrase file and input columns.')
    groups = defaultdict(lambda: defaultdict(Counter))
    for path, count in paths.items():
        for level, value in zip(LABELS, path[1:]):
            groups[path[0]][level][value] += count
    return dict(input_rows=total, matched=sum(paths.values()),
                patterns={k: {level: summarize(c) for level, c in levels.items()}
                          for k, levels in groups.items()},
                paths=[dict(zip(('pattern', *LABELS, 'count'), (*path, n)))
                       for path, n in paths.most_common()])


def chart(report, dest, title):
    import plotly.graph_objects as go
    import html
    edges, outgoing, nodes = Counter(), Counter(), {}
    for row in report['paths']:
        ids = []
        for stage, field in enumerate(('pattern', *LABELS)):
            key = (stage, row[field])
            ids.append(nodes.setdefault(key, len(nodes)))
        for a, b in zip(ids, ids[1:]):
            edges[a, b] += row['count']
            outgoing[a] += row['count']
    cols = ['#6D51BC', '#1977A3', '#00796B', '#B14D75']
    fig = go.Figure(go.Sankey(arrangement='snap',
        node=dict(label=[html.escape(v) for _, v in nodes], pad=12, thickness=18,
                  color=[cols[i] for i, _ in nodes]),
        link=dict(source=[a for a,b in edges], target=[b for a,b in edges],
                  value=list(edges.values()), color='rgba(85,112,162,0.25)',
                  customdata=[n/outgoing[a] for (a,b),n in edges.items()],
                  hovertemplate='%{source.label} → %{target.label}<br>%{value} rows · %{customdata:.1%} of source<extra></extra>')))
    height = max(650, 170 + 33*max(Counter(i for i, _ in nodes).values()))
    fig.update_layout(title=f'{title} · {report["matched"]} generic rows / {report["input_rows"]} total',
                      height=height, font_size=14, margin=dict(t=115,l=35,r=35,b=25))
    for i, label in enumerate(['Visit fields', 'Area', 'Department', 'Subcategory']):
        fig.add_annotation(x=i/3, y=1, yshift=32, xref='paper', yref='paper',
                           text='<b>'+label+'</b>', showarrow=False)
    fig.write_html(dest, include_plotlyjs=True, include_mathjax=False, auto_open=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--phrases', type=Path, help='Replace defaults with one generic phrase per line')
    parser.add_argument('--out', type=Path, default=Path('local/audit'))
    args = parser.parse_args()
    terms = args.phrases.read_text(encoding='utf-8-sig').splitlines() if args.phrases else GENERIC
    with args.csv.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        missing = {'comment', *ACTIVITY, *LABELS}.difference(reader.fieldnames or [])
        if missing:
            parser.error('Missing columns: '+', '.join(sorted(missing)))
        report = audit(reader, {phrase(x) for x in terms})
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out/'audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    title = 'Synthetic demo' if args.csv.name == 'synthetic.csv' else 'Historical attribution'
    chart(report, args.out/'sankey.html', title)
    print(args.out, report['matched'], 'matches across', len(report['patterns']), 'patterns')


if __name__ == '__main__':
    main()
