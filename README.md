# Voice Command Classifier

[![Tests](https://github.com/Ykpern/voice-command-classifier/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/voice-command-classifier/actions/workflows/tests.yml)

The demo examines how simple signal measurements can distinguish synthetic audio patterns while exposing uncertain classifications. It is not a speech-to-text model.

## How it works

The feature extractor turns sample vectors into audio descriptors and compares query vectors to labelled templates. The evaluation applies a margin threshold. The quality module independently calculates RMS, peak, zero-crossing rate, clipping fraction and crest factor for the supplied vectors.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/voice-command-classifier.git
cd voice-command-classifier
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`templates` maps labels to numeric sample vectors; `queries` carries labelled evaluation vectors and `minimum_margin` marks uncertain results.

| Field | Shape in the fixture |
| --- | --- |
| `templates` | object (2 keys) |
| `queries` | array (2 items; object) |
| `minimum_margin` | number |

The following is an **excerpt** of the shipped fixture, shown to illustrate its structure. Use the complete `examples/scenario.json` for execution.

```json
{
  "minimum_margin": 0.1
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `accuracy` | Template classification accuracy | `1.0` |
| `uncertain` | Low-margin query count | `0` |
| `engineering_analysis.templates` | Per-template signal quality measurements | Object with `steady`, `alternating` |

The `engineering_analysis` section comes from `signal_quality.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Compare a steady signal with an alternating one; examine the zero-crossing and classification results.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`audio_features.py`](audio_features.py) | Extract features and classify. |
| [`voice_evaluation.py`](voice_evaluation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`signal_quality.py`](signal_quality.py) | Measure signal quality. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `signal_quality.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_signal_quality.py`](test_signal_quality.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['templates']['steady']['crossings_per_sample'], 0)
self.assertEqual(report['templates']['alternating']['crossings_per_sample'], 1)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_audio_features.py
python test_voice_evaluation.py
python test_server.py
python test_signal_quality.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The vectors are synthetic and the model is a small template comparison, not a voice assistant or production speech recognition engine.
