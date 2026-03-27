# Troubleshooting

## Common Issues

### FontForge not found

**Symptom**: `./scripts/check_dependencies.sh` reports "FontForge not found"

**Solution**:

- **Ubuntu/Debian**:
  ```bash
  sudo apt-get install fontforge
  ```

- **macOS**:
  ```bash
  brew install fontforge
  ```

- **Windows**:
  Download installer from https://fontforge.org/ and add to PATH

### potrace not found

**Symptom**: `check_dependencies.sh` reports "potrace not found"

**Solution**:

- **Ubuntu/Debian**:
  ```bash
  sudo apt-get install potrace libpotrace-dev
  ```

- **macOS**:
  ```bash
  brew install potrace
  ```

### PaddleOCR import fails

**Symptom**: `ModuleNotFoundError: No module named 'paddleocr'`

**Solution**:
```bash
# For GPU (CUDA)
pip install paddleocr paddlepaddle-gpu

# For CPU-only
pip install paddleocr paddlepaddle
```

Note: PaddlePaddle is large (~1GB). Ensure sufficient disk space.

### SSL certificate errors when pip installing

**Symptom**: `SSLCertVerificationError` or certificate verify failed

**Solution** (macOS):
```bash
# Install certifi certificates
/Applications/Python\ 3.10/Install\ Certificates.command
```

Or use trusted certificate bundle:
```bash
pip install --trusted-host pypi.org -r requirements.txt
```

### FontForge Python module missing

**Symptom**: `ImportError: No module named 'fontforge'`

**Solution**: The fontforge Python bindings are separate from the CLI tool.

- **Ubuntu/Debian**:
  ```bash
  sudo apt-get install python3-fontforge
  ```

- **macOS**:
  FontForge from Homebrew includes Python bindings. Ensure you're using system Python, not pyenv Python (incompatible).

- **Alternative**: Use Docker (includes all dependencies)

### PoC fails: "Potrace failed"

**Possible causes**:
- potrace not installed or not in PATH
- Input image not in PBM format
- Permission denied

Check:
```bash
which potrace
potrace --version
```

### PoC fails: "FontForge failed"

**Check**:
```bash
fontforge --version
fontforge -c 'print("test")'  # Test Python script execution
```

On macOS, may need to grant permissions for FontForge in System Preferences > Security & Privacy.

### Character segmentation produces wrong splits

**Symptom**: Characters are merged or over-split.

**Causes**:
- Text spacing is uneven
- Characters are touching/overlapping
- Low contrast image

**Solutions**:
- Try different segmenter: use `ContourSegmenter` instead of `AutoSegmenter`
- Adjust `gap_threshold` in `ProjectionSegmenter`
- Preprocess image: increase contrast, apply morphological operations

### OCR returns wrong characters

**Common issues**:
- Small font size (< 20px) → OCR less accurate
- Fancy/decorative fonts → harder to recognize
- Blurry or low-resolution images

**Solutions**:
- Use higher resolution screenshot
- Manually correct OCR results (implement manual correction UI)
- Try different OCR engine (EasyOCR, Tesseract)

### Generated font missing glyphs

**Symptom**: Font lacks expected characters.

**Causes**:
- Characters not detected/recognized
- Glyph completion failed (no Google Fonts API key)
- Glyphs filtered out during validation

**Solutions**:
1. Check logs for which characters were recognized
2. If `auto_complete=false`, ensure all characters are visible in screenshot
3. Set `GOOGLE_FONTS_API_KEY` for glyph completion
4. Verify character encoding is correct

### Docker build fails: apt-get install fontforge

**Cause**: Base image doesn't have FontForge package.

**Solution**: The provided DOCKERFILE uses `python:3.10-slim` and installs fontforge from apt. If your platform doesn't have fontforge in apt, modify DOCKERFILE to:

```dockerfile
# For macOS-based image or other distros, may need to compile from source
RUN apt-get update && apt-get install -y \
    wget \
    build-essential \
    && wget https://github.com/fontforge/fontforge/releases/download/20230101/fontforge-20230101.tar.gz \
    && tar -xzf fontforge-*.tar.gz \
    && cd fontforge-* \
    && ./configure && make && make install \
    && cd .. && rm -rf fontforge-*
```

### Memory error when building large font

**Symptom**: FontForge runs out of memory.

**Solution**:
- Increase system memory (swap if needed)
- Process in smaller batches (modify FontForgeBuilder)
- Use 64-bit Python and OS

### API returns 413 Request Entity Too Large

**Cause**: Uploaded image exceeds limit.

**Solution**: Configure FastAPI's `max_upload_size` or use nginx reverse proxy with increased `client_max_body_size`.

### Tests skip due to missing dependencies

**Normal**: Some tests require optional dependencies (PaddleOCR, fontforge, potrace). If not installed, tests will be skipped.

To run all tests, ensure all dependencies installed.

### Unicode characters appear as ? in font

**Cause**: Missing glyph or incorrect Unicode mapping.

**Debug**:
```bash
# Check font contains glyphs
ttx -t cmap output/font.otf | grep -A2 "char"
```

**Fix**: Verify that:
1. Character is correctly recognized (check OCR output)
2. Font builder assigns correct Unicode value
3. Character is included in the final glyph set

## Getting Help

1. Check this troubleshooting guide
2. Review logs (enable DEBUG=True)
3. Check GitHub Issues
4. Create a new issue with:
   - OS and version
   - Python version
   - Steps to reproduce
   - Error messages and logs
   - Screenshots if applicable

## Performance Tips

- Use SSD for data directories
- Increase `POTRACE_TURD_SIZE` to speed up vectorization (may lose detail)
- Cache results (already implemented in pipeline)
- For batch processing, consider running multiple worker containers
