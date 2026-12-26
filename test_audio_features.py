from audio_features import features, classify
a = features([1000] * 80)
b = features([1000, -1000] * 40)
assert classify(a, {'a': a, 'b': b}) == 'a'
assert a != b
print('Audio feature tests passed')
