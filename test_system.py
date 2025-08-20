#!/usr/bin/env python3
"""
Test script to verify AML System components are working correctly
"""

import sys
import importlib

def test_imports():
    """Test that all required packages can be imported"""
    print("🔍 Testing package imports...")
    
    packages = [
        'streamlit',
        'pandas', 
        'numpy',
        'sklearn',
        'plotly',
        'matplotlib',
        'seaborn',
        'fpdf',
        'xlsxwriter',
        'PIL',
        'datetime',
        'json'
    ]
    
    failed_imports = []
    
    for package in packages:
        try:
            if package == 'sklearn':
                importlib.import_module('sklearn')
            elif package == 'PIL':
                importlib.import_module('PIL')
            else:
                importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError as e:
            print(f"❌ {package}: {e}")
            failed_imports.append(package)
    
    if failed_imports:
        print(f"\n❌ Failed to import: {', '.join(failed_imports)}")
        return False
    else:
        print("\n✅ All packages imported successfully!")
        return True

def test_aml_system():
    """Test the AML system components"""
    print("\n🔍 Testing AML System components...")
    
    try:
        # Test AML system import
        from enhanced_aml_system import AMLSystem
        print("✅ Enhanced AML System imported successfully")
        
        # Test AML system initialization
        aml_system = AMLSystem()
        print("✅ AML System initialized successfully")
        
        # Test configuration loading
        print(f"✅ Risk thresholds loaded: {aml_system.risk_thresholds}")
        
        return True
        
    except Exception as e:
        print(f"❌ AML System test failed: {e}")
        return False

def test_reporting_system():
    """Test the reporting system"""
    print("\n🔍 Testing Reporting System...")
    
    try:
        from reporting import AMLReporting
        print("✅ Reporting system imported successfully")
        
        # Test reporting system initialization
        reporting_system = AMLReporting()
        print("✅ Reporting system initialized successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Reporting system test failed: {e}")
        return False

def test_data_files():
    """Test that required data files exist"""
    print("\n🔍 Testing data files...")
    
    import os
    
    required_files = [
        'aml.csv',
        'aml_config.json',
        'requirements.txt',
        'enhanced_aml_system.py',
        'app.py',
        'reporting.py'
    ]
    
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - Missing")
            missing_files.append(file)
    
    if missing_files:
        print(f"\n❌ Missing files: {', '.join(missing_files)}")
        return False
    else:
        print("\n✅ All required files present!")
        return True

def main():
    """Run all tests"""
    print("🕵️ AML System Component Test")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_aml_system,
        test_reporting_system,
        test_data_files
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} failed with error: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The AML system is ready to use.")
        print("\n🚀 To start the system, run:")
        print("   streamlit run enhanced_aml_system.py")
        print("   or")
        print("   python run_aml_system.py")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    main()
