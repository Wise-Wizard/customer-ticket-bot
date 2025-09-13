# 🔧 Framework Documentation

## Table of Contents
- [Core Framework](#core-framework)
- [Technology Stack Deep Dive](#technology-stack-deep-dive)
- [Service Layer Architecture](#service-layer-architecture)
- [Data Flow & Processing](#data-flow--processing)
- [AI/ML Pipeline](#aiml-pipeline)
- [API Integration](#api-integration)
- [Performance Optimization](#performance-optimization)
- [Error Handling & Resilience](#error-handling--resilience)

## Core Framework

### 🏗️ Layered Architecture Pattern

The Customer Support Copilot follows a clean layered architecture to ensure maintainability, testability, and scalability:

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                       │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────────┐│
│  │  Dashboard  │ │ Interactive │ │      Analytics          ││
│  │    View     │ │    Agent    │ │       View              ││
│  └─────────────┘ └─────────────┘ └─────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────┐
│                    BUSINESS LOGIC LAYER                     │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────────┐│
│  │Ticket       │ │Classification│ │    RAG Service          ││
│  │Processor    │ │   Service    │ │                         ││
│  └─────────────┘ └─────────────┘ └─────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────┐
│                    DATA ACCESS LAYER                        │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────────┐│
│  │  Gemini     │ │   Vector    │ │    Knowledge            ││
│  │  Client     │ │   Store     │ │      Base               ││
│  └─────────────┘ └─────────────┘ └─────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

### 📊 Component Interaction Matrix

| Component | Streamlit UI | Ticket Processor | Classification | RAG Service | Gemini Client |
|-----------|--------------|------------------|----------------|-------------|---------------|
| **Streamlit UI** | - | Orchestrates | Direct calls | Direct calls | - |
| **Ticket Processor** | Provides data | - | Uses | Uses | - |
| **Classification** | - | Used by | - | - | Depends on |
| **RAG Service** | - | Used by | - | - | Depends on |
| **Gemini Client** | - | - | Used by | Used by | - |

## Technology Stack Deep Dive

### 🖥️ Frontend Framework: Streamlit

**Why Streamlit?**
- **Rapid Prototyping**: From concept to working UI in hours
- **Python-Native**: No context switching between languages
- **Built-in Caching**: Automatic performance optimization
- **Component Ecosystem**: Rich widget library for data apps

**Key Streamlit Features Used:**

```python
# Session State Management
st.session_state['processed_tickets'] = data

# Caching for Performance
@st.cache_data(ttl=3600)
def process_tickets_bulk(_self):
    # Expensive operations cached

# Multi-column Layouts
col1, col2, col3 = st.columns([1, 2, 1])

# Progress Tracking
progress = st.progress(0)
status = st.empty()

# Interactive Widgets
selected = st.multiselect("Filter", options)
```

### 🤖 AI Framework: Google Gemini

**Model Selection Rationale:**

| Aspect | Gemini 1.5 Flash | Alternatives | Decision |
|--------|------------------|--------------|----------|
| **Classification** | Fast, structured output | GPT-4, Claude | ✅ Cost-effective |
| **Text Generation** | Good quality, reliable | GPT-4 | ✅ Balanced performance |
| **Embeddings** | text-embedding-004 | OpenAI embeddings | ✅ Integrated ecosystem |
| **Rate Limits** | Generous free tier | Varies | ✅ Development friendly |

**API Integration Pattern:**

```python
class GeminiClient:
    def __init__(self):
        self.retry_config = RetryConfig(
            max_attempts=3,
            backoff_strategy="exponential",
            base_delay=1.0
        )
    
    @retry_on_failure
    def generate_text_sync(self, prompt, **kwargs):
        # Robust API calling with fallbacks
        
    def health_check(self):
        # Proactive connectivity monitoring
```

### 📊 Data Processing Framework

**Data Models with Pydantic:**

```python
@dataclass
class ProcessedTicket:
    ticket: Ticket
    classification: ClassificationResult  
    rag_response: Optional[RAGResponse]
    processing_time: float
    
    # Automatic validation and serialization
    
@dataclass  
class ClassificationResult:
    topic_tags: List[str]
    sentiment: str
    priority: str
    confidence_scores: Dict[str, float]
```

**Benefits:**
- **Type Safety**: Compile-time error detection
- **Validation**: Automatic data validation
- **Serialization**: JSON conversion built-in
- **Documentation**: Self-documenting code

## Service Layer Architecture

### 🔄 Service Interaction Patterns

#### 1. **Ticket Processor (Orchestrator)**
```python
class TicketProcessor:
    def process_single_ticket(self, ticket: Ticket) -> ProcessedTicket:
        # 1. Classify ticket
        classification = self.classification_service.classify(ticket)
        
        # 2. Determine processing path
        if self.should_use_rag(classification.topic_tags):
            rag_response = self.rag_service.generate_response(
                ticket.combined_text, classification.topic_tags[0]
            )
        else:
            rag_response = None
            
        # 3. Create result
        return ProcessedTicket(...)
```

#### 2. **Classification Service (Specialized AI)**
```python
class ClassificationService:
    def classify(self, ticket: Ticket) -> ClassificationResult:
        # 1. Prepare prompt
        prompt = PromptTemplates.classification_prompt(ticket.combined_text)
        
        # 2. Call AI
        response = self.gemini_client.generate_text_sync(prompt)
        
        # 3. Parse and validate
        return self._parse_classification(response)
```

#### 3. **RAG Service (Knowledge-Powered)**
```python
class RAGService:
    def generate_response(self, query: str, topic: str) -> RAGResponse:
        # 1. Ensure knowledge base loaded
        self.load_knowledge_base()
        
        # 2. Generate query embedding  
        query_embedding = self.gemini_client.generate_query_embedding(query)
        
        # 3. Similarity search
        similar_chunks = self.vector_store.similarity_search(query_embedding)
        
        # 4. Generate contextual response
        context = [chunk.content for chunk, score in similar_chunks]
        response = self._generate_rag_response(query, context, topic)
        
        return response
```

## Data Flow & Processing

### 📋 Ticket Processing Pipeline

```mermaid
graph TD
    A[Raw Ticket] --> B[Input Validation]
    B --> C[Text Preprocessing] 
    C --> D[AI Classification]
    D --> E{Topic Routing}
    E -->|RAG Topics| F[Knowledge Retrieval]
    E -->|Routing Topics| G[Routing Message]
    F --> H[Context Assembly]
    H --> I[Response Generation]
    G --> J[Final Response]
    I --> J
    J --> K[Result Assembly]
    K --> L[UI Display]
```

### 🔄 Processing States

| State | Description | Duration | Caching |
|-------|-------------|----------|---------|
| **Input** | Ticket received, validated | <1s | No |
| **Classification** | AI analysis of topic/sentiment/priority | 2-4s | Yes (1hr) |
| **Retrieval** | Knowledge base search | <1s | Yes (session) |
| **Generation** | AI response creation | 3-8s | Yes (1hr) |
| **Assembly** | Result compilation | <1s | No |

### 💾 Caching Strategy

**Multi-Level Caching Architecture:**

```python
# Level 1: Streamlit Session Cache
@st.cache_data(ttl=3600)
def process_tickets_bulk():
    # Expensive bulk operations

# Level 2: Service-Level Cache  
class ClassificationService:
    def __init__(self):
        self.cache = TTLCache(maxsize=1000, ttl=3600)
        
    def classify(self, ticket):
        cache_key = hash(ticket.combined_text)
        if cache_key in self.cache:
            return self.cache[cache_key]
        # ... processing
        
# Level 3: Vector Store Cache
class VectorStore:
    def similarity_search(self, embedding, top_k=5):
        # In-memory similarity computation
        # Results cached in embedding vectors
```

## AI/ML Pipeline

### 🧠 Prompt Engineering Framework

**Template-Based Approach:**

```python
class PromptTemplates:
    @staticmethod
    def classification_prompt(ticket_text: str) -> str:
        return f"""
        You are an expert customer support classifier for Atlan.
        
        CRITICAL: Pay attention to priority classification rules:
        - P0 (High): {Config.P0_INDICATORS}
        - P1 (Medium): {Config.P1_INDICATORS}  
        - P2 (Low): {Config.P2_INDICATORS}
        
        TICKET: {ticket_text}
        
        RESPONSE FORMAT (JSON only):
        {{"topic_tags": [...], "sentiment": "...", "priority": "..."}}
        """
```

**Prompt Optimization Techniques:**
- **Few-Shot Learning**: Examples in prompts
- **Chain-of-Thought**: Step-by-step reasoning
- **Format Constraints**: Strict JSON output requirements
- **Domain Context**: Atlan-specific terminology

### 🔍 RAG Pipeline Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Query     │───▶│ Embedding   │───▶│ Vector      │
│ Processing  │    │ Generation  │    │ Search      │
└─────────────┘    └─────────────┘    └─────────────┘
                                             │
┌─────────────┐    ┌─────────────┐    ┌─────▼─────┐
│  Response   │◄───│ Context     │◄───│ Knowledge │
│ Generation  │    │ Assembly    │    │ Retrieval │
└─────────────┘    └─────────────┘    └─────────────┘
```

**Knowledge Base Construction:**

```python
def create_knowledge_base():
    # 1. Document Collection
    documents = get_enhanced_knowledge_base()  # Curated content
    
    # 2. Chunking Strategy
    chunks = []
    for doc in documents:
        # Paragraph-based chunking with overlap
        doc_chunks = chunk_document(
            doc, 
            chunk_size=1000, 
            overlap=200
        )
        chunks.extend(doc_chunks)
    
    # 3. Embedding Generation
    embeddings = []
    for chunk in chunks:
        embedding = gemini_client.generate_query_embedding(chunk.content)
        embeddings.append(embedding)
    
    # 4. Vector Store Creation
    vector_store = VectorStore(chunks, embeddings)
    return vector_store
```

### 📊 Quality Metrics & Monitoring

**Classification Quality:**
```python
def evaluate_classification_quality(results):
    metrics = {
        'topic_accuracy': calculate_topic_accuracy(results),
        'sentiment_accuracy': calculate_sentiment_accuracy(results), 
        'priority_distribution': analyze_priority_distribution(results),
        'confidence_scores': analyze_confidence_scores(results)
    }
    return metrics
```

**RAG Quality:**
```python
def evaluate_rag_quality(responses):
    metrics = {
        'relevance_score': calculate_relevance(responses),
        'source_citation_rate': check_citations(responses),
        'response_completeness': measure_completeness(responses),
        'factual_accuracy': verify_facts(responses)
    }
    return metrics
```

## API Integration

### 🔌 Gemini API Client Design

**Connection Management:**
```python
class GeminiClient:
    def __init__(self):
        self.api_key = Config.GEMINI_API_KEY
        self.rate_limiter = RateLimiter(requests_per_minute=60)
        self.circuit_breaker = CircuitBreaker(failure_threshold=5)
        
    @circuit_breaker
    @rate_limiter  
    @retry(max_attempts=3)
    def _make_request(self, endpoint, payload):
        # Robust API calling with multiple protection layers
```

**Error Handling Hierarchy:**
1. **Network Errors**: Retry with exponential backoff
2. **Rate Limiting**: Automatic throttling and queuing
3. **API Errors**: Graceful degradation to fallbacks
4. **Model Errors**: Alternative model selection
5. **Content Policy**: Safe content filtering

### 🔄 Request Flow Management

```python
async def process_request_batch(tickets):
    # Semaphore for concurrent request limiting
    semaphore = asyncio.Semaphore(Config.MAX_CONCURRENT_REQUESTS)
    
    async def process_single(ticket):
        async with semaphore:
            return await classify_ticket(ticket)
    
    # Process with controlled concurrency
    results = await asyncio.gather(*[
        process_single(ticket) for ticket in tickets
    ])
    
    return results
```

## Performance Optimization

### ⚡ Performance Strategies

**1. Caching Layers**
- **L1: Browser Cache** - Static assets
- **L2: Streamlit Cache** - Component state
- **L3: Application Cache** - Processing results  
- **L4: Vector Cache** - Embedding computations

**2. Async Processing**
```python
# Non-blocking UI updates
def process_tickets_with_progress():
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for i, ticket in enumerate(tickets):
        result = process_ticket(ticket)
        
        # Update UI without blocking
        progress_bar.progress((i + 1) / len(tickets))
        status_text.text(f"Processing ticket {i+1}/{len(tickets)}")
        
        yield result
```

**3. Memory Management**
```python
# Efficient vector storage
class VectorStore:
    def __init__(self):
        self.embeddings = None  # Lazy loading
        self.chunks = []
        
    def similarity_search(self, query_embedding, top_k=5):
        # Use numpy for efficient computation
        similarities = np.dot(self.embeddings, query_embedding)
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        return [(self.chunks[i], similarities[i]) for i in top_indices]
```

### 📊 Performance Monitoring

**Real-time Metrics Collection:**
```python
class PerformanceMonitor:
    def __init__(self):
        self.metrics = defaultdict(list)
        
    @contextmanager
    def measure_time(self, operation_name):
        start_time = time.time()
        try:
            yield
        finally:
            duration = time.time() - start_time
            self.metrics[operation_name].append(duration)
            
    def get_stats(self):
        stats = {}
        for operation, times in self.metrics.items():
            stats[operation] = {
                'avg': np.mean(times),
                'p95': np.percentile(times, 95),
                'count': len(times)
            }
        return stats
```

## Error Handling & Resilience

### 🛡️ Resilience Patterns

**1. Circuit Breaker Pattern**
```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.last_failure_time = None
        self.state = 'CLOSED'  # CLOSED, OPEN, HALF_OPEN
        
    def call(self, func, *args, **kwargs):
        if self.state == 'OPEN':
            if self._should_attempt_reset():
                self.state = 'HALF_OPEN'
            else:
                raise CircuitOpenException()
                
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise e
```

**2. Graceful Degradation**
```python
def classify_ticket_with_fallback(ticket):
    try:
        # Primary: AI-based classification
        return ai_classify(ticket)
    except AIServiceException:
        logger.warning("AI service unavailable, using keyword fallback")
        # Secondary: Keyword-based classification  
        return keyword_classify(ticket)
    except Exception as e:
        logger.error(f"All classification methods failed: {e}")
        # Tertiary: Default classification
        return default_classify(ticket)
```

**3. Health Check System**
```python
class HealthChecker:
    def __init__(self):
        self.checks = {
            'gemini_api': self._check_gemini_api,
            'vector_store': self._check_vector_store,
            'knowledge_base': self._check_knowledge_base
        }
        
    def run_health_checks(self):
        results = {}
        for name, check_func in self.checks.items():
            try:
                results[name] = check_func()
            except Exception as e:
                results[name] = {'status': 'UNHEALTHY', 'error': str(e)}
                
        return results
```

### 🚨 Error Recovery Strategies

**Automatic Recovery:**
```python
def auto_recovery_wrapper(func):
    def wrapper(*args, **kwargs):
        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                return func(*args, **kwargs)
            except RecoverableException as e:
                if attempt == max_attempts - 1:
                    raise e
                    
                # Recovery actions
                clear_cache()
                reinitialize_connections()
                time.sleep(2 ** attempt)  # Exponential backoff
                
        raise MaxAttemptsExceededException()
    return wrapper
```

**User Experience During Failures:**
```python
def display_error_with_guidance(error_type, context):
    if error_type == 'API_TIMEOUT':
        st.error("🔄 Service temporarily unavailable. Retrying...")
        st.info("💡 **What's happening**: The AI service is experiencing high load.")
        
    elif error_type == 'INVALID_INPUT':
        st.warning("⚠️ Please check your input and try again.")
        st.info("💡 **Tip**: Make sure your ticket has both subject and description.")
        
    elif error_type == 'RATE_LIMIT':
        st.warning("⏱️ Processing limit reached. Please wait a moment.")
        st.progress(get_rate_limit_progress())
```

---

This framework documentation provides the technical foundation for understanding, maintaining, and extending the Customer Support Copilot system. Each component is designed for reliability, performance, and scalability while maintaining clean separation of concerns.