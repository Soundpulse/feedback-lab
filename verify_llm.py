"""Score public category and sentiment pairs offline."""
import json
from pathlib import Path


def main():
    rows = Path(__file__).with_name('pair_runs.jsonl').read_text().splitlines()
    assert len(rows) == 583
    gold, first, retry, polarity = zip(*(json.loads(row) for row in rows))
    assert sum(r is not None for r in retry) == 97
    selected = [r if r is not None else y for r, y in zip(retry, first)]
    gold, first, selected, polarity = [list(map(set, l)) for l in (gold, first, selected, polarity)]
    for name, predictions in [('single', first), ('selective', selected), ('polarity', polarity)]:
        tp = sum(len(a & b) for a, b in zip(gold, predictions))
        n, m = sum(map(len, predictions)), sum(map(len, gold))
        exact = sum(a == b for a, b in zip(gold, predictions))
        print(f'{name}: P {100*tp/n:.2f} R {100*tp/m:.2f} F1 {200*tp/(m+n):.2f} exact {exact}')
    diff = [a != g for g, a, b in zip(gold, first, selected) if a != b]
    print(f'Disputed: {len(diff)}, first pass errors: {sum(diff)}')
    for old, new in [(first, selected), (selected, polarity)]:
        fixed = sum(a != g == b for g, a, b in zip(gold, old, new))
        lost = sum(a == g != b for g, a, b in zip(gold, old, new))
        print(f'Fixed {fixed}, lost {lost}')


if __name__ == '__main__':
    main()
