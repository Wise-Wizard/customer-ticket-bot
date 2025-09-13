"""
Integration tests for the Customer Support Copilot.
"""

import pytest
from unittest.mock import Mock, patch
import os

from models.data_models import Ticket, ClassificationResult
from services.classification import ClassificationService
from services.ticket_processor import TicketProcessor
from utils.data_processing import DataProcessor

class TestClassificationIntegration:
    """Integration tests for ticket classification."""
    
    @pytest.fixture
    def mock_gemini_client(self):
        """Create a mock Gemini client."""
        mock_client = Mock()
        mock_client.generate_text_sync.return_value = '''
        {
            "topic_tags": ["How-to"],
            "sentiment": "Curious",
            "priority": "P2 (Low)",
            "confidence_scores": {
                "topic": 0.85,
                "sentiment": 0.75,
                "priority": 0.80
            },
            "reasoning": "Customer is asking for guidance on setup"
        }
        '''
        return mock_client
    
    def test_classification_service_with_mock(self, mock_gemini_client):
        """Test classification service with mocked API."""
        service = ClassificationService(mock_gemini_client)
        
        ticket = Ticket(
            id="TEST-001",
            subject="How to connect Snowflake",
            body="I need help setting up Snowflake connection"
        )
        
        result = service.classify_ticket(ticket)
        
        assert result is not None
        assert "How-to" in result.topic_tags
        assert result.sentiment == "Curious"
        assert result.priority == "P2 (Low)"
    
    def test_fallback_classification(self):
        """Test fallback classification when API fails."""
        # Mock client that always fails
        mock_client = Mock()
        mock_client.generate_text_sync.return_value = None
        
        service = ClassificationService(mock_client)
        
        ticket = Ticket(
            id="TEST-002",
            subject="Urgent API issue",
            body="The API is not working and we need this fixed ASAP"
        )
        
        result = service.classify_ticket(ticket)
        
        assert result is not None
        # Should detect urgency in fallback
        assert result.priority == "P0 (High)"
        # Should detect frustration
        assert result.sentiment == "Frustrated"

class TestTicketProcessorIntegration:
    """Integration tests for ticket processor."""
    
    @pytest.fixture
    def mock_services(self):
        """Create mock services for testing."""
        mock_classification = Mock()
        mock_classification.classify_ticket.return_value = ClassificationResult(
            topic_tags=["Product"],
            sentiment="Neutral",
            priority="P1 (Medium)",
            confidence_scores={"topic": 0.8}
        )
        
        mock_rag = Mock()
        mock_rag.generate_response.return_value = None  # No RAG for Product topic
        
        return mock_classification, mock_rag
    
    def test_single_ticket_processing(self, mock_services):
        """Test processing a single ticket."""
        mock_classification, mock_rag = mock_services
        
        processor = TicketProcessor()
        processor.classification_service = mock_classification
        processor.rag_service = mock_rag
        
        ticket_text = "Subject: Test Question\n\nWhat features does Atlan have?"
        
        result = processor.process_single_ticket(ticket_text, "TEST-001")
        
        assert result is not None
        assert result.ticket.id == "TEST-001"
        assert result.classification.topic_tags == ["Product"]
        assert result.rag_response is None  # Product topic doesn't use RAG in this test

class TestEndToEndWorkflow:
    """End-to-end workflow tests."""
    
    def test_sample_ticket_structure(self):
        """Test that sample tickets file has correct structure."""
        processor = DataProcessor()
        
        # This test uses the actual sample file
        if os.path.exists("Sample tickets.json"):
            tickets = processor.load_sample_tickets("Sample tickets.json")
            
            assert len(tickets) > 0
            
            # Check first ticket structure
            ticket = tickets[0]
            assert hasattr(ticket, 'id')
            assert hasattr(ticket, 'subject')
            assert hasattr(ticket, 'body')
            assert ticket.id is not None
            assert ticket.subject is not None
            assert ticket.body is not None
    
    @patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'})
    def test_config_validation(self):
        """Test configuration validation."""
        from config import Config
        
        # Should not raise an exception with test key
        assert Config.validate_config() == True
        assert Config.GEMINI_API_KEY == 'test_key'