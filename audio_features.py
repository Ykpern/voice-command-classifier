import math, struct, wave

def features(samples, bins=8):
    if len(samples) < bins:
        raise ValueError('Recording too short')
    f = []
    for i in range(bins):
        chunk = samples[i * len(samples) // bins:(i + 1) * len(samples) // bins]
        rms = math.sqrt(sum((x * x for x in chunk)) / len(chunk)) / 32768
        z = sum(((a < 0) != (b < 0) for a, b in zip(chunk, chunk[1:]))) / max(1, len(chunk) - 1)
        f.extend([rms, z])
    return f

def wav_features(path):
    with wave.open(path, 'rb') as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ValueError('Mono 16-bit PCM required')
        raw = w.readframes(w.getnframes())
    return features(struct.unpack('<' + 'h' * (len(raw) // 2), raw))

def classify(vector, templates):
    return min(templates, key=lambda name: math.dist(vector, templates[name]))
if __name__ == '__main__':
    import sys
    if len(sys.argv) > 2:
        print(classify(wav_features(sys.argv[1]), {p: wav_features(p) for p in sys.argv[2:]}))
    else:
        print('Usage: python audio_features.py query.wav label1.wav label2.wav')
