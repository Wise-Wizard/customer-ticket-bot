"""
Prompt templates for the Customer Support Copilot application.
"""

from typing import List, Dict
from config import Config

class PromptTemplates:
    """Collection of prompt templates for different AI tasks."""
    
    @staticmethod
    def classification_prompt(ticket_text: str) -> str:
        """
        Create a prompt for ticket classification.
        
        Args:
            ticket_text: Combined ticket subject and body
            
        Returns:
            Formatted classification prompt
        """
        topics = ", ".join(Config.TOPIC_TAGS)
        sentiments = ", ".join(Config.SENTIMENT_CATEGORIES)
        priorities = ", ".join(Config.PRIORITY_LEVELS)
        
        prompt = f"""
You are an expert customer support ticket classifier for Atlan, a data catalog and governance platform.

Analyze the following customer support ticket and provide a detailed classification:

TICKET:
{ticket_text}

CLASSIFICATION REQUIREMENTS:

1. TOPIC TAGS (select 1-3 most relevant):
Available topics: {topics}

Topic descriptions:
- How-to: General usage questions and tutorials
- Product: Feature questions, capabilities, functionality
- Connector: Data source integrations (Snowflake, Redshift, etc.)
- Lineage: Data lineage and dependency tracking
- API/SDK: REST API, Python SDK, webhooks, programmatic access
- SSO: Single sign-on, authentication, SAML, identity management
- Glossary: Business glossary, term management, metadata
- Best practices: Recommendations, optimization, governance
- Sensitive data: PII, security, data privacy, compliance

2. SENTIMENT (select one):
Available sentiments: {sentiments}

Sentiment indicators:
- Frustrated: Customer is having difficulties, things not working, blocked
- Angry: Strong negative emotions, unacceptable situation, harsh language
- Curious: Learning-oriented, exploring features, interested in understanding
- Neutral: Professional, factual, no strong emotions

3. PRIORITY (select one):
Available priorities: {priorities}

Priority indicators:
- P0 (High): Urgent, critical, production issues, team blocked, tight deadlines
- P1 (Medium): Important but not critical, standard business priority
- P2 (Low): General questions, nice-to-have, exploratory

4. REASONING: Provide a brief explanation of your classification decisions.

RESPONSE FORMAT (JSON only):
{{
    "topic_tags": ["tag1", "tag2"],
    "sentiment": "sentiment_here",
    "priority": "priority_here",
    "reasoning": "Brief explanation of classification decisions",
    "confidence_scores": {{
        "topic": 0.95,
        "sentiment": 0.80,
        "priority": 0.85
    }}
}}

Respond ONLY with valid JSON. Do not include any other text.
"""
        return prompt.strip()
    
    @staticmethod
    def rag_prompt(query: str, context_chunks: List[str], topic: str) -> str:
        """
        Create a prompt for RAG-based response generation.
        
        Args:
            query: User query
            context_chunks: Relevant document chunks
            topic: Classified topic of the query
            
        Returns:
            Formatted RAG prompt
        """
        context_text = "\n\n".join([f"CHUNK {i+1}:\n{chunk}" for i, chunk in enumerate(context_chunks)])
        
        prompt = f"""
You are an expert Atlan customer support agent helping customers with their questions.

CUSTOMER QUERY:
{query}

CLASSIFIED TOPIC: {topic}

RELEVANT DOCUMENTATION:
{context_text}

INSTRUCTIONS:
1. Provide a helpful, accurate answer based ONLY on the provided documentation
2. If the documentation doesn't fully address the question, acknowledge this limitation
3. Be specific and actionable in your response
4. Use a professional, friendly tone
5. Structure your response clearly with headings or bullet points when helpful

IMPORTANT CONSTRAINTS:
- Only use information from the provided documentation chunks
- Do not make up or infer information not explicitly stated
- If you cannot answer based on the provided context, clearly state this
- Always be honest about limitations in the available information

Please provide your response in the following format:

RESPONSE:
[Your detailed answer here]

SOURCES_USED:
- [List the chunk numbers you referenced, e.g., "CHUNK 1", "CHUNK 3"]

CONFIDENCE:
[Rate your confidence in this answer from 0.0 to 1.0, where 1.0 means completely confident]
"""
        return prompt.strip()
    
    @staticmethod
    def routing_message_prompt(topic: str, sentiment: str, priority: str) -> str:
        """
        Create a prompt for generating routing messages.
        
        Args:
            topic: Classified topic
            sentiment: Classified sentiment  
            priority: Classified priority
            
        Returns:
            Formatted routing message prompt
        """
        prompt = f"""
Generate a professional routing message for a customer support ticket with the following classification:

Topic: {topic}
Sentiment: {sentiment}
Priority: {priority}

The message should:
1. Acknowledge the customer's inquiry
2. Mention that the ticket has been classified and routed to the appropriate team
3. Set appropriate expectations for response time based on priority
4. Maintain a professional, empathetic tone

Keep the message concise and customer-friendly.

RESPONSE FORMAT:
{{
    "message": "Your routing message here"
}}

Respond ONLY with valid JSON.
"""
        return prompt.strip()
    
    @staticmethod
    def document_summary_prompt(document_text: str, url: str) -> str:
        """
        Create a prompt for summarizing documents for knowledge base.
        
        Args:
            document_text: Full document text
            url: Document URL
            
        Returns:
            Formatted document summary prompt
        """
        prompt = f"""
Summarize the following Atlan documentation for inclusion in a knowledge base.

DOCUMENT URL: {url}

DOCUMENT TEXT:
{document_text}

Provide a concise summary that captures:
1. Main topics covered
2. Key concepts and features
3. Important procedures or steps
4. Technical details that would be useful for customer support

Keep the summary informative but concise (max 500 words).

SUMMARY:
"""
        return prompt.strip()