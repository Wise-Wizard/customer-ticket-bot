"""
Knowledge base building service for the Customer Support Copilot application.
"""

import re
import time
from typing import List, Dict, Optional, Tuple
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
import numpy as np

from models.data_models import Document, Chunk
from services.gemini_client import GeminiClient
from utils.logging_config import get_logger
from config import Config

logger = get_logger(__name__)

class KnowledgeBaseBuilder:
    """Service for building and managing the knowledge base."""
    
    def __init__(self, gemini_client: Optional[GeminiClient] = None):
        """
        Initialize the knowledge base builder.
        
        Args:
            gemini_client: Gemini client instance for embeddings
        """
        self.gemini_client = gemini_client or GeminiClient()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Customer Support Copilot Bot)'
        })
        
        # Chunking parameters
        self.chunk_size = 1000
        self.chunk_overlap = 200
        
        logger.info("Knowledge base builder initialized")
    
    def scrape_atlan_docs(self, max_pages: int = 50) -> List[Document]:
        """
        Scrape Atlan documentation.
        
        Args:
            max_pages: Maximum number of pages to scrape
            
        Returns:
            List of scraped documents
        """
        logger.info("Starting to scrape Atlan documentation")
        
        # Start with key documentation URLs - updated to working paths
        seed_urls = [
            "https://docs.atlan.com/",
        ]
        
        visited_urls = set()
        documents = []
        urls_to_visit = seed_urls.copy()
        
        for i, url in enumerate(urls_to_visit):
            if i >= max_pages or url in visited_urls:
                continue
                
            try:
                doc = self._scrape_single_page(url, "atlan-docs")
                if doc:
                    documents.append(doc)
                    visited_urls.add(url)
                    
                    # Find additional links (limited crawling)
                    if i < 20:  # Only crawl links from first 20 pages
                        new_urls = self._extract_doc_links(url, doc.content)
                        for new_url in new_urls[:5]:  # Limit new URLs per page
                            if new_url not in visited_urls and new_url not in urls_to_visit:
                                urls_to_visit.append(new_url)
                
                # Be respectful to the server
                time.sleep(0.5)
                
            except Exception as e:
                logger.warning(f"Failed to scrape {url}: {e}")
                continue
        
        logger.info(f"Scraped {len(documents)} documents from Atlan docs")
        return documents
    
    def scrape_developer_hub(self, max_pages: int = 30) -> List[Document]:
        """
        Scrape Atlan Developer Hub.
        
        Args:
            max_pages: Maximum number of pages to scrape
            
        Returns:
            List of scraped documents
        """
        logger.info("Starting to scrape Atlan Developer Hub")
        
        # Key developer hub URLs - updated to working paths  
        seed_urls = [
            "https://developer.atlan.com/",
        ]
        
        visited_urls = set()
        documents = []
        urls_to_visit = seed_urls.copy()
        
        for i, url in enumerate(urls_to_visit):
            if i >= max_pages or url in visited_urls:
                continue
                
            try:
                doc = self._scrape_single_page(url, "developer-hub")
                if doc:
                    documents.append(doc)
                    visited_urls.add(url)
                    
                    # Find additional links (limited crawling)
                    if i < 15:  # Only crawl links from first 15 pages
                        new_urls = self._extract_doc_links(url, doc.content)
                        for new_url in new_urls[:3]:  # Limit new URLs per page
                            if new_url not in visited_urls and new_url not in urls_to_visit:
                                urls_to_visit.append(new_url)
                
                # Be respectful to the server
                time.sleep(0.5)
                
            except Exception as e:
                logger.warning(f"Failed to scrape {url}: {e}")
                continue
        
        logger.info(f"Scraped {len(documents)} documents from Developer Hub")
        return documents
    
    def _scrape_single_page(self, url: str, source: str) -> Optional[Document]:
        """
        Scrape a single web page.
        
        Args:
            url: URL to scrape
            source: Source identifier
            
        Returns:
            Document object or None if failed
        """
        try:
            logger.debug(f"Scraping {url}")
            
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract title
            title = self._extract_title(soup, url)
            
            # Extract main content
            content = self._extract_content(soup)
            
            if not content or len(content.strip()) < 100:
                logger.debug(f"Skipping {url} - insufficient content")
                return None
            
            # Extract section
            section = self._extract_section(url, title)
            
            return Document(
                content=content,
                url=url,
                title=title,
                section=section,
                metadata={
                    'source': source,
                    'scraped_at': time.time(),
                    'content_length': len(content)
                }
            )
            
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None
    
    def _extract_title(self, soup: BeautifulSoup, url: str) -> str:
        """Extract title from page."""
        title_tag = soup.find('title')
        if title_tag:
            title = title_tag.get_text().strip()
            # Remove site name suffix
            title = re.sub(r'\s*\|\s*Atlan.*$', '', title)
            return title
        
        # Fallback to URL path
        path = urlparse(url).path.strip('/')
        return path.replace('/', ' > ').title()
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract main content from page."""
        # Remove unwanted elements
        for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
            element.decompose()
        
        # Try to find main content area
        content_selectors = [
            'main',
            '.content',
            '.main-content', 
            '.article-content',
            '.post-content',
            '.documentation',
            'article',
            '.markdown-body'
        ]
        
        content_element = None
        for selector in content_selectors:
            content_element = soup.select_one(selector)
            if content_element:
                break
        
        if not content_element:
            content_element = soup.find('body')
        
        if content_element:
            # Extract text while preserving some structure
            text = content_element.get_text(separator='\n', strip=True)
            
            # Clean up the text
            text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)  # Remove excessive line breaks
            text = re.sub(r'[ \t]+', ' ', text)  # Normalize spaces
            
            return text.strip()
        
        return ""
    
    def _extract_section(self, url: str, title: str) -> str:
        """Extract section from URL path."""
        path = urlparse(url).path.strip('/')
        if '/' in path:
            section = path.split('/')[0]
            return section.replace('-', ' ').title()
        return "General"
    
    def _extract_doc_links(self, base_url: str, content: str) -> List[str]:
        """Extract relevant documentation links from content."""
        # This is a simplified implementation
        # In practice, you might want more sophisticated link extraction
        return []
    
    def chunk_documents(self, documents: List[Document]) -> List[Chunk]:
        """
        Split documents into chunks for embedding.
        
        Args:
            documents: List of documents to chunk
            
        Returns:
            List of document chunks
        """
        logger.info(f"Chunking {len(documents)} documents")
        
        chunks = []
        for doc in documents:
            doc_chunks = self._chunk_single_document(doc)
            chunks.extend(doc_chunks)
        
        logger.info(f"Created {len(chunks)} chunks from {len(documents)} documents")
        return chunks
    
    def _chunk_single_document(self, document: Document) -> List[Chunk]:
        """
        Split a single document into chunks.
        
        Args:
            document: Document to chunk
            
        Returns:
            List of chunks for this document
        """
        text = document.content
        chunks = []
        
        # Simple chunking by character count with overlap
        start = 0
        chunk_id = 0
        
        while start < len(text):
            end = start + self.chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings within reasonable range
                search_start = max(start + self.chunk_size - 200, start)
                search_end = min(start + self.chunk_size + 200, len(text))
                
                sentence_endings = ['.', '!', '?', '\n\n']
                best_break = -1
                
                for i in range(search_end - 1, search_start - 1, -1):
                    if text[i] in sentence_endings and i > start:
                        best_break = i + 1
                        break
                
                if best_break > 0:
                    end = best_break
            
            chunk_text = text[start:end].strip()
            
            if chunk_text and len(chunk_text) > 50:  # Skip very short chunks
                chunk = Chunk(
                    content=chunk_text,
                    embedding=None,  # Will be populated later
                    source_doc=document,
                    chunk_id=f"{document.url}#{chunk_id}"
                )
                chunks.append(chunk)
                chunk_id += 1
            
            # Move start position with overlap
            start = end - self.chunk_overlap
            if start >= len(text):
                break
        
        return chunks
    
    def generate_embeddings(self, chunks: List[Chunk]) -> List[Chunk]:
        """
        Generate embeddings for document chunks.
        
        Args:
            chunks: List of chunks to embed
            
        Returns:
            List of chunks with embeddings
        """
        logger.info(f"Generating embeddings for {len(chunks)} chunks")
        
        # Process in batches to avoid API limits
        batch_size = 10
        processed_chunks = []
        
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            texts = [chunk.content for chunk in batch]
            
            try:
                embeddings = self.gemini_client.generate_embeddings(texts)
                
                if embeddings and len(embeddings) == len(batch):
                    for j, chunk in enumerate(batch):
                        chunk.embedding = embeddings[j]
                        processed_chunks.append(chunk)
                else:
                    logger.warning(f"Failed to get embeddings for batch {i//batch_size + 1}")
                    # Add chunks without embeddings
                    processed_chunks.extend(batch)
                
                # Small delay between batches
                time.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Error generating embeddings for batch {i//batch_size + 1}: {e}")
                # Add chunks without embeddings
                processed_chunks.extend(batch)
        
        embedded_count = sum(1 for chunk in processed_chunks if chunk.embedding is not None)
        logger.info(f"Successfully generated embeddings for {embedded_count}/{len(processed_chunks)} chunks")
        
        return processed_chunks
    
    def build_knowledge_base(self) -> List[Chunk]:
        """
        Build the complete knowledge base.
        
        Returns:
            List of embedded document chunks
        """
        logger.info("Building knowledge base")
        
        # Scrape documents
        atlan_docs = self.scrape_atlan_docs(max_pages=30)  # Reduced for demo
        developer_docs = self.scrape_developer_hub(max_pages=20)  # Reduced for demo
        
        all_documents = atlan_docs + developer_docs
        
        if not all_documents:
            logger.warning("No documents were scraped")
            return []
        
        # Chunk documents
        chunks = self.chunk_documents(all_documents)
        
        # Generate embeddings
        embedded_chunks = self.generate_embeddings(chunks)
        
        logger.info(f"Knowledge base built with {len(embedded_chunks)} chunks")
        return embedded_chunks