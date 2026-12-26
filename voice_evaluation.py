"""Evaluate acoustic nearest-template classification on synthetic sample vectors, report distance margins and reject low-confidence matches."""
from audio_features import features, classify
import math

def base_run(data):
    templates = {label: features(samples) for label, samples in data['templates'].items()}
    rows = []
    if len(templates) < 2:
        raise ValueError('Two templates required')
    for q in data['queries']:
        v = features(q['samples'])
        dist = sorted(((math.dist(v, t), name) for name, t in templates.items()))
        margin = dist[1][0] - dist[0][0]
        label = classify(v, templates)
        rows.append({'expected': q['label'], 'prediction': label if margin >= data.get('minimum_margin', 0) else 'uncertain', 'margin': round(margin, 4), 'nearest_distance': round(dist[0][0], 4)})
    return {'predictions': rows, 'accuracy': sum((r['expected'] == r['prediction'] for r in rows)) / max(1, len(rows)), 'uncertain': sum((r['prediction'] == 'uncertain' for r in rows))}


from signal_quality import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
