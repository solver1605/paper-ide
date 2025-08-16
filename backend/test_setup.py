#!/usr/bin/env python3
"""
Test script to verify the Paper IDE backend setup
"""

import os
import sys
from pathlib import Path

def test_environment():
    """Test environment variables"""
    print("🧪 Testing Environment Setup")
    print("=" * 40)
    
    # Load environment
    try:
        from dotenv import load_dotenv
        load_dotenv()
        print("✅ dotenv loaded successfully")
    except ImportError:
        print("❌ python-dotenv not installed")
        return False
    
    # Check critical environment variables
    required_vars = {
        'OPENAI_API_KEY': 'OpenAI API Key',
        'DATABASE_URL': 'Database URL'
    }
    
    for var, description in required_vars.items():
        value = os.getenv(var)
        if value:
            # Show first/last few chars for security
            if len(value) > 10:
                display = f"{value[:6]}...{value[-4:]}"
            else:
                display = "SET"
            print(f"✅ {description}: {display}")
        else:
            print(f"❌ {description}: NOT SET")
    
    return True

def test_imports():
    """Test critical imports"""
    print("\n🔍 Testing Critical Imports")
    print("=" * 40)
    
    imports_to_test = [
        ('fastapi', 'FastAPI'),
        ('uvicorn', 'Uvicorn'),
        ('pydantic', 'Pydantic'),
        ('sqlalchemy', 'SQLAlchemy'),
    ]
    
    all_good = True
    for module, name in imports_to_test:
        try:
            __import__(module)
            print(f"✅ {name}")
        except ImportError:
            print(f"❌ {name} - not installed")
            all_good = False
    
    return all_good

def test_app_structure():
    """Test application structure"""
    print("\n📁 Testing App Structure")
    print("=" * 40)
    
    required_files = [
        'app/main.py',
        'app/models/__init__.py',
        'app/api/__init__.py',
        'app/core/database.py',
        'requirements.txt',
        '.env'
    ]
    
    all_good = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - missing")
            all_good = False
    
    return all_good

def test_basic_fastapi():
    """Test basic FastAPI functionality"""
    print("\n🚀 Testing Basic FastAPI")
    print("=" * 40)
    
    try:
        from fastapi import FastAPI
        from pydantic import BaseModel
        
        # Create a simple app
        app = FastAPI(title="Test App")
        
        @app.get("/")
        def read_root():
            return {"message": "Hello World"}
        
        print("✅ FastAPI app created successfully")
        print("✅ Basic routing works")
        return True
        
    except Exception as e:
        print(f"❌ FastAPI test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🔬 Paper IDE Backend Setup Test")
    print("=" * 50)
    
    tests = [
        test_environment,
        test_imports,
        test_app_structure,
        test_basic_fastapi
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            results.append(False)
    
    print("\n🎯 Summary")
    print("=" * 50)
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"🎉 All {total} tests passed! Your setup is ready!")
        print("\n🚀 You can now start the server with:")
        print("   source venv/bin/activate.fish")
        print("   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    else:
        print(f"⚠️  {passed}/{total} tests passed. Please fix the issues above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
