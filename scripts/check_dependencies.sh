#!/bin/bash
set -e

echo "Checking system dependencies..."

# Check FontForge
if command -v fontforge &> /dev/null; then
    echo "✓ FontForge found: $(fontforge --version | head -n1)"
else
    echo "✗ FontForge not found. Install with:"
    echo "  Ubuntu: sudo apt-get install fontforge"
    echo "  macOS: brew install fontforge"
    exit 1
fi

# Check potrace
if command -v potrace &> /dev/null; then
    echo "✓ potrace found: $(potrace --version | head -n1)"
else
    echo "✗ potrace not found. Install with:"
    echo "  Ubuntu: sudo apt-get install potrace"
    echo "  macOS: brew install potrace"
    exit 1
fi

# Check Python
python3 --version || { echo "✗ Python 3.10+ required"; exit 1; }
echo "✓ Python found: $(python3 --version)"

# Check if fontforge Python module works
python3 -c "import fontforge" 2>/dev/null && echo "✓ FontForge Python module available" || {
    echo "✗ FontForge Python module not found"
    echo "  Make sure fontforge is installed with Python bindings"
    exit 1
}

echo "All dependencies satisfied!"
