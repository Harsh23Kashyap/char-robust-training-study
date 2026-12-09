"""Check a diagnostic export by independently recounting saved evaluation rows."""
import json
import sys
from pathlib import Path


def check(path):
    exported = json.loads(Path(path).read_text())
    data = json.loads((Path(__file__).parents[1] / 'dist/data.json').read_text())
    for key in ('schema', 'package_version', 'data_sha256'):
        assert exported.get(key) == data[key], f'{key} differs'
    assert exported.get('claim_ids') == ['C2', 'C3', 'C4'], 'unexpected claims'
    record = exported['diagnostic']
    method, label, metric = record['method'], record['gold_label'], record['metric']
    assert method in ('normal', 'a3t_search')
    assert label in ('all', '0', '1')
    assert metric in ('clean', 'exhaustive')
    rows = data['rows']
    assert len(rows) == 300 and {r['label'] for r in rows} == {0, 1}
    chosen = [r for r in rows if label == 'all' or r['label'] == int(label)]
    correct = sum(r[method][metric] for r in chosen)
    positive = sum((r['label'] if r[method]['clean'] else 1-r['label']) == 1 for r in rows)
    assert record['selected'] == len(chosen), 'denominator differs'
    assert record['correct'] == correct, 'correct count differs'
    assert record['positive_predictions'] == positive, 'prediction distribution differs'
    return len(chosen), correct, positive


if __name__ == '__main__':
    try:
        print('Diagnostic PASS: selected, correct, positive predictions =', check(sys.argv[1]))
    except (AssertionError, KeyError, ValueError) as error:
        print('Diagnostic FAIL:', error)
        sys.exit(1)
