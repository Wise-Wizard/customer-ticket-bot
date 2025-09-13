#!/usr/bin/env python3
"""
Test script to validate core functionality of the Customer Support Copilot.
"""

import sys
import os
from datetime import datetime

def test_data_models():
    """Test data model functionality."""
    print("🧪 Testing data models...")
    try:
        from models.data_models import Ticket, ClassificationResult
        
        # Test ticket creation
        ticket = Ticket(
            id="TEST-001",
            subject="Test ticket",
            body="This is a test"
        )
        
        # Test classification result
        classification = ClassificationResult(
            topic_tags=["How-to"],
            sentiment="Curious",
            priority="P2 (Low)",
            confidence_scores={"topic": 0.8}
        )
        
        print("✅ Data models working correctly")
        return True
        
    except Exception as e:
        print(f"❌ Data models error: {e}")
        return False

def test_ticket_loading():
    """Test sample ticket loading."""
    print("🧪 Testing ticket loading...")
    try:
        from utils.data_processing import DataProcessor
        
        processor = DataProcessor()
        tickets = processor.load_sample_tickets("Sample tickets.json")
        
        if len(tickets) == 30:
            print(f"✅ Successfully loaded {len(tickets)} sample tickets")
            return True
        else:
            print(f"⚠️ Expected 30 tickets, got {len(tickets)}")
            return False
            
    except Exception as e:
        print(f"❌ Ticket loading error: {e}")
        return False

def test_classification_fallback():
    """Test classification fallback functionality."""
    print("🧪 Testing classification fallback...")
    try:
        from models.data_models import Ticket
        from services.classification import ClassificationService
        
        ticket = Ticket(
            id="TEST-URGENT",
            subject="URGENT: Production API down",
            body="Our production API is completely down and customers cannot access the system. This is blocking our entire business operation."
        )
        
        service = ClassificationService()
        result = service._fallback_classification(ticket)
        
        # Check that urgent keywords are detected
        if result.priority == "P0 (High)" and result.sentiment in ["Frustrated", "Angry"]:
            print("✅ Classification fallback working correctly")
            print(f"   Priority: {result.priority}, Sentiment: {result.sentiment}")
            return True
        else:
            print(f"⚠️ Classification fallback unexpected result: {result.priority}, {result.sentiment}")
            return False
            
    except Exception as e:
        print(f"❌ Classification fallback error: {e}")
        return False

def test_gemini_client():
    """Test Gemini client initialization."""
    print("🧪 Testing Gemini client...")
    try:
        from services.gemini_client import GeminiClient
        
        client = GeminiClient()
        model_name = client.model.model_name
        
        if "gemini" in model_name.lower():
            print(f"✅ Gemini client initialized successfully with model: {model_name}")
            return True
        else:
            print(f"⚠️ Unexpected model name: {model_name}")
            return False
            
    except Exception as e:
        print(f"❌ Gemini client error: {e}")
        return False

def test_config():
    """Test configuration."""
    print("🧪 Testing configuration...")
    try:
        from config import Config
        
        # Check that required constants are defined
        assert len(Config.TOPIC_TAGS) == 9, f"Expected 9 topic tags, got {len(Config.TOPIC_TAGS)}"
        assert len(Config.SENTIMENT_CATEGORIES) == 4, f"Expected 4 sentiments, got {len(Config.SENTIMENT_CATEGORIES)}"
        assert len(Config.PRIORITY_LEVELS) == 3, f"Expected 3 priorities, got {len(Config.PRIORITY_LEVELS)}"
        
        print("✅ Configuration validation passed")
        print(f"   Topics: {Config.TOPIC_TAGS}")
        print(f"   Sentiments: {Config.SENTIMENT_CATEGORIES}")
        print(f"   Priorities: {Config.PRIORITY_LEVELS}")
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Customer Support Copilot - Functionality Test")
    print("=" * 60)
    print(f"Test started at: {datetime.now()}")
    print()
    
    tests = [
        test_config,
        test_data_models,
        test_ticket_loading,
        test_gemini_client,
        test_classification_fallback,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
            failed += 1
        print()
    
    print("=" * 60)
    print(f"📊 Test Results: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("🎉 All tests passed! The application core functionality is working.")
        return 0
    else:
        print("⚠️ Some tests failed. Check the output above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())