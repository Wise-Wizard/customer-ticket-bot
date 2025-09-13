"""
Ticket classification service for the Customer Support Copilot application.
"""

import json
import time
from typing import List, Dict, Optional
import streamlit as st

from models.data_models import Ticket, ClassificationResult
from services.gemini_client import GeminiClient
from services.prompt_templates import PromptTemplates
from utils.data_processing import DataProcessor
from utils.logging_config import get_logger
from config import Config

logger = get_logger(__name__)

class ClassificationService:
    """Service for classifying customer support tickets."""
    
    def __init__(self, gemini_client: Optional[GeminiClient] = None):
        """
        Initialize the classification service.
        
        Args:
            gemini_client: Gemini client instance. If None, creates new instance.
        """
        self.gemini_client = gemini_client or GeminiClient()
        self.processor = DataProcessor()
        logger.info("Classification service initialized")
    
    def classify_ticket(self, ticket: Ticket) -> Optional[ClassificationResult]:
        """
        Classify a single ticket.
        
        Args:
            ticket: Ticket to classify
            
        Returns:
            Classification result or None if failed
        """
        try:
            start_time = time.time()
            
            # Combine and preprocess ticket text
            ticket_text = self.processor.combine_ticket_text(ticket)
            
            # Generate classification prompt
            prompt = PromptTemplates.classification_prompt(ticket_text)
            
            # Get classification from Gemini
            logger.debug(f"Classifying ticket {ticket.id}")
            response = self.gemini_client.generate_text_sync(
                prompt=prompt,
                temperature=0.3,
                max_output_tokens=1024
            )
            
            if not response:
                logger.error(f"No response from Gemini for ticket {ticket.id}")
                return self._fallback_classification(ticket)
            
            # Parse JSON response
            classification_data = self._parse_classification_response(response)
            if not classification_data:
                logger.error(f"Failed to parse classification for ticket {ticket.id}")
                return self._fallback_classification(ticket)
            
            # Create ClassificationResult
            result = ClassificationResult.from_dict(classification_data)
            
            processing_time = time.time() - start_time
            logger.info(f"Successfully classified ticket {ticket.id} in {processing_time:.2f}s")
            
            return result
            
        except Exception as e:
            logger.error(f"Error classifying ticket {ticket.id}: {e}")
            return self._fallback_classification(ticket)
    
    def batch_classify(self, tickets: List[Ticket]) -> List[ClassificationResult]:
        """
        Classify multiple tickets in batch.
        
        Args:
            tickets: List of tickets to classify
            
        Returns:
            List of classification results
        """
        logger.info(f"Starting batch classification of {len(tickets)} tickets")
        results = []
        
        # Use Streamlit progress bar if available
        if 'streamlit' in globals():
            progress_bar = st.progress(0)
            status_text = st.empty()
        else:
            progress_bar = None
            status_text = None
        
        for i, ticket in enumerate(tickets):
            try:
                if progress_bar:
                    progress = (i + 1) / len(tickets)
                    progress_bar.progress(progress)
                    status_text.text(f"Processing ticket {i + 1}/{len(tickets)}: {ticket.id}")
                
                result = self.classify_ticket(ticket)
                if result:
                    results.append(result)
                else:
                    # Use fallback classification
                    results.append(self._fallback_classification(ticket))
                
                # Small delay to avoid rate limiting
                time.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Error in batch processing ticket {ticket.id}: {e}")
                results.append(self._fallback_classification(ticket))
        
        if progress_bar:
            progress_bar.empty()
            status_text.empty()
        
        logger.info(f"Completed batch classification: {len(results)} results")
        return results
    
    def _parse_classification_response(self, response: str) -> Optional[Dict]:
        """
        Parse the classification response from Gemini.
        
        Args:
            response: Raw response from Gemini
            
        Returns:
            Parsed classification data or None if failed
        """
        try:
            # Try to extract JSON from response
            response = response.strip()
            
            # Handle case where response might have extra text
            if '```json' in response:
                start = response.find('```json') + 7
                end = response.find('```', start)
                json_text = response[start:end].strip()
            elif '{' in response:
                start = response.find('{')
                end = response.rfind('}') + 1
                json_text = response[start:end]
            else:
                json_text = response
            
            data = json.loads(json_text)
            
            # Validate required fields
            required_fields = ['topic_tags', 'sentiment', 'priority']
            if not all(field in data for field in required_fields):
                logger.warning(f"Missing required fields in classification response")
                return None
            
            # Validate topic tags
            valid_topics = []
            for tag in data.get('topic_tags', []):
                if tag in Config.TOPIC_TAGS:
                    valid_topics.append(tag)
            data['topic_tags'] = valid_topics or ['Product']  # Default fallback
            
            # Validate sentiment
            if data.get('sentiment') not in Config.SENTIMENT_CATEGORIES:
                data['sentiment'] = 'Neutral'
            
            # Validate priority - handle both "P0" and "P0 (High)" formats
            priority = data.get('priority', 'P1 (Medium)')
            if priority not in Config.PRIORITY_LEVELS:
                # Try to map short form to full form
                priority_mapping = {
                    'P0': 'P0 (High)',
                    'P1': 'P1 (Medium)', 
                    'P2': 'P2 (Low)',
                    'High': 'P0 (High)',
                    'Medium': 'P1 (Medium)',
                    'Low': 'P2 (Low)'
                }
                data['priority'] = priority_mapping.get(priority, 'P1 (Medium)')
            
            return data
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
            logger.debug(f"Raw response: {response}")
            return None
        except Exception as e:
            logger.error(f"Error parsing classification response: {e}")
            return None
    
    def _fallback_classification(self, ticket: Ticket) -> ClassificationResult:
        """
        Generate a fallback classification when AI classification fails.
        
        Args:
            ticket: Ticket to classify
            
        Returns:
            Basic classification result
        """
        ticket_text = self.processor.combine_ticket_text(ticket).lower()
        
        # Simple keyword-based classification
        topic_keywords = {
            'API/SDK': ['api', 'sdk', 'webhook', 'rest', 'python', 'programmatic'],
            'SSO': ['sso', 'saml', 'authentication', 'login', 'identity', 'okta', 'active directory'],
            'Connector': ['connector', 'snowflake', 'redshift', 'database', 'connection', 'source'],
            'Lineage': ['lineage', 'upstream', 'downstream', 'dependencies', 'flow'],
            'Glossary': ['glossary', 'terms', 'business', 'metadata'],
            'How-to': ['how', 'tutorial', 'guide', 'step', 'instruction']
        }
        
        # Determine topic
        detected_topics = []
        for topic, keywords in topic_keywords.items():
            if any(keyword in ticket_text for keyword in keywords):
                detected_topics.append(topic)
        
        if not detected_topics:
            detected_topics = ['Product']  # Default topic
        
        # Determine sentiment based on keywords
        if any(word in ticket_text for word in ['urgent', 'critical', 'blocked', 'frustrated', 'not working']):
            sentiment = 'Frustrated'
        elif any(word in ticket_text for word in ['angry', 'furious', 'unacceptable']):
            sentiment = 'Angry'
        elif any(word in ticket_text for word in ['curious', 'wondering', 'interested']):
            sentiment = 'Curious'
        else:
            sentiment = 'Neutral'
        
        # Determine priority
        if any(word in ticket_text for word in ['urgent', 'critical', 'asap', 'immediately', 'blocked', 'production']):
            priority = 'P0 (High)'
        elif any(word in ticket_text for word in ['important', 'needed', 'soon']):
            priority = 'P1 (Medium)'
        else:
            priority = 'P2 (Low)'
        
        logger.warning(f"Using fallback classification for ticket {ticket.id}")
        
        return ClassificationResult(
            topic_tags=detected_topics[:2],  # Limit to 2 topics
            sentiment=sentiment,
            priority=priority,
            confidence_scores={
                'topic': 0.3,
                'sentiment': 0.3,
                'priority': 0.3
            },
            reasoning="Fallback classification based on keyword analysis (AI classification failed)"
        )