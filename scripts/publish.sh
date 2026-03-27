#!/bin/bash
# Publish script for yw-github-trending-mcp
# This script automates the PyPI publishing process

set -e

echo "🚀 Publishing yw-github-trending-mcp to PyPI"
echo "=========================================="

# Check if we're in the right directory
if [ ! -f "pyproject.toml" ]; then
    echo "❌ Error: pyproject.toml not found. Run this script from the project root."
    exit 1
fi

# Check if dist/ exists
if [ ! -d "dist" ]; then
    echo "❌ Error: dist/ directory not found. Run 'python -m build' first."
    exit 1
fi

# Check if ~/.pypirc exists
if [ ! -f ~/.pypirc ]; then
    echo "⚠️  Warning: ~/.pypirc not found."
    echo ""
    echo "Please create it with your PyPI token:"
    echo ""
    echo "cat > ~/.pypirc << 'EOF'"
    echo "[pypi]"
    echo "username = __token__"
    echo "password = pypi-YOUR_TOKEN_HERE"
    echo "EOF"
    echo "chmod 600 ~/.pypirc"
    echo ""
    exit 1
fi

# Run tests first
echo ""
echo "1️⃣  Running tests..."
pytest -v --tb=short || {
    echo "❌ Tests failed! Aborting publish."
    exit 1
}

echo ""
echo "✅ All tests passed!"

# Check package
echo ""
echo "2️⃣  Checking package..."
twine check dist/* || {
    echo "❌ Package check failed! Aborting publish."
    exit 1
}

echo ""
echo "✅ Package check passed!"

# Confirm with user
echo ""
echo "3️⃣  Ready to publish to PyPI"
echo ""
echo "📦 Package: yw-github-trending-mcp v1.0.0"
echo "🔗 Repository: https://github.com/snyangwei2/yw-github-trending-mcp"
echo ""
read -p "Continue with upload? (y/N) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Upload cancelled."
    exit 1
fi

# Upload to PyPI
echo ""
echo "4️⃣  Uploading to PyPI..."
twine upload dist/* || {
    echo "❌ Upload failed!"
    exit 1
}

echo ""
echo "=========================================="
echo "✅ Successfully published to PyPI!"
echo ""
echo "Verify at: https://pypi.org/project/yw-github-trending-mcp/"
echo ""
echo "Install with: pip install yw-github-trending-mcp"
echo ""
echo "Next steps:"
echo "  1. Wait a few minutes for PyPI to update"
echo "  2. Test: pip install yw-github-trending-mcp"
echo "  3. Register on Smithery: https://smithery.ai/submit"
echo ""
