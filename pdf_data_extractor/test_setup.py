#!/usr/bin/env python3
"""
Test script to verify the PDF Data Extractor setup.
Run this script to check if all dependencies and configurations are working correctly.
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported."""
    print("🔍 Testing imports...")
    
    try:
        import streamlit
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        import langgraph
        print("✅ LangGraph imported successfully")
    except ImportError as e:
        print(f"❌ LangGraph import failed: {e}")
        return False
    
    try:
        import langchain
        print("✅ LangChain imported successfully")
    except ImportError as e:
        print(f"❌ LangChain import failed: {e}")
        return False
    
    try:
        import langchain_openai
        print("✅ LangChain OpenAI imported successfully")
    except ImportError as e:
        print(f"❌ LangChain OpenAI import failed: {e}")
        return False
    
    try:
        import langchain_core
        print("✅ LangChain Core imported successfully")
    except ImportError as e:
        print(f"❌ LangChain Core import failed: {e}")
        return False
    
    try:
        import PyPDF2
        print("✅ PyPDF2 imported successfully")
    except ImportError as e:
        print(f"❌ PyPDF2 import failed: {e}")
        return False
    
    try:
        import plotly
        print("✅ Plotly imported successfully")
    except ImportError as e:
        print(f"❌ Plotly import failed: {e}")
        return False
    
    try:
        import pandas
        print("✅ Pandas imported successfully")
    except ImportError as e:
        print(f"❌ Pandas import failed: {e}")
        return False
    
    return True

def test_config():
    """Test configuration loading."""
    print("\n🔧 Testing configuration...")
    
    try:
        from config import settings
        print("✅ Configuration loaded successfully")
        print(f"   - Azure OpenAI Endpoint: {settings.AZURE_OPENAI_ENDPOINT}")
        print(f"   - Model: {settings.AZURE_OPENAI_DEPLOYMENT_NAME}")
        print(f"   - Max File Size: {settings.MAX_FILE_SIZE_MB}MB")
        return True
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_modules():
    """Test if our custom modules can be imported."""
    print("\n📦 Testing custom modules...")
    
    try:
        from core_process.pdf_processor import PDFProcessor
        print("✅ PDFProcessor imported successfully")
    except Exception as e:
        print(f"❌ PDFProcessor import failed: {e}")
        return False
    
    try:
        from core_process.llm_agent import PDFAnalysisAgent
        print("✅ PDFAnalysisAgent imported successfully")
    except Exception as e:
        print(f"❌ PDFAnalysisAgent import failed: {e}")
        return False
    
    return True

def test_directories():
    """Test if required directories exist or can be created."""
    print("\n📁 Testing directories...")
    
    directories = ['uploads', 'temp']
    
    for directory in directories:
        dir_path = Path(directory)
        if dir_path.exists():
            print(f"✅ Directory '{directory}' exists")
        else:
            try:
                dir_path.mkdir(exist_ok=True)
                print(f"✅ Directory '{directory}' created successfully")
            except Exception as e:
                print(f"❌ Failed to create directory '{directory}': {e}")
                return False
    
    return True

def test_azure_connection():
    """Test Azure OpenAI connection (basic test)."""
    print("\n☁️ Testing Azure OpenAI connection...")
    
    try:
        from langchain_openai import AzureChatOpenAI
        from config import settings
        
        # Create a simple test
        llm = AzureChatOpenAI(
            deployment_name=settings.AZURE_OPENAI_DEPLOYMENT_NAME,
            openai_api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_API_KEY,
            temperature=settings.AZURE_OPENAI_TEMPERATURE,
            max_tokens=100
        )
        
        # Test with a simple prompt
        response = llm.invoke("Hello, this is a test message. Please respond with 'Test successful' if you can see this.")
        print("✅ Azure OpenAI connection test successful")
        print(f"   Response: {response.content[:100]}...")
        return True
        
    except Exception as e:
        print(f"❌ Azure OpenAI connection test failed: {e}")
        print("   This might be due to:")
        print("   - Invalid API key")
        print("   - Network connectivity issues")
        print("   - Azure OpenAI service issues")
        return False

def main():
    """Run all tests."""
    print("🚀 PDF Data Extractor - Setup Test")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Configuration", test_config),
        ("Custom Modules", test_modules),
        ("Directories", test_directories),
        ("Azure OpenAI Connection", test_azure_connection)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:25} {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your setup is ready to run.")
        print("You can now run: streamlit run main.py")
    else:
        print("\n⚠️ Some tests failed. Please check the errors above.")
        print("Make sure to:")
        print("1. Install all dependencies: pip install -r requirements.txt")
        print("2. Set up Azure OpenAI environment variables")
        print("3. Check your internet connection")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 