# Voice Command Classifier

Compare user-supplied WAV command templates using acoustic feature vectors.

## Overview

- Mono PCM WAV feature extraction
- Normalized frame energy and zero-crossing rate
- Nearest-template classification

## Architecture

The feature pipeline reduces a recording into energy and zero-crossing statistics across fixed windows. A nearest-neighbor classifier compares templates.

The project is an independent, locally runnable engineering prototype. Its core logic is deliberately separated from the command-line demonstration to make it reusable from other Python code.

## Getting started

Requires Python 3.10+; uses the Python standard library unless otherwise noted. From the repository root:

```sh
python app.py
```

## Project layout

| File | Responsibility |
|---|---|
| `app.py` | Implementation and runnable demonstration |
| `test_app.py` | Deterministic behavior and edge-case checks |
| `README.md` | Documentation and usage |
| `.github/workflows/tests.yml` | Automated validation |

## Tests

```sh
python test_app.py
```

The tests check expected behavior against known inputs and do not require access to external services.

## Engineering considerations

User must supply labeled speech recordings. This small model is not robust speech recognition and has no bundled personal audio.

## Extensions

Potential next steps include larger datasets, stronger validation, observability and integration tests appropriate for a production deployment.
