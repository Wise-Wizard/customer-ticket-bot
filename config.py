"""
Configuration management for the Customer Support Copilot application.
"""

import os
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Application configuration settings."""
    
    # API Configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    
    # Classification Schema
    TOPIC_TAGS: List[str] = [
        "How-to",
        "Product", 
        "Connector",
        "Lineage",
        "API/SDK",
        "SSO",
        "Glossary",
        "Best practices",
        "Sensitive data"
    ]
    
    SENTIMENT_CATEGORIES: List[str] = [
        "Frustrated",
        "Curious", 
        "Angry",
        "Neutral"
    ]
    
    PRIORITY_LEVELS: List[str] = [
        "P0 (High)",
        "P1 (Medium)", 
        "P2 (Low)"
    ]
    
    # RAG Configuration
    RAG_ENABLED_TOPICS: List[str] = [
        "How-to",
        "Product",
        "Best practices", 
        "API/SDK",
        "SSO"
    ]
    
    # Knowledge Base URLs
    ATLAN_DOCS_URL = "https://docs.atlan.com/"
    DEVELOPER_HUB_URL = "https://developer.atlan.com/"
    
    # Performance Settings
    MAX_CLASSIFICATION_TIME = 10  # seconds
    MAX_RAG_RESPONSE_TIME = 15   # seconds
    BATCH_PROCESSING_TIME = 30   # seconds
    
    # File Paths
    SAMPLE_TICKETS_PATH = "Sample tickets.json"
    
    # Streamlit Configuration
    PAGE_TITLE = "Customer Support Copilot"
    PAGE_ICON = "🤖"
    LAYOUT = "wide"
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate required configuration settings."""
        if not cls.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        return True