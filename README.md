# Voice Command Classifier

The demo examines how simple signal measurements can distinguish synthetic audio patterns while exposing uncertain classifications. It is not a speech-to-text model.

[![Tests](https://github.com/Ykpern/voice-command-classifier/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/voice-command-classifier/actions/workflows/tests.yml)

## A synthetic waveform is a classifier sanity check

The supplied labelled waveform templates and query vectors are intentionally controlled. The fixture achieves complete accuracy with no uncertain cases. A steady template has RMS equal to its constant magnitude and no zero crossings.

| Measurement | Result | Report field |
| --- | --- | --- |
| Template classification accuracy | `1.0` | `accuracy` |
| Low-margin query count | `0` | `uncertain` |
| Per-template signal quality measurements | Object with `steady`, `alternating` | `engineering_analysis.templates` |

`templates` maps labels to numeric sample vectors; `queries` carries labelled evaluation vectors and `minimum_margin` marks uncertain results.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `templates`: object (2 keys); `queries`: array (2 items; object); `minimum_margin`: number.

## Classify features, audit signal quality separately

The feature extractor turns sample vectors into audio descriptors and compares query vectors to labelled templates. The evaluation applies a margin threshold. The quality module independently calculates RMS, peak, zero-crossing rate, clipping fraction and crest factor for the supplied vectors.

A nearest-template comparison measures distance in feature space. Clipping, crest factor and zero crossings explain signal characteristics; they do not establish accuracy on recorded speech from real users.

### Template predictions and signal diagnostics

Template matching and input quality are distinct analyses: the quality report describes the synthetic vectors without claiming speech recognition.

```mermaid
flowchart TD
    A["Labelled waveform templates"] --> B["Extract template feature vectors"]
    Q["Query waveform"] --> C["Extract query feature vector"]
    B --> D["Compare query with template vectors"]
    C --> D
    D --> E["Find predicted label and margin"]
    E --> F{"Margin below threshold?"}
    F -->|Yes| G["Flag uncertain prediction"]
    F -->|No| H["Retain prediction"]
    G --> I["Evaluation accuracy and uncertainty"]
    H --> I
    A --> J["Measure sample RMS, peak and crossings"]
    Q --> J
    J --> K["Clipping fraction and crest factor"]
    I --> L["Combined audio report"]
    K --> L
```

## Interpretation limits

The vectors are synthetic and the model is a small template comparison, not a voice assistant or production speech recognition engine.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/voice-command-classifier.git
cd voice-command-classifier
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`audio_features.py`](audio_features.py) | Extract features and classify | `features`, `wav_features`, `classify` |
| [`voice_evaluation.py`](voice_evaluation.py) | Predictions and quality metrics (scenario orchestration) | `base_run`, `run` |
| [`signal_quality.py`](signal_quality.py) | Measure signal quality | `quality`, `analyze` |

## Follow-up experiment

Compare a steady signal with an alternating one; examine the zero-crossing and classification results.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_signal_quality.py`](test_signal_quality.py) checks the sample invariants, including:

```python
self.assertEqual(report['templates']['steady']['crossings_per_sample'], 0)
self.assertEqual(report['templates']['alternating']['crossings_per_sample'], 1)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_audio_features.py
python test_voice_evaluation.py
python test_server.py
python test_signal_quality.py
python test_client.py
python test_batch_runner.py
```
