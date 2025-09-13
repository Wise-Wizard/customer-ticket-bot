#!/usr/bin/env python3
"""
Startup script for the Customer Support Copilot application.
"""

import os
import sys
import subprocess
from pathlib import Path

def check_environment():
    """Check if environment is properly set up."""
    print("🔍 Checking environment setup...")
    
    # Check if .env file exists
    if not Path(".env").exists():
        print("⚠️  .env file not found!")
        print("   Please copy .env.example to .env and add your GEMINI_API_KEY")
        return False
    
    # Check if API key is set
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        print("⚠️  GEMINI_API_KEY not set in .env file!")
        print("   Please add your Google Gemini API key to the .env file")
        return False
    
    print("✅ Environment setup looks good!")
    return True

def run_functionality_test():
    """Run the functionality test."""
    print("\n🧪 Running functionality tests...")
    try:
        result = subprocess.run([sys.executable, "test_functionality.py"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ All functionality tests passed!")
            return True
        else:
            print("❌ Some functionality tests failed:")
            print(result.stdout)
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return False

def start_streamlit():
    """Start the Streamlit application."""
    print("\n🚀 Starting Customer Support Copilot...")
    print("   The application will open in your browser.")
    print("   Use Ctrl+C to stop the application.")
    print("")
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.headless", "false",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")

def main():
    """Main startup function."""
    print("🤖 Customer Support Copilot - Startup")
    print("=" * 50)
    
    # Check environment
    if not check_environment():
        print("\n❌ Environment check failed. Please fix the issues above and try again.")
        return 1
    
    # Run functionality test
    if not run_functionality_test():
        print("\n⚠️  Functionality tests failed, but you can still try to run the app.")
        response = input("Continue anyway? (y/N): ")
        if response.lower() != 'y':
            return 1
    
    # Start the application
    start_streamlit()
    return 0

if __name__ == "__main__":
    sys.exit(main())