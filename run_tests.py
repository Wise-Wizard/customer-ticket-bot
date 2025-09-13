"""
Test runner script for the Customer Support Copilot application.
"""

import pytest
import sys
import os

def run_tests():
    """Run all tests and display results."""
    print("🧪 Running Customer Support Copilot Tests...")
    print("=" * 50)
    
    # Add current directory to Python path
    sys.path.insert(0, os.getcwd())
    
    # Run tests with verbose output
    exit_code = pytest.main([
        "tests/",
        "-v",
        "--tb=short",
        "--color=yes"
    ])
    
    if exit_code == 0:
        print("\n✅ All tests passed!")
    else:
        print("\n❌ Some tests failed.")
    
    return exit_code

if __name__ == "__main__":
    exit_code = run_tests()
    sys.exit(exit_code)