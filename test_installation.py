#!/usr/bin/env python3
"""
Test script to verify Hepta installation and configuration
"""
import sys
import os

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    errors = []
    
    try:
        import asyncio
        print("  ✓ asyncio")
    except ImportError as e:
        errors.append(f"asyncio: {e}")
    
    try:
        import aiohttp
        print("  ✓ aiohttp")
    except ImportError as e:
        errors.append(f"aiohttp: {e}")
    
    try:
        from dotenv import load_dotenv
        print("  ✓ python-dotenv")
    except ImportError as e:
        errors.append(f"python-dotenv: {e}")
    
    try:
        import openpyxl
        print("  ✓ openpyxl")
    except ImportError as e:
        errors.append(f"openpyxl: {e}")
    
    try:
        import pandas
        print("  ✓ pandas")
    except ImportError as e:
        errors.append(f"pandas: {e}")
    
    if errors:
        print("
Errors found:")
        for error in errors:
            print(f"  ✗ {error}")
        print("
Please run: pip install -r requirements.txt")
        return False
    
    print("
All core imports successful!
")
    return True

def test_env_file():
    """Test that .env file exists and has API key."""
    print("Testing environment configuration...")
    
    if not os.path.exists('.env'):
        print("  ✗ .env file not found")
        print("    Please copy .env.example to .env and add your API key")
        return False
    
    print("  ✓ .env file exists")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('ALPHA_VANTAGE_KEY')
    if not api_key or api_key == 'your_alpha_vantage_api_key_here':
        print("  ✗ ALPHA_VANTAGE_KEY not configured")
        print("    Please add your API key to .env file")
        return False
    
    print("  ✓ ALPHA_VANTAGE_KEY configured")
    print("
Environment configuration successful!
")
    return True

def test_modules():
    """Test that our modules can be imported."""
    print("Testing Hepta modules...")
    errors = []
    
    try:
        from src.config import DCFConfig
        print("  ✓ src.config")
    except ImportError as e:
        errors.append(f"src.config: {e}")
    
    try:
        from src.collector import FinancialDataCollector
        print("  ✓ src.collector")
    except ImportError as e:
        errors.append(f"src.collector: {e}")
    
    try:
        from src.analysis.financial_analyzer import FinancialAnalyzer
        print("  ✓ src.analysis.financial_analyzer")
    except ImportError as e:
        errors.append(f"src.analysis.financial_analyzer: {e}")
    
    try:
        from src.analysis.dcf_calculator import DCFCalculator
        print("  ✓ src.analysis.dcf_calculator")
    except ImportError as e:
        errors.append(f"src.analysis.dcf_calculator: {e}")
    
    try:
        from src.exporters.excel_exporter import ExcelExporter
        print("  ✓ src.exporters.excel_exporter")
    except ImportError as e:
        errors.append(f"src.exporters.excel_exporter: {e}")
    
    if errors:
        print("
Errors found:")
        for error in errors:
            print(f"  ✗ {error}")
        return False
    
    print("
All Hepta modules loaded successfully!
")
    return True

def main():
    print("="*60)
    print("  Hepta DCF Analyzer - Installation Test")
    print("="*60)
    print()
    
    # Change to script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    all_passed = True
    
    # Run tests
    if not test_imports():
        all_passed = False
    
    if not test_env_file():
        all_passed = False
    
    if not test_modules():
        all_passed = False
    
    # Final result
    print("="*60)
    if all_passed:
        print("  ✓ ALL TESTS PASSED!")
        print("  Hepta is ready to use.")
        print()
        print("  Run your first analysis:")
        print("    python -m src.main AAPL")
    else:
        print("  ✗ SOME TESTS FAILED")
        print("  Please fix the issues above before using Hepta.")
    print("="*60)
    print()
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
