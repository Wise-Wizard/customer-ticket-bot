"""
Unit tests for utility functions.
"""

import pytest
import json
import tempfile
import os
from models.data_models import Ticket
from utils.data_processing import DataProcessor

class TestDataProcessor:
    """Test cases for the DataProcessor class."""
    
    def test_preprocess_text(self):
        """Test text preprocessing."""
        processor = DataProcessor()
        
        # Test whitespace normalization
        text = "  Multiple    spaces   here  "
        result = processor.preprocess_text(text)
        assert result == "Multiple spaces here"
        
        # Test empty text
        assert processor.preprocess_text("") == ""
        assert processor.preprocess_text(None) == ""
        
        # Test excessive punctuation
        text = "Help!!! This is urgent???"
        result = processor.preprocess_text(text)
        assert result == "Help! This is urgent?"
    
    def test_extract_urgency_indicators(self):
        """Test urgency indicator extraction."""
        processor = DataProcessor()
        
        # Test urgent text
        text = "This is URGENT! We need this ASAP for production."
        indicators = processor.extract_urgency_indicators(text)
        
        assert "urgent" in indicators
        assert "asap" in indicators
        assert "production" in indicators
        
        # Test non-urgent text
        text = "This is a general question about the product."
        indicators = processor.extract_urgency_indicators(text)
        assert len(indicators) == 0
    
    def test_extract_sentiment_indicators(self):
        """Test sentiment indicator extraction."""
        processor = DataProcessor()
        
        # Test frustrated sentiment
        text = "This is not working and I'm very frustrated!"
        indicators = processor.extract_sentiment_indicators(text)
        
        assert len(indicators['frustrated']) > 0
        assert len(indicators['angry']) == 0
        
        # Test curious sentiment
        text = "I'm wondering how this feature works. Curious to learn more."
        indicators = processor.extract_sentiment_indicators(text)
        
        assert len(indicators['curious']) > 0
        assert len(indicators['frustrated']) == 0
    
    def test_combine_ticket_text(self):
        """Test ticket text combination."""
        processor = DataProcessor()
        
        ticket = Ticket(
            id="TEST-001",
            subject="Test Subject",
            body="This is the ticket body content."
        )
        
        result = processor.combine_ticket_text(ticket)
        
        assert "Subject: Test Subject" in result
        assert "Body: This is the ticket body content." in result
    
    def test_load_sample_tickets(self):
        """Test loading sample tickets from file."""
        processor = DataProcessor()
        
        # Create test data
        test_tickets = [
            {
                "id": "TEST-001",
                "subject": "Test Ticket 1",
                "body": "Test body 1"
            },
            {
                "id": "TEST-002", 
                "subject": "Test Ticket 2",
                "body": "Test body 2"
            }
        ]
        
        # Write to temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(test_tickets, f)
            temp_file = f.name
        
        try:
            # Test loading
            tickets = processor.load_sample_tickets(temp_file)
            
            assert len(tickets) == 2
            assert tickets[0].id == "TEST-001"
            assert tickets[0].subject == "Test Ticket 1"
            assert tickets[1].id == "TEST-002"
            assert tickets[1].subject == "Test Ticket 2"
        
        finally:
            # Clean up
            os.unlink(temp_file)
    
    def test_load_sample_tickets_file_not_found(self):
        """Test handling of missing file."""
        processor = DataProcessor()
        
        with pytest.raises(FileNotFoundError):
            processor.load_sample_tickets("non_existent_file.json")
    
    def test_load_sample_tickets_invalid_json(self):
        """Test handling of invalid JSON."""
        processor = DataProcessor()
        
        # Create invalid JSON file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("{ invalid json }")
            temp_file = f.name
        
        try:
            with pytest.raises(ValueError):
                processor.load_sample_tickets(temp_file)
        finally:
            os.unlink(temp_file)