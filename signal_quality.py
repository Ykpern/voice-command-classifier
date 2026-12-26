"""Audio signal quality measurements and clipping diagnostics."""

from math import sqrt

def quality(samples):
    if not samples: raise ValueError("Empty signal")
    n=len(samples)
    mean=sum(samples)/n
    rms=sqrt(sum(x*x for x in samples)/n)
    crossings=sum((a<0)!=(b<0) for a,b in zip(samples,samples[1:]))
    peak=max(abs(x) for x in samples)
    return {"mean":mean,"rms":rms,"peak":peak,"crossings_per_sample":crossings/max(1,n-1),
            "clip_fraction":sum(abs(x)>=32767 for x in samples)/n,
            "crest_factor":peak/rms if rms else None}

def analyze(data):
    return {"templates":{name:quality(samples) for name,samples in data["templates"].items()},
            "queries":[{"label":r["label"],**quality(r["samples"])} for r in data["queries"]]}
