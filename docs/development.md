# Development Guide

## Setting Up Development Environment

### Prerequisites

- Python 3.10+
- Git
- System dependencies (FontForge, potrace)
- Virtual environment tool (venv, conda, etc.)

### Step-by-Step Setup

1. **Clone repository**
   ```bash
   git clone <repo>
   cd font-project
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Verify system dependencies**
   ```bash
   ./scripts/check_dependencies.sh
   ```

5. **Run tests**
   ```bash
   pytest tests/ -v
   ```

## Project Structure

```
font-project/
├── core/                    # Core modules (config, pipeline, exceptions)
├── modules/                 # Processing modules (1-7)
│   ├── 01_text_detection/
│   ├── 02_char_segmentation/
│   ├── ...
├── api/                     # REST API (FastAPI)
├── storage/                 # Data persistence
├── scripts/                 # Utility scripts
├── tests/                   # Test suite
│   ├── test_modules/       # Unit tests for modules
│   ├── test_pipeline.py    # Integration tests
│   └── test_api.py         # API tests
├── data/                    # Data (gitignored)
│   ├── uploads/
│   ├── fonts/
│   ├── previews/
│   └── cache/
└── docs/                    # Documentation
```

## Coding Standards

- **Formatting**: Black (line length 88)
- **Imports**: isort (alphabetical, grouped)
- **Type hints**: Use for all function signatures
- **Tests**: Every module needs corresponding test file
- **TDD**: Write tests before implementation (when possible)

## Adding a New Module

1. Create module directory under `modules/` with number prefix
2. Define abstract base class in `segmenter.py` or `detector.py` pattern
3. Implement concrete class(es)
4. Create `__init__.py` with factory function and registry
5. Create corresponding test file in `tests/test_modules/`
6. Update `pyproject.toml` if adding new dependencies

## Debugging

### Enable debug logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Or via environment:
```bash
DEBUG=True
```

### Check intermediate outputs

Pipeline components can be run independently:

```python
from modules.text_detection import create_detector
import cv2

img = cv2.imread('screenshot.png')
detector = create_detector()
regions = detector.detect(img)
print(regions)
```

## Performance Profiling

```bash
python -m cProfile -o profile.out script.py
snakeviz profile.out
```

## Release Process

1. Update version in `pyproject.toml`
2. Update CHANGELOG.md
3. Create release branch: `git checkout -b release/v1.1.0`
4. Update README if needed
5. Run full test suite
6. Build Docker image: `docker build -t font-api:1.1.0 .`
7. Push to registry
8. Create GitHub release
9. Merge to main branch

## Common Tasks

### Add a new detector implementation

1. Create `modules/01_text_detection/new_detector.py`
2. Implement `TextDetector` interface
3. Register in `__init__.py`:
   ```python
   DETECTORS = {
       "paddle": PaddleOCRDetector,
       "new": NewDetector,
   }
   ```
4. Update config to support selection
5. Add tests

### Modify pipeline flow

Edit `core/pipeline.py`. Pipeline is synchronous by default; for async operations, convert methods to `async def` and use `await`.

### Add new API endpoint

1. Create or modify route in `api/routes/`
2. Add request/response schemas in `api/models/schemas.py`
3. Include router in `api/main.py`
4. Add tests in `tests/test_api.py`

## Environment Variables

All configuration through environment or `.env` file:

- `OCR_ENGINE` - OCR backend (default: paddle)
- `GOOGLE_FONTS_API_KEY` - For glyph completion
- `POTRACE_TURD_SIZE` - Vectorization noise filter (default: 2)
- `FONTFORGE_PATH` - FontForge executable path
- `UPLOAD_DIR`, `OUTPUT_DIR`, `CACHE_DIR` - Storage paths
- `DEBUG` - Debug mode

See `core/config.py` for full list.
