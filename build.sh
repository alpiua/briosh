#!/bin/bash
# Build script for Briosh PL Calculator
# Run this script on the target platform

set -e

echo "🔨 Building Briosh PL Calculator..."

# Install dependencies
echo "📦 Installing dependencies..."
pip install pyinstaller pyqt6 openpyxl openai

# Build
echo "🏗️ Running PyInstaller..."
pyinstaller briosh.spec --clean

echo "✅ Build complete!"
echo "📁 Output: dist/"

# Platform-specific message
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "🍎 macOS: dist/Briosh.app"
elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    echo "🪟 Windows: dist/Briosh.exe"
else
    echo "🐧 Linux: dist/Briosh"
fi
