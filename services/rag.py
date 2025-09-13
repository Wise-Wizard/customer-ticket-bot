"""
RAG (Retrieval-Augmented Generation) service for the Customer Support Copilot.
"""

import time
from typing import List, Dict, Optional, Tuple
import numpy as np
import streamlit as st

from models.data_models import RAGResponse, Chunk
from services.gemini_client import GeminiClient
from services.prompt_templates import PromptTemplates
# Document chunking and embedding functionality embedded in RAG service
from utils.logging_config import get_logger
from config import Config

logger = get_logger(__name__)

class VectorStore:
    """Simple in-memory vector store for document retrieval."""
    
    def __init__(self):
        """Initialize the vector store."""
        self.chunks: List[Chunk] = []
        self.embeddings: Optional[np.ndarray] = None
        
    def add_chunks(self, chunks: List[Chunk]) -> None:
        """
        Add chunks to the vector store.
        
        Args:
            chunks: List of chunks with embeddings
        """
        # Filter chunks that have embeddings
        valid_chunks = [chunk for chunk in chunks if chunk.embedding is not None]
        
        if not valid_chunks:
            logger.warning("No chunks with embeddings to add")
            return
        
        self.chunks = valid_chunks
        
        # Convert embeddings to numpy array
        embeddings_list = [chunk.embedding for chunk in valid_chunks]
        self.embeddings = np.array(embeddings_list)
        
        logger.info(f"Added {len(valid_chunks)} chunks to vector store")
    
    def similarity_search(self, query_embedding: List[float], top_k: int = 5) -> List[Tuple[Chunk, float]]:
        """
        Find most similar chunks to query.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of top results to return
            
        Returns:
            List of (chunk, similarity_score) tuples
        """
        if self.embeddings is None or len(self.chunks) == 0:
            logger.warning("Vector store is empty")
            return []
        
        try:
            # Convert query to numpy array
            query_vector = np.array(query_embedding)
            
            # Calculate cosine similarity
            similarities = np.dot(self.embeddings, query_vector) / (
                np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(query_vector)
            )
            
            # Get top k indices
            top_indices = np.argsort(similarities)[::-1][:top_k]
            
            # Return chunks with scores
            results = []
            for idx in top_indices:
                chunk = self.chunks[idx]
                score = float(similarities[idx])
                results.append((chunk, score))
            
            logger.debug(f"Found {len(results)} similar chunks")
            return results
            
        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            return []

class RAGService:
    """Service for generating responses using Retrieval-Augmented Generation."""
    
    def __init__(self, gemini_client: Optional[GeminiClient] = None):
        """
        Initialize the RAG service.
        
        Args:
            gemini_client: Gemini client instance
        """
        self.gemini_client = gemini_client or GeminiClient()
        self.vector_store = VectorStore()
        self._knowledge_base_loaded = False
        
        # Chunking parameters
        self.chunk_size = 1000
        self.chunk_overlap = 200
        
        logger.info("RAG service initialized")
    
    @st.cache_data
    def load_knowledge_base(_self) -> bool:
        """
        Load the knowledge base (cached).
        
        Returns:
            True if loaded successfully, False otherwise
        """
        if _self._knowledge_base_loaded:
            return True
        
        try:
            logger.info("Loading enhanced knowledge base...")
            
            # Use enhanced curated knowledge base instead of web scraping
            from services.enhanced_knowledge_base import get_enhanced_knowledge_base
            documents = get_enhanced_knowledge_base()
            
            if not documents:
                logger.error("Failed to get enhanced knowledge base")
                return False
            
            # Chunk documents
            chunks = _self._chunk_documents(documents)
            
            if not chunks:
                logger.error("Failed to chunk documents")
                return False
            
            # Generate embeddings
            embedded_chunks = _self._generate_embeddings(chunks)
            
            if not embedded_chunks:
                logger.error("Failed to generate embeddings")
                return False
            
            # Add to vector store
            _self.vector_store.add_chunks(embedded_chunks)
            _self._knowledge_base_loaded = True
            
            logger.info(f"Enhanced knowledge base loaded successfully with {len(embedded_chunks)} chunks")
            return True
            
        except Exception as e:
            logger.error(f"Error loading knowledge base: {e}")
            return False
    
    def generate_response(self, query: str, topic: str) -> Optional[RAGResponse]:
        """
        Generate a response using RAG.
        
        Args:
            query: User query
            topic: Classified topic of the query
            
        Returns:
            RAG response or None if failed
        """
        try:
            start_time = time.time()
            
            # Ensure knowledge base is loaded
            if not self.load_knowledge_base():
                logger.error("Knowledge base not available")
                return None
            
            # Generate query embedding
            query_embedding = self.gemini_client.generate_query_embedding(query)
            if not query_embedding:
                logger.error("Failed to generate query embedding")
                return None
            
            # Retrieve relevant chunks
            similar_chunks = self.vector_store.similarity_search(
                query_embedding, 
                top_k=5
            )
            
            if not similar_chunks:
                logger.warning("No relevant chunks found")
                return self._fallback_response(query, topic)
            
            # Extract chunks and sources
            chunks = [chunk for chunk, score in similar_chunks]
            chunk_texts = [chunk.content for chunk in chunks]
            sources = list(set(chunk.source_doc.url for chunk in chunks))
            
            # Generate response
            prompt = PromptTemplates.rag_prompt(query, chunk_texts, topic)
            
            response_text = self.gemini_client.generate_text_sync(
                prompt=prompt,
                temperature=0.3,
                max_output_tokens=2048
            )
            
            if not response_text:
                logger.error("Failed to generate response")
                return self._fallback_response(query, topic)
            
            # Parse response
            answer, confidence = self._parse_rag_response(response_text)
            
            processing_time = time.time() - start_time
            logger.info(f"Generated RAG response in {processing_time:.2f}s")
            
            return RAGResponse(
                answer=answer,
                sources=sources,
                confidence=confidence,
                retrieved_chunks=chunk_texts,
                query=query,
                topic=topic
            )
            
        except Exception as e:
            logger.error(f"Error generating RAG response: {e}")
            return self._fallback_response(query, topic)
    
    def _parse_rag_response(self, response_text: str) -> Tuple[str, float]:
        """
        Parse the RAG response to extract answer and confidence.
        
        Args:
            response_text: Raw response from Gemini
            
        Returns:
            Tuple of (answer, confidence)
        """
        try:
            # Split by sections
            sections = response_text.split('\n\n')
            
            answer = ""
            confidence = 0.8  # Default confidence
            
            for section in sections:
                section = section.strip()
                
                if section.startswith('RESPONSE:'):
                    answer = section.replace('RESPONSE:', '').strip()
                elif section.startswith('CONFIDENCE:'):
                    conf_text = section.replace('CONFIDENCE:', '').strip()
                    try:
                        confidence = float(conf_text)
                        confidence = max(0.0, min(1.0, confidence))  # Clamp to [0,1]
                    except ValueError:
                        confidence = 0.8
            
            # If no RESPONSE: section found, use the whole text
            if not answer:
                answer = response_text.strip()
            
            return answer, confidence
            
        except Exception as e:
            logger.error(f"Error parsing RAG response: {e}")
            return response_text.strip(), 0.5
    
    def _fallback_response(self, query: str, topic: str) -> RAGResponse:
        """
        Generate a fallback response when RAG fails.
        
        Args:
            query: User query
            topic: Topic classification
            
        Returns:
            Fallback RAG response
        """
        fallback_responses = {
            'API/SDK': "I'd be happy to help with your API/SDK question. For the most up-to-date information, please refer to the Atlan Developer Hub at https://developer.atlan.com/ which contains comprehensive documentation, code examples, and tutorials for using Atlan's REST API and Python SDK.",
            
            'SSO': "For SSO and authentication setup, I recommend checking the authentication section of our documentation. This typically involves configuring SAML with your identity provider. For detailed setup instructions, please visit https://docs.atlan.com/administration/ and look for the authentication section.",
            
            'How-to': "I understand you're looking for guidance on how to accomplish something in Atlan. While I don't have specific instructions readily available, our documentation at https://docs.atlan.com/ contains step-by-step guides for most common tasks. You might also find helpful tutorials in our getting started section.",
            
            'Product': "For questions about Atlan's features and capabilities, our main documentation at https://docs.atlan.com/ provides comprehensive information about all product features. You can also explore specific sections like connectors, lineage, and governance features.",
            
            'Best practices': "For best practices and recommendations, I suggest reviewing our documentation at https://docs.atlan.com/ which includes guidance on catalog hygiene, governance workflows, and optimization strategies. Our community forums may also have relevant discussions on best practices."
        }
        
        answer = fallback_responses.get(topic, 
            "I'm unable to provide a specific answer at the moment, but I recommend checking our documentation at https://docs.atlan.com/ or the Developer Hub at https://developer.atlan.com/ for detailed information.")
        
        return RAGResponse(
            answer=answer,
            sources=["https://docs.atlan.com/", "https://developer.atlan.com/"],
            confidence=0.3,
            retrieved_chunks=[],
            query=query,
            topic=topic
        )
    
    def generate_routing_message(self, topic: str, sentiment: str, priority: str) -> str:
        """
        Generate a routing message for non-RAG topics.
        
        Args:
            topic: Classified topic
            sentiment: Classified sentiment
            priority: Classified priority
            
        Returns:
            Routing message
        """
        try:
            prompt = PromptTemplates.routing_message_prompt(topic, sentiment, priority)
            
            response = self.gemini_client.generate_text_sync(
                prompt=prompt,
                temperature=0.5,
                max_output_tokens=512
            )
            
            if response:
                # Try to extract JSON message
                if '"message"' in response:
                    import json
                    try:
                        data = json.loads(response)
                        return data.get('message', self._default_routing_message(topic, priority))
                    except json.JSONDecodeError:
                        pass
                
                return response.strip()
            
        except Exception as e:
            logger.error(f"Error generating routing message: {e}")
        
        return self._default_routing_message(topic, priority)
    
    def _chunk_documents(self, documents: List) -> List[Chunk]:
        """
        Chunk documents into smaller pieces for embedding.
        
        Args:
            documents: List of Document objects
            
        Returns:
            List of Chunk objects
        """
        chunks = []
        
        for doc in documents:
            # Simple text chunking by splitting on double newlines and then by size
            content = doc.content.strip()
            
            # Split by paragraphs first
            paragraphs = content.split('\n\n')
            
            current_chunk = ""
            
            for paragraph in paragraphs:
                # If adding this paragraph would exceed chunk size, create a chunk
                if len(current_chunk + paragraph) > self.chunk_size and current_chunk:
                    chunk = Chunk(
                        content=current_chunk.strip(),
                        source_doc=doc,
                        chunk_id=f"chunk_{len(chunks)}",
                        embedding=None
                    )
                    chunks.append(chunk)
                    
                    # Start new chunk with overlap if needed
                    if self.chunk_overlap > 0 and len(current_chunk) > self.chunk_overlap:
                        current_chunk = current_chunk[-self.chunk_overlap:] + "\\n\\n" + paragraph
                    else:
                        current_chunk = paragraph
                else:
                    current_chunk = current_chunk + "\\n\\n" + paragraph if current_chunk else paragraph
            
            # Add the final chunk if it has content
            if current_chunk.strip():
                chunk = Chunk(
                    content=current_chunk.strip(),
                    source_doc=doc,
                    chunk_id=f"chunk_{len(chunks)}",
                    embedding=None
                )
                chunks.append(chunk)
        
        logger.info(f"Created {len(chunks)} chunks from {len(documents)} documents")
        return chunks
    
    def _generate_embeddings(self, chunks: List[Chunk]) -> List[Chunk]:
        """
        Generate embeddings for chunks using Gemini.
        
        Args:
            chunks: List of Chunk objects
            
        Returns:
            List of Chunk objects with embeddings
        """
        embedded_chunks = []
        
        for i, chunk in enumerate(chunks):
            try:
                # Generate embedding for chunk content
                embedding = self.gemini_client.generate_query_embedding(chunk.content)
                
                if embedding:
                    chunk.embedding = embedding
                    embedded_chunks.append(chunk)
                else:
                    logger.warning(f"Failed to generate embedding for chunk {i}")
                    
            except Exception as e:
                logger.error(f"Error generating embedding for chunk {i}: {e}")
                continue
        
        logger.info(f"Generated embeddings for {len(embedded_chunks)}/{len(chunks)} chunks")
        return embedded_chunks
    
    def _default_routing_message(self, topic: str, priority: str) -> str:
        """Generate a default routing message."""
        priority_text = {
            'P0 (High)': "high priority",
            'P1 (Medium)': "medium priority", 
            'P2 (Low)': "standard priority"
        }.get(priority, "standard priority")
        
        return f"Thank you for your {topic.lower()} inquiry. Your ticket has been classified as {priority_text} and has been routed to our specialized {topic.lower()} support team. You can expect a response within the next business day. We appreciate your patience and will ensure you receive the assistance you need."