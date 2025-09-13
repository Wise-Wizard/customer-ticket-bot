"""
Gemini API client for the Customer Support Copilot application.
"""

import time
import random
from typing import Optional, Dict, Any, List
import google.generativeai as genai

from config import Config
from utils.logging_config import get_logger

logger = get_logger(__name__)

class GeminiClient:
    """Client for interacting with Google's Gemini API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Gemini client.
        
        Args:
            api_key: Gemini API key. If None, uses config value.
        """
        self.api_key = api_key or Config.GEMINI_API_KEY
        if not self.api_key:
            raise ValueError("Gemini API key is required")
        
        genai.configure(api_key=self.api_key)
        
        # Initialize the model - using updated model name
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Rate limiting parameters
        self.max_retries = 3
        self.base_delay = 1.0
        self.max_delay = 60.0
        
        logger.info("Gemini client initialized successfully")
    
    def _exponential_backoff(self, attempt: int) -> float:
        """Calculate exponential backoff delay."""
        delay = min(self.base_delay * (2 ** attempt) + random.uniform(0, 1), self.max_delay)
        return delay
    
    async def generate_text(
        self, 
        prompt: str, 
        temperature: float = 0.3,
        max_output_tokens: int = 2048
    ) -> Optional[str]:
        """
        Generate text using Gemini API with retry logic.
        
        Args:
            prompt: Input prompt for text generation
            temperature: Sampling temperature (0.0 to 1.0)
            max_output_tokens: Maximum number of tokens in response
            
        Returns:
            Generated text or None if failed
        """
        generation_config = genai.types.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_output_tokens
        )
        
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Generating text, attempt {attempt + 1}")
                
                response = self.model.generate_content(
                    prompt,
                    generation_config=generation_config
                )
                
                if response.text:
                    logger.debug("Text generation successful")
                    return response.text.strip()
                else:
                    logger.warning("Empty response from Gemini API")
                    return None
                    
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                
                if attempt < self.max_retries - 1:
                    delay = self._exponential_backoff(attempt)
                    logger.info(f"Retrying in {delay:.2f} seconds...")
                    time.sleep(delay)
                else:
                    logger.error(f"All {self.max_retries} attempts failed")
                    return None
        
        return None
    
    def generate_text_sync(
        self,
        prompt: str,
        temperature: float = 0.3,
        max_output_tokens: int = 2048
    ) -> Optional[str]:
        """
        Synchronous version of generate_text.
        
        Args:
            prompt: Input prompt for text generation
            temperature: Sampling temperature (0.0 to 1.0)
            max_output_tokens: Maximum number of tokens in response
            
        Returns:
            Generated text or None if failed
        """
        generation_config = genai.types.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_output_tokens
        )
        
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Generating text (sync), attempt {attempt + 1}")
                
                response = self.model.generate_content(
                    prompt,
                    generation_config=generation_config
                )
                
                if response.text:
                    logger.debug("Text generation successful")
                    return response.text.strip()
                else:
                    logger.warning("Empty response from Gemini API")
                    return None
                    
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                
                if attempt < self.max_retries - 1:
                    delay = self._exponential_backoff(attempt)
                    logger.info(f"Retrying in {delay:.2f} seconds...")
                    time.sleep(delay)
                else:
                    logger.error(f"All {self.max_retries} attempts failed")
                    return None
        
        return None
    
    def generate_embeddings(self, texts: List[str]) -> Optional[List[List[float]]]:
        """
        Generate embeddings for a list of texts.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors or None if failed
        """
        try:
            embeddings = []
            
            for text in texts:
                # Use text embedding model
                try:
                    result = genai.embed_content(
                        model="models/text-embedding-004",
                        content=text,
                        task_type="retrieval_document"
                    )
                    embeddings.append(result['embedding'])
                except Exception as e:
                    # Fallback to older model if new one fails
                    logger.warning(f"text-embedding-004 failed, trying embedding-001: {e}")
                    try:
                        result = genai.embed_content(
                            model="models/embedding-001",
                            content=text,
                            task_type="retrieval_document"
                        )
                        embeddings.append(result['embedding'])
                    except Exception as e2:
                        logger.error(f"Both embedding models failed: {e2}")
                        raise e2
            
            logger.debug(f"Generated embeddings for {len(texts)} texts")
            return embeddings
            
        except Exception as e:
            logger.error(f"Failed to generate embeddings: {e}")
            return None
    
    def generate_query_embedding(self, query: str) -> Optional[List[float]]:
        """
        Generate embedding for a single query.
        
        Args:
            query: Query text to embed
            
        Returns:
            Embedding vector or None if failed
        """
        try:
            try:
                result = genai.embed_content(
                    model="models/text-embedding-004",
                    content=query,
                    task_type="retrieval_query"
                )
            except Exception as e:
                # Fallback to older model if new one fails
                logger.warning(f"text-embedding-004 failed, trying embedding-001: {e}")
                result = genai.embed_content(
                    model="models/embedding-001",
                    content=query,
                    task_type="retrieval_query"
                )
            
            logger.debug("Generated query embedding")
            return result['embedding']
            
        except Exception as e:
            logger.error(f"Failed to generate query embedding: {e}")
            return None
    
    def health_check(self) -> bool:
        """
        Perform a health check on the API connection.
        
        Returns:
            True if API is accessible, False otherwise
        """
        try:
            test_response = self.generate_text_sync(
                "Hello, this is a test. Please respond with 'OK'.",
                temperature=0.0,
                max_output_tokens=10
            )
            
            if test_response and "OK" in test_response.upper():
                logger.info("Gemini API health check passed")
                return True
            else:
                logger.warning("Gemini API health check failed - unexpected response")
                return False
                
        except Exception as e:
            logger.error(f"Gemini API health check failed: {e}")
            return False