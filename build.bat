@echo off
REM Build script for Briosh PL Calculator (Windows)

echo 🔨 Building Briosh PL Calculator...

echo 📦 Installing dependencies...
pip install pyinstaller pyqt6 openpyxl openai

echo 🏗️ Running PyInstaller...
pyinstaller briosh.spec --clean

echo ✅ Build complete!
echo 📁 Output: dist\Briosh.exe
