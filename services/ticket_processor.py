"""
Ticket processing orchestration service for the Customer Support Copilot.
"""

import time
from typing import List, Dict, Optional
import streamlit as st

from models.data_models import Ticket, ProcessedTicket, ClassificationResult, RAGResponse
from services.classification import ClassificationService
from services.rag import RAGService
from utils.data_processing import DataProcessor
from utils.logging_config import get_logger
from config import Config

logger = get_logger(__name__)

class TicketProcessor:
    """Main orchestration service for processing customer support tickets."""
    
    def __init__(self):
        """Initialize the ticket processor."""
        self.data_processor = DataProcessor()
        self.classification_service = ClassificationService()
        self.rag_service = RAGService()
        
        # Cache for processed tickets
        self._processed_tickets_cache: Dict[str, ProcessedTicket] = {}
        self._cache_timestamp = 0
        
        logger.info("Ticket processor initialized")
    
    @st.cache_data(ttl=3600)  # Cache for 1 hour
    def load_sample_tickets(_self) -> List[Ticket]:
        """
        Load sample tickets from JSON file (cached).
        
        Returns:
            List of sample tickets
        """
        try:
            tickets = _self.data_processor.load_sample_tickets(Config.SAMPLE_TICKETS_PATH)
            logger.info(f"Loaded {len(tickets)} sample tickets")
            return tickets
        except Exception as e:
            logger.error(f"Failed to load sample tickets: {e}")
            return []
    
    @st.cache_data(ttl=3600)  # Cache for 1 hour
    def process_tickets_bulk(_self) -> List[ProcessedTicket]:
        """
        Process all sample tickets in bulk (cached).
        
        Returns:
            List of processed tickets
        """
        try:
            logger.info("Starting bulk ticket processing")
            start_time = time.time()
            
            # Load tickets
            tickets = _self.load_sample_tickets()
            if not tickets:
                logger.error("No tickets to process")
                return []
            
            # Show progress in Streamlit
            progress_container = st.container()
            with progress_container:
                st.info(f"Processing {len(tickets)} tickets...")
                progress_bar = st.progress(0)
                status_text = st.empty()
            
            processed_tickets = []
            
            # Process each ticket
            for i, ticket in enumerate(tickets):
                ticket_start_time = time.time()
                
                # Update progress
                progress = (i + 1) / len(tickets)
                progress_bar.progress(progress)
                status_text.text(f"Processing ticket {i + 1}/{len(tickets)}: {ticket.id}")
                
                try:
                    # Classify ticket
                    classification = _self.classification_service.classify_ticket(ticket)
                    if not classification:
                        logger.warning(f"Failed to classify ticket {ticket.id}")
                        continue
                    
                    # Generate RAG response if topic requires it
                    rag_response = None
                    if _self._should_generate_rag_response(classification.topic_tags):
                        query = _self.data_processor.combine_ticket_text(ticket)
                        primary_topic = classification.topic_tags[0] if classification.topic_tags else "Product"
                        rag_response = _self.rag_service.generate_response(query, primary_topic)
                    
                    # Create processed ticket
                    processing_time = time.time() - ticket_start_time
                    processed_ticket = ProcessedTicket(
                        ticket=ticket,
                        classification=classification,
                        rag_response=rag_response,
                        processing_time=processing_time
                    )
                    
                    processed_tickets.append(processed_ticket)
                    logger.debug(f"Processed ticket {ticket.id} in {processing_time:.2f}s")
                    
                except Exception as e:
                    logger.error(f"Error processing ticket {ticket.id}: {e}")
                    continue
            
            # Clean up progress display
            progress_bar.empty()
            status_text.empty()
            
            total_time = time.time() - start_time
            logger.info(f"Bulk processing completed: {len(processed_tickets)}/{len(tickets)} tickets in {total_time:.2f}s")
            
            with progress_container:
                st.success(f"✅ Processed {len(processed_tickets)} tickets successfully!")
            
            return processed_tickets
            
        except Exception as e:
            logger.error(f"Error in bulk ticket processing: {e}")
            return []
    
    def process_single_ticket(self, ticket_text: str, ticket_id: str = None) -> Optional[ProcessedTicket]:
        """
        Process a single ticket in real-time.
        
        Args:
            ticket_text: Ticket content (subject + body)
            ticket_id: Optional ticket ID
            
        Returns:
            Processed ticket or None if failed
        """
        try:
            start_time = time.time()
            
            if not ticket_text.strip():
                logger.warning("Empty ticket text provided")
                return None
            
            # Create ticket object
            if not ticket_id:
                ticket_id = f"INTERACTIVE-{int(time.time())}"
            
            # Split into subject and body if possible
            lines = ticket_text.strip().split('\n', 1)
            subject = lines[0].strip()
            body = lines[1].strip() if len(lines) > 1 else ""
            
            ticket = Ticket(
                id=ticket_id,
                subject=subject,
                body=body
            )
            
            # Classify ticket
            logger.debug(f"Classifying interactive ticket {ticket_id}")
            classification = self.classification_service.classify_ticket(ticket)
            if not classification:
                logger.error(f"Failed to classify ticket {ticket_id}")
                return None
            
            # Generate RAG response if needed
            rag_response = None
            if self._should_generate_rag_response(classification.topic_tags):
                logger.debug(f"Generating RAG response for ticket {ticket_id}")
                primary_topic = classification.topic_tags[0] if classification.topic_tags else "Product"
                rag_response = self.rag_service.generate_response(ticket_text, primary_topic)
            
            # Create processed ticket
            processing_time = time.time() - start_time
            processed_ticket = ProcessedTicket(
                ticket=ticket,
                classification=classification,
                rag_response=rag_response,
                processing_time=processing_time
            )
            
            logger.info(f"Processed interactive ticket {ticket_id} in {processing_time:.2f}s")
            return processed_ticket
            
        except Exception as e:
            logger.error(f"Error processing single ticket: {e}")
            return None
    
    def generate_response_for_ticket(self, processed_ticket: ProcessedTicket) -> str:
        """
        Generate the final response for a processed ticket.
        
        Args:
            processed_ticket: Processed ticket with classification
            
        Returns:
            Final response text
        """
        try:
            classification = processed_ticket.classification
            
            # If we have a RAG response, use it
            if processed_ticket.rag_response:
                return processed_ticket.rag_response.answer
            
            # Otherwise, generate routing message
            primary_topic = classification.topic_tags[0] if classification.topic_tags else "General"
            
            if self._should_generate_rag_response([primary_topic]):
                # This should have generated a RAG response but didn't - fallback
                fallback_rag = self.rag_service._fallback_response(
                    processed_ticket.ticket.subject + " " + processed_ticket.ticket.body,
                    primary_topic
                )
                return fallback_rag.answer
            else:
                # Generate routing message
                routing_message = self.rag_service.generate_routing_message(
                    primary_topic,
                    classification.sentiment,
                    classification.priority
                )
                return routing_message
                
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "Thank you for your inquiry. Your ticket has been received and will be reviewed by our support team."
    
    def _should_generate_rag_response(self, topic_tags: List[str]) -> bool:
        """
        Determine if RAG response should be generated based on topic tags.
        
        Args:
            topic_tags: List of topic tags
            
        Returns:
            True if RAG response should be generated
        """
        if not topic_tags:
            return False
        
        # Check if any topic requires RAG
        rag_topics = set(Config.RAG_ENABLED_TOPICS)
        ticket_topics = set(topic_tags)
        
        return bool(rag_topics.intersection(ticket_topics))
    
    def get_processing_statistics(self, processed_tickets: List[ProcessedTicket]) -> Dict:
        """
        Calculate processing statistics.
        
        Args:
            processed_tickets: List of processed tickets
            
        Returns:
            Statistics dictionary
        """
        if not processed_tickets:
            return {}
        
        # Topic distribution
        topic_counts = {}
        for ticket in processed_tickets:
            for topic in ticket.classification.topic_tags:
                topic_counts[topic] = topic_counts.get(topic, 0) + 1
        
        # Sentiment distribution
        sentiment_counts = {}
        for ticket in processed_tickets:
            sentiment = ticket.classification.sentiment
            sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
        
        # Priority distribution
        priority_counts = {}
        for ticket in processed_tickets:
            priority = ticket.classification.priority
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
        
        # Processing times
        processing_times = [t.processing_time for t in processed_tickets if t.processing_time]
        avg_processing_time = sum(processing_times) / len(processing_times) if processing_times else 0
        
        # RAG usage
        rag_responses = sum(1 for t in processed_tickets if t.rag_response is not None)
        
        return {
            'total_tickets': len(processed_tickets),
            'topic_distribution': topic_counts,
            'sentiment_distribution': sentiment_counts,
            'priority_distribution': priority_counts,
            'avg_processing_time': avg_processing_time,
            'rag_responses_generated': rag_responses,
            'routing_messages_generated': len(processed_tickets) - rag_responses
        }