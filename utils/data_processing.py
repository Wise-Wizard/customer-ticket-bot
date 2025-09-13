"""
Data processing utilities for the Customer Support Copilot application.
"""

import json
import re
from typing import List, Dict, Any, Optional
from pathlib import Path

from models.data_models import Ticket
from utils.logging_config import get_logger

logger = get_logger(__name__)

class DataProcessor:
    """Utility class for data processing operations."""
    
    @staticmethod
    def load_sample_tickets(file_path: str) -> List[Ticket]:
        """
        Load sample tickets from JSON file.
        
        Args:
            file_path: Path to the JSON file containing sample tickets
            
        Returns:
            List of Ticket objects
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the JSON is invalid or doesn't contain expected structure
        """
        try:
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"Sample tickets file not found: {file_path}")
            
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if not isinstance(data, list):
                raise ValueError("Sample tickets file must contain a JSON array")
            
            tickets = []
            for item in data:
                if not isinstance(item, dict):
                    logger.warning(f"Skipping invalid ticket data: {item}")
                    continue
                
                required_fields = ['id', 'subject', 'body']
                if not all(field in item for field in required_fields):
                    logger.warning(f"Skipping ticket with missing fields: {item}")
                    continue
                
                try:
                    ticket = Ticket.from_dict(item)
                    tickets.append(ticket)
                except Exception as e:
                    logger.warning(f"Failed to create ticket from data {item}: {e}")
                    continue
            
            logger.info(f"Successfully loaded {len(tickets)} tickets from {file_path}")
            return tickets
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in sample tickets file: {e}")
        except Exception as e:
            logger.error(f"Error loading sample tickets: {e}")
            raise

    @staticmethod
    def preprocess_text(text: str) -> str:
        """
        Preprocess text for better analysis.
        
        Args:
            text: Raw text to preprocess
            
        Returns:
            Preprocessed text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove common email artifacts
        text = re.sub(r'\[mailto:.*?\]', '', text)
        text = re.sub(r'<mailto:.*?>', '', text)
        
        # Remove excessive punctuation
        text = re.sub(r'[!]{2,}', '!', text)
        text = re.sub(r'[?]{2,}', '?', text)
        
        return text

    @staticmethod
    def extract_urgency_indicators(text: str) -> List[str]:
        """
        Extract urgency indicators from text.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of urgency indicators found
        """
        urgency_patterns = [
            r'urgent',
            r'asap',
            r'immediately',
            r'critical',
            r'emergency',
            r'blocked',
            r'production',
            r'deadline',
            r'high priority',
            r'time sensitive'
        ]
        
        indicators = []
        text_lower = text.lower()
        
        for pattern in urgency_patterns:
            if re.search(pattern, text_lower):
                indicators.append(pattern)
        
        return indicators

    @staticmethod
    def extract_sentiment_indicators(text: str) -> Dict[str, List[str]]:
        """
        Extract sentiment indicators from text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with sentiment categories and their indicators
        """
        sentiment_patterns = {
            'frustrated': [
                r'frustrated?',
                r'infuriating',
                r'annoying',
                r'disappointed',
                r'not working',
                r'failed?',
                r'broken',
                r'stuck',
                r'blocked'
            ],
            'angry': [
                r'angry',
                r'furious',
                r'ridiculous',
                r'unacceptable',
                r'terrible',
                r'awful',
                r'horrible',
                r'outrageous'
            ],
            'curious': [
                r'curious',
                r'wondering',
                r'interested',
                r'explore',
                r'understand',
                r'learn',
                r'how.*work',
                r'what.*mean'
            ]
        }
        
        indicators = {sentiment: [] for sentiment in sentiment_patterns}
        text_lower = text.lower()
        
        for sentiment, patterns in sentiment_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    indicators[sentiment].append(pattern)
        
        return indicators

    @staticmethod
    def combine_ticket_text(ticket: Ticket) -> str:
        """
        Combine ticket subject and body for analysis.
        
        Args:
            ticket: Ticket object
            
        Returns:
            Combined text for analysis
        """
        combined = f"Subject: {ticket.subject}\n\nBody: {ticket.body}"
        return DataProcessor.preprocess_text(combined)

    @staticmethod
    def save_processed_results(results: List[Any], output_path: str) -> None:
        """
        Save processed results to JSON file.
        
        Args:
            results: List of processed results
            output_path: Path to save the results
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump([r.to_dict() if hasattr(r, 'to_dict') else r for r in results], 
                         f, indent=2, default=str)
            logger.info(f"Saved {len(results)} processed results to {output_path}")
        except Exception as e:
            logger.error(f"Error saving processed results: {e}")
            raise