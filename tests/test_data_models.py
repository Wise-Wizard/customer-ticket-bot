"""
Unit tests for data models.
"""

import pytest
from datetime import datetime
from models.data_models import (
    Ticket, ClassificationResult, RAGResponse, 
    Document, Chunk, ProcessedTicket
)

class TestTicket:
    """Test cases for the Ticket model."""
    
    def test_ticket_creation(self):
        """Test basic ticket creation."""
        ticket = Ticket(
            id="TEST-001",
            subject="Test Subject",
            body="Test body content"
        )
        
        assert ticket.id == "TEST-001"
        assert ticket.subject == "Test Subject"
        assert ticket.body == "Test body content"
        assert ticket.timestamp is None
    
    def test_ticket_with_timestamp(self):
        """Test ticket creation with timestamp."""
        now = datetime.now()
        ticket = Ticket(
            id="TEST-002",
            subject="Test",
            body="Test",
            timestamp=now
        )
        
        assert ticket.timestamp == now
    
    def test_ticket_from_dict(self):
        """Test creating ticket from dictionary."""
        data = {
            "id": "TEST-003",
            "subject": "Dict Test",
            "body": "Test from dict"
        }
        
        ticket = Ticket.from_dict(data)
        
        assert ticket.id == "TEST-003"
        assert ticket.subject == "Dict Test"
        assert ticket.body == "Test from dict"
    
    def test_ticket_to_dict(self):
        """Test converting ticket to dictionary."""
        ticket = Ticket(
            id="TEST-004",
            subject="To Dict Test",
            body="Convert to dict"
        )
        
        result = ticket.to_dict()
        
        assert result["id"] == "TEST-004"
        assert result["subject"] == "To Dict Test"
        assert result["body"] == "Convert to dict"

class TestClassificationResult:
    """Test cases for the ClassificationResult model."""
    
    def test_classification_creation(self):
        """Test basic classification result creation."""
        result = ClassificationResult(
            topic_tags=["How-to", "Product"],
            sentiment="Curious",
            priority="P1 (Medium)",
            confidence_scores={"topic": 0.85, "sentiment": 0.78}
        )
        
        assert result.topic_tags == ["How-to", "Product"]
        assert result.sentiment == "Curious"
        assert result.priority == "P1 (Medium)"
        assert result.confidence_scores["topic"] == 0.85
    
    def test_classification_from_dict(self):
        """Test creating classification from dictionary."""
        data = {
            "topic_tags": ["API/SDK"],
            "sentiment": "Frustrated",
            "priority": "P0 (High)",
            "confidence_scores": {"topic": 0.92}
        }
        
        result = ClassificationResult.from_dict(data)
        
        assert result.topic_tags == ["API/SDK"]
        assert result.sentiment == "Frustrated"
        assert result.priority == "P0 (High)"

class TestRAGResponse:
    """Test cases for the RAGResponse model."""
    
    def test_rag_response_creation(self):
        """Test basic RAG response creation."""
        response = RAGResponse(
            answer="This is a test answer",
            sources=["https://docs.atlan.com/test"],
            confidence=0.87,
            retrieved_chunks=["Test chunk 1", "Test chunk 2"],
            query="Test query"
        )
        
        assert response.answer == "This is a test answer"
        assert response.sources == ["https://docs.atlan.com/test"]
        assert response.confidence == 0.87
        assert len(response.retrieved_chunks) == 2

class TestDocument:
    """Test cases for the Document model."""
    
    def test_document_creation(self):
        """Test basic document creation."""
        doc = Document(
            content="Test document content",
            url="https://docs.atlan.com/test-doc",
            title="Test Document",
            section="Testing",
            metadata={"source": "test"}
        )
        
        assert doc.content == "Test document content"
        assert doc.url == "https://docs.atlan.com/test-doc"
        assert doc.title == "Test Document"
        assert doc.metadata["source"] == "test"

class TestProcessedTicket:
    """Test cases for the ProcessedTicket model."""
    
    def test_processed_ticket_creation(self):
        """Test creating a processed ticket."""
        ticket = Ticket(
            id="TEST-100",
            subject="Test Processed",
            body="Test content"
        )
        
        classification = ClassificationResult(
            topic_tags=["Product"],
            sentiment="Neutral",
            priority="P2 (Low)",
            confidence_scores={"topic": 0.80}
        )
        
        processed = ProcessedTicket(
            ticket=ticket,
            classification=classification,
            processing_time=1.5
        )
        
        assert processed.ticket.id == "TEST-100"
        assert processed.classification.sentiment == "Neutral"
        assert processed.processing_time == 1.5
        assert processed.rag_response is None