# 🏗️ System Architecture Documentation

## Table of Contents
- [System Overview](#system-overview)
- [Architectural Principles](#architectural-principles)
- [Component Architecture](#component-architecture)
- [Data Architecture](#data-architecture)
- [AI/ML Architecture](#aiml-architecture)
- [Security Architecture](#security-architecture)
- [Scalability & Performance](#scalability--performance)
- [Deployment Architecture](#deployment-architecture)

## System Overview

### 🎯 High-Level Architecture

The Customer Support Copilot implements a **layered, service-oriented architecture** designed for maintainability, scalability, and intelligent automation.

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI[Streamlit Web Interface]
        Dashboard[Classification Dashboard]
        Interactive[Interactive AI Agent]
        Analytics[Analytics Dashboard]
    end
    
    subgraph "Application Layer"
        TP[Ticket Processor]
        CS[Classification Service]  
        RS[RAG Service]
        GC[Gemini Client]
    end
    
    subgraph "Data Layer"
        VS[Vector Store]
        KB[Knowledge Base]
        Cache[Application Cache]
        Logs[Logging System]
    end
    
    subgraph "External Services"
        GAPI[Google Gemini API]
        EAPI[Text Embedding API]
    end
    
    UI --> TP
    Dashboard --> TP
    Interactive --> CS
    Interactive --> RS
    Analytics --> TP
    
    TP --> CS
    TP --> RS
    CS --> GC
    RS --> GC
    RS --> VS
    
    VS --> KB
    GC --> GAPI
    GC --> EAPI
    
    TP --> Cache
    CS --> Logs
    RS --> Logs
```

### 🔍 Architecture at a Glance

| Layer | Components | Responsibility | Technology |
|-------|------------|----------------|------------|
| **Presentation** | Streamlit UI, Dashboard Views | User interaction, visualization | Streamlit, Python |
| **Business Logic** | Services, Processors | Core application logic | Python, OOP patterns |
| **Data Access** | Vector Store, Caches | Data persistence, retrieval | NumPy, In-memory |
| **Integration** | API Clients, Connectors | External service communication | HTTP, REST APIs |

## Architectural Principles

### 🏛️ Core Design Principles

#### 1. **Separation of Concerns**
```
┌─────────────────────────────────────────────────────┐
│                 PRESENTATION                        │
│  • User Interface Logic                            │
│  • View State Management                           │
│  • User Interaction Handling                      │
└─────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────┐
│               BUSINESS LOGIC                        │
│  • Ticket Classification Logic                    │
│  • RAG Response Generation                         │
│  • Business Rules & Validation                    │
└─────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────┐
│                DATA ACCESS                          │
│  • API Communication                              │
│  • Vector Storage Operations                      │
│  • Caching & Persistence                         │
└─────────────────────────────────────────────────────┘
```

#### 2. **Dependency Injection & Inversion**
```python
# High-level modules don't depend on low-level modules
class TicketProcessor:
    def __init__(self, 
                 classification_service: ClassificationService,
                 rag_service: RAGService):
        self.classification_service = classification_service
        self.rag_service = rag_service
        # Dependencies injected, not created internally
```

#### 3. **Single Responsibility Principle**
- **ClassificationService**: Only handles ticket classification
- **RAGService**: Only manages knowledge-based responses  
- **GeminiClient**: Only handles API communication
- **TicketProcessor**: Only orchestrates the workflow

#### 4. **Open/Closed Principle**
```python
# Services are open for extension, closed for modification
class BaseClassificationService:
    def classify(self, ticket: Ticket) -> ClassificationResult:
        raise NotImplementedError
        
class GeminiClassificationService(BaseClassificationService):
    def classify(self, ticket: Ticket) -> ClassificationResult:
        # Gemini-specific implementation
        
class OpenAIClassificationService(BaseClassificationService):  
    def classify(self, ticket: Ticket) -> ClassificationResult:
        # OpenAI-specific implementation
```

### 🔧 Design Patterns Applied

#### 1. **Strategy Pattern** - AI Model Selection
```python
class AIModelStrategy:
    def generate_response(self, prompt: str) -> str:
        raise NotImplementedError

class GeminiStrategy(AIModelStrategy):
    def generate_response(self, prompt: str) -> str:
        return self.gemini_client.generate_text_sync(prompt)

class ClassificationService:
    def __init__(self, strategy: AIModelStrategy):
        self.strategy = strategy
```

#### 2. **Observer Pattern** - Progress Tracking
```python
class ProgressObserver:
    def update(self, progress: float, status: str):
        raise NotImplementedError

class StreamlitProgressObserver(ProgressObserver):
    def update(self, progress: float, status: str):
        self.progress_bar.progress(progress)
        self.status_text.text(status)
```

#### 3. **Factory Pattern** - Service Creation
```python
class ServiceFactory:
    @staticmethod
    def create_classification_service() -> ClassificationService:
        gemini_client = GeminiClient()
        return ClassificationService(gemini_client)
    
    @staticmethod  
    def create_rag_service() -> RAGService:
        gemini_client = GeminiClient()
        return RAGService(gemini_client)
```

#### 4. **Decorator Pattern** - Cross-cutting Concerns
```python
@retry_on_failure(max_attempts=3)
@log_execution_time
@cache_result(ttl=3600)
def classify_ticket(self, ticket: Ticket) -> ClassificationResult:
    # Core business logic
    pass
```

## Component Architecture

### 🧩 Core Components Deep Dive

#### 1. **Ticket Processor** (Orchestrator)
```python
class TicketProcessor:
    """
    Central orchestrator managing the complete ticket processing pipeline.
    Coordinates between classification, RAG, and response generation services.
    """
    
    def __init__(self):
        # Service dependencies
        self.classification_service = ClassificationService()
        self.rag_service = RAGService()
        self.data_processor = DataProcessor()
        
        # Performance tracking
        self.performance_monitor = PerformanceMonitor()
        
        # Caching layer
        self._cache = TTLCache(maxsize=1000, ttl=3600)
    
    def process_single_ticket(self, ticket: Ticket) -> ProcessedTicket:
        """Process individual ticket through complete pipeline"""
        
    def process_tickets_bulk(self, tickets: List[Ticket]) -> List[ProcessedTicket]:
        """Batch process multiple tickets with optimization"""
```

**Key Responsibilities:**
- Workflow orchestration
- Performance monitoring  
- Caching coordination
- Error handling and recovery

#### 2. **Classification Service** (AI Specialist)
```python
class ClassificationService:
    """
    Specialized service for AI-powered ticket classification.
    Handles topic tagging, sentiment analysis, and priority detection.
    """
    
    def __init__(self, gemini_client: GeminiClient):
        self.gemini_client = gemini_client
        self.prompt_template = PromptTemplates.classification_prompt
        
        # Classification configuration
        self.topic_tags = Config.TOPIC_TAGS
        self.sentiment_categories = Config.SENTIMENT_CATEGORIES
        self.priority_levels = Config.PRIORITY_LEVELS
    
    def classify(self, ticket: Ticket) -> ClassificationResult:
        """Main classification method with validation and fallbacks"""
        
    def _validate_classification(self, result: dict) -> ClassificationResult:
        """Ensure classification results meet business rules"""
```

**Architecture Benefits:**
- Single source of truth for classification logic
- Configurable business rules
- Validation and fallback mechanisms
- Performance optimization through caching

#### 3. **RAG Service** (Knowledge Engine)
```python
class RAGService:
    """
    Retrieval-Augmented Generation service providing knowledge-based responses.
    Manages vector store, embedding generation, and contextual response creation.
    """
    
    def __init__(self, gemini_client: GeminiClient):
        self.gemini_client = gemini_client
        self.vector_store = VectorStore()
        self.knowledge_base_loaded = False
        
        # RAG configuration
        self.chunk_size = 1000
        self.chunk_overlap = 200
        self.similarity_threshold = 0.7
    
    def generate_response(self, query: str, topic: str) -> RAGResponse:
        """Generate knowledge-based response with source citations"""
        
    def load_knowledge_base(self) -> bool:
        """Initialize and populate vector store with knowledge base"""
```

**Architecture Advantages:**
- Modular knowledge management
- Configurable retrieval parameters
- Source attribution and traceability
- Performance-optimized vector operations

### 🔗 Inter-Component Communication

#### **Request Flow Architecture**
```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│ Streamlit   │────▶│   Ticket    │────▶│Classification│
│     UI      │     │ Processor   │     │   Service   │
└─────────────┘     └─────────────┘     └─────────────┘
       │                    │                   │
       │                    ▼                   ▼
       │            ┌─────────────┐     ┌─────────────┐
       │            │    RAG      │◄────│   Gemini    │
       │            │  Service    │     │   Client    │
       │            └─────────────┘     └─────────────┘
       │                    │                   │
       ▼                    ▼                   ▼
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│ Response    │◄────│   Vector    │     │ External    │
│ Display     │     │   Store     │     │   APIs      │
└─────────────┘     └─────────────┘     └─────────────┘
```

#### **Event-Driven Communication**
```python
# Publisher-Subscriber for progress updates
class EventBus:
    def __init__(self):
        self.subscribers = defaultdict(list)
    
    def subscribe(self, event_type: str, callback: Callable):
        self.subscribers[event_type].append(callback)
    
    def publish(self, event_type: str, data: Any):
        for callback in self.subscribers[event_type]:
            callback(data)

# Usage in services
event_bus.publish('classification_completed', {
    'ticket_id': ticket.id,
    'classification': result,
    'processing_time': elapsed_time
})
```

## Data Architecture

### 📊 Data Flow Architecture

```mermaid
graph LR
    subgraph "Data Input"
        JSON[Sample Tickets JSON]
        User[User Input Forms]
    end
    
    subgraph "Data Processing"
        Valid[Validation Layer]
        Transform[Data Transformation]
        Enrich[Data Enrichment]
    end
    
    subgraph "Data Storage"
        Memory[In-Memory Cache]
        Session[Session State]
        Vector[Vector Store]
    end
    
    subgraph "Data Output"
        UI[UI Components]
        Export[CSV Export]
        Logs[Log Files]
    end
    
    JSON --> Valid
    User --> Valid
    Valid --> Transform
    Transform --> Enrich
    Enrich --> Memory
    Enrich --> Session
    Enrich --> Vector
    Memory --> UI
    Session --> UI
    Vector --> UI
    UI --> Export
    Enrich --> Logs
```

### 🗃️ Data Model Architecture

#### **Core Data Models**
```python
# Hierarchical data model structure
@dataclass
class Ticket:
    """Base ticket representation"""
    id: str
    subject: str
    body: str
    timestamp: datetime
    
    @property
    def combined_text(self) -> str:
        return f"{self.subject}\n\n{self.body}"

@dataclass  
class ClassificationResult:
    """AI classification output"""
    topic_tags: List[str]
    sentiment: str
    priority: str
    confidence_scores: Dict[str, float]
    reasoning: str
    
@dataclass
class RAGResponse:
    """Knowledge-based response"""
    answer: str
    sources: List[str]
    confidence: float
    retrieved_chunks: List[str]
    query: str
    topic: str

@dataclass
class ProcessedTicket:
    """Complete processing result"""
    ticket: Ticket
    classification: ClassificationResult
    rag_response: Optional[RAGResponse]
    processing_time: float
    timestamp: datetime
```

#### **Data Validation Architecture**
```python
class DataValidator:
    """Centralized data validation with business rules"""
    
    @staticmethod
    def validate_ticket(ticket: Ticket) -> ValidationResult:
        errors = []
        
        # Required field validation
        if not ticket.subject.strip():
            errors.append("Subject is required")
        if not ticket.body.strip():
            errors.append("Body is required")
            
        # Business rule validation
        if len(ticket.combined_text) > Config.MAX_TICKET_LENGTH:
            errors.append("Ticket exceeds maximum length")
            
        return ValidationResult(is_valid=len(errors)==0, errors=errors)
    
    @staticmethod
    def validate_classification(result: dict) -> ValidationResult:
        """Validate AI classification output against business rules"""
```

### 💾 Storage Architecture

#### **Multi-Tier Storage Strategy**
```python
class StorageManager:
    """Manages different storage tiers for optimal performance"""
    
    def __init__(self):
        # Tier 1: Hot data (frequent access)
        self.memory_cache = LRUCache(maxsize=1000)
        
        # Tier 2: Warm data (session-based)
        self.session_store = SessionStore()
        
        # Tier 3: Cold data (persistent logs)
        self.log_store = FileStore("logs/")
        
        # Tier 4: Vector data (specialized storage)
        self.vector_store = VectorStore()
    
    def store_processed_ticket(self, ticket: ProcessedTicket):
        # Multi-tier storage decision
        if self._is_frequently_accessed(ticket):
            self.memory_cache[ticket.ticket.id] = ticket
        
        self.session_store.store(ticket)
        self.log_store.append(ticket)
```

## AI/ML Architecture

### 🤖 Machine Learning Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        Text[Text Input]
        Preprocess[Text Preprocessing]
        Tokenize[Tokenization]
    end
    
    subgraph "AI Model Layer"
        Classify[Classification Model]
        Embed[Embedding Model]
        Generate[Generation Model]
    end
    
    subgraph "Knowledge Management"
        KB[Knowledge Base]
        Chunk[Document Chunking]
        Index[Vector Indexing]
        Retrieve[Similarity Retrieval]
    end
    
    subgraph "Response Generation"
        Context[Context Assembly]
        Template[Prompt Templates]
        Response[Response Generation]
        Validate[Output Validation]
    end
    
    Text --> Preprocess
    Preprocess --> Tokenize
    Tokenize --> Classify
    Tokenize --> Embed
    
    KB --> Chunk
    Chunk --> Index
    Embed --> Retrieve
    Index --> Retrieve
    
    Classify --> Context
    Retrieve --> Context
    Context --> Template
    Template --> Generate
    Generate --> Response
    Response --> Validate
```

### 🧠 AI Service Architecture

#### **Model Abstraction Layer**
```python
class AIModelInterface:
    """Abstract interface for different AI models"""
    
    def classify_text(self, text: str) -> ClassificationResult:
        raise NotImplementedError
        
    def generate_embedding(self, text: str) -> List[float]:
        raise NotImplementedError
        
    def generate_response(self, prompt: str, **kwargs) -> str:
        raise NotImplementedError

class GeminiAIModel(AIModelInterface):
    """Google Gemini implementation"""
    
    def __init__(self, api_key: str):
        self.client = GeminiClient(api_key)
        
    def classify_text(self, text: str) -> ClassificationResult:
        prompt = PromptTemplates.classification_prompt(text)
        response = self.client.generate_text_sync(prompt)
        return self._parse_classification(response)

# Easy model switching
class AIModelFactory:
    @staticmethod
    def create_model(model_type: str) -> AIModelInterface:
        if model_type == "gemini":
            return GeminiAIModel(Config.GEMINI_API_KEY)
        elif model_type == "openai":
            return OpenAIModel(Config.OPENAI_API_KEY)
```

#### **Prompt Management Architecture**
```python
class PromptManager:
    """Centralized prompt template management with versioning"""
    
    def __init__(self):
        self.templates = {
            "classification_v1": self._load_template("classification_v1.txt"),
            "classification_v2": self._load_template("classification_v2.txt"),
            "rag_response_v1": self._load_template("rag_response_v1.txt"),
        }
        
        # A/B testing configuration
        self.active_versions = {
            "classification": "classification_v2",
            "rag_response": "rag_response_v1"
        }
    
    def get_prompt(self, prompt_type: str, **kwargs) -> str:
        template_key = self.active_versions[prompt_type]
        template = self.templates[template_key]
        return template.format(**kwargs)
        
    def test_prompt_version(self, prompt_type: str, version: str):
        """A/B testing support"""
        self.active_versions[prompt_type] = version
```

### 🔍 Vector Store Architecture

#### **High-Performance Vector Operations**
```python
class OptimizedVectorStore:
    """High-performance vector store with advanced indexing"""
    
    def __init__(self):
        self.embeddings = None  # Lazy loaded
        self.chunks = []
        self.index = None  # Pre-computed similarity index
        
        # Performance optimization
        self._similarity_cache = LRUCache(maxsize=10000)
        self._batch_size = 1000
    
    def add_chunks(self, chunks: List[Chunk]):
        """Optimized batch insertion with indexing"""
        self.chunks.extend(chunks)
        
        # Batch embedding extraction
        embeddings = np.array([chunk.embedding for chunk in chunks])
        
        if self.embeddings is None:
            self.embeddings = embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, embeddings])
        
        # Rebuild index for fast similarity search
        self._rebuild_similarity_index()
    
    @lru_cache(maxsize=1000)
    def similarity_search(self, query_embedding: tuple, top_k: int = 5):
        """Cached similarity search with optimized computation"""
        query_vector = np.array(query_embedding)
        
        # Compute cosine similarity efficiently
        similarities = np.dot(self.embeddings, query_vector) / (
            np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(query_vector)
        )
        
        # Get top k most similar
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            chunk = self.chunks[idx]
            score = float(similarities[idx])
            results.append((chunk, score))
            
        return results
```

## Security Architecture

### 🔒 Security Layers

```
┌─────────────────────────────────────────────────────┐
│                INPUT VALIDATION                     │
│  • Data Sanitization                              │
│  • Input Length Limits                            │
│  • Injection Attack Prevention                    │
└─────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────┐
│              AUTHENTICATION                         │
│  • API Key Management                              │
│  • Environment Variable Protection                │
│  • Secure Configuration                           │
└─────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────┐
│                 AUTHORIZATION                       │
│  • Rate Limiting                                   │
│  • Request Quotas                                  │
│  • Resource Access Control                        │
└─────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────┐
│               DATA PROTECTION                       │
│  • In-Memory Data Handling                        │
│  • Secure API Communication                       │
│  • Logging Data Sanitization                      │
└─────────────────────────────────────────────────────┘
```

#### **Security Implementation**
```python
class SecurityManager:
    """Centralized security controls and validations"""
    
    def __init__(self):
        self.rate_limiter = RateLimiter(
            requests_per_minute=Config.RATE_LIMIT_RPM,
            burst_size=Config.RATE_LIMIT_BURST
        )
        
        self.input_validator = InputValidator(
            max_length=Config.MAX_INPUT_LENGTH,
            allowed_chars=Config.ALLOWED_CHARACTERS
        )
    
    def validate_and_sanitize_input(self, user_input: str) -> str:
        """Comprehensive input validation and sanitization"""
        # Length validation
        if len(user_input) > Config.MAX_INPUT_LENGTH:
            raise ValidationError("Input exceeds maximum length")
        
        # Content validation  
        if not self.input_validator.is_safe_content(user_input):
            raise SecurityError("Potentially unsafe content detected")
        
        # Sanitization
        sanitized = self._sanitize_html(user_input)
        sanitized = self._remove_special_chars(sanitized)
        
        return sanitized
    
    @rate_limit
    def process_request(self, request_data: dict):
        """Rate-limited request processing"""
        # Security checks passed, proceed with processing
```

#### **API Security Architecture**
```python
class SecureAPIClient:
    """Secure API client with comprehensive protection"""
    
    def __init__(self, api_key: str):
        # Secure credential management
        self.api_key = self._validate_api_key(api_key)
        
        # Request security configuration
        self.session = requests.Session()
        self.session.verify = True  # SSL verification
        self.session.timeout = Config.REQUEST_TIMEOUT
        
        # Security headers
        self.session.headers.update({
            'User-Agent': 'CustomerSupportCopilot/1.0',
            'X-Request-ID': str(uuid.uuid4()),
        })
    
    def make_secure_request(self, endpoint: str, payload: dict):
        """Secure API request with comprehensive error handling"""
        
        # Request sanitization
        sanitized_payload = self._sanitize_payload(payload)
        
        # Secure request execution
        try:
            response = self.session.post(
                endpoint,
                json=sanitized_payload,
                headers=self._get_auth_headers(),
                timeout=self.timeout
            )
            
            # Response validation
            self._validate_response(response)
            
            return response.json()
            
        except RequestException as e:
            logger.error(f"Secure request failed: {e}", exc_info=True)
            raise APISecurityError(f"Request failed: {e}")
```

## Scalability & Performance

### 📈 Scalability Architecture

#### **Horizontal Scaling Design**
```python
class ScalableProcessingEngine:
    """Processing engine designed for horizontal scaling"""
    
    def __init__(self, max_workers: int = None):
        self.max_workers = max_workers or Config.MAX_CONCURRENT_WORKERS
        self.executor = ThreadPoolExecutor(max_workers=self.max_workers)
        self.rate_limiter = RateLimiter(requests_per_second=Config.RPS_LIMIT)
        
    async def process_tickets_concurrent(self, tickets: List[Ticket]):
        """Concurrent processing with intelligent load balancing"""
        
        # Batch tickets for optimal processing
        batches = self._create_optimal_batches(tickets)
        
        # Process batches concurrently
        tasks = []
        for batch in batches:
            task = asyncio.create_task(self._process_batch(batch))
            tasks.append(task)
        
        # Collect results as they complete
        results = []
        for completed_task in asyncio.as_completed(tasks):
            batch_results = await completed_task
            results.extend(batch_results)
            
        return results
    
    def _create_optimal_batches(self, tickets: List[Ticket]) -> List[List[Ticket]]:
        """Intelligent batching based on content complexity"""
        batches = []
        current_batch = []
        current_complexity = 0
        
        for ticket in tickets:
            ticket_complexity = self._calculate_complexity(ticket)
            
            if (current_complexity + ticket_complexity > Config.MAX_BATCH_COMPLEXITY 
                or len(current_batch) >= Config.MAX_BATCH_SIZE):
                
                if current_batch:
                    batches.append(current_batch)
                    current_batch = [ticket]
                    current_complexity = ticket_complexity
            else:
                current_batch.append(ticket)
                current_complexity += ticket_complexity
                
        if current_batch:
            batches.append(current_batch)
            
        return batches
```

#### **Performance Monitoring Architecture**
```python
class PerformanceMonitor:
    """Comprehensive performance monitoring and optimization"""
    
    def __init__(self):
        self.metrics = {
            'request_latency': [],
            'throughput': [],
            'error_rate': [],
            'cache_hit_rate': [],
            'memory_usage': [],
            'api_response_time': []
        }
        
        self.alerting = AlertManager()
        
    @contextmanager
    def measure_operation(self, operation_name: str):
        """Context manager for operation performance measurement"""
        start_time = time.time()
        start_memory = self._get_memory_usage()
        
        try:
            yield
        finally:
            end_time = time.time()
            end_memory = self._get_memory_usage()
            
            # Record metrics
            latency = end_time - start_time
            memory_delta = end_memory - start_memory
            
            self._record_metric(f"{operation_name}_latency", latency)
            self._record_metric(f"{operation_name}_memory", memory_delta)
            
            # Performance alerting
            if latency > Config.PERFORMANCE_THRESHOLD:
                self.alerting.send_alert(
                    f"High latency detected: {operation_name} took {latency:.2f}s"
                )
    
    def get_performance_dashboard(self) -> dict:
        """Generate performance dashboard data"""
        return {
            'avg_response_time': np.mean(self.metrics['request_latency']),
            'p95_response_time': np.percentile(self.metrics['request_latency'], 95),
            'throughput_rps': len(self.metrics['request_latency']) / 60,  # requests per minute
            'error_rate': self._calculate_error_rate(),
            'cache_efficiency': np.mean(self.metrics['cache_hit_rate']),
            'system_health': self._calculate_health_score()
        }
```

### ⚡ Performance Optimization Strategies

#### **1. Intelligent Caching**
```python
class IntelligentCache:
    """Multi-level cache with smart eviction and prefetching"""
    
    def __init__(self):
        # L1: Hot data (frequently accessed)
        self.hot_cache = LRUCache(maxsize=1000, ttl=300)  # 5 minutes
        
        # L2: Warm data (recently accessed)  
        self.warm_cache = LRUCache(maxsize=5000, ttl=1800)  # 30 minutes
        
        # L3: Cold data (infrequently accessed)
        self.cold_cache = LRUCache(maxsize=10000, ttl=3600)  # 1 hour
        
        # Cache analytics
        self.hit_counter = Counter()
        self.miss_counter = Counter()
        
    def get(self, key: str) -> Any:
        """Smart cache retrieval with promotion"""
        
        # Check hot cache first
        if key in self.hot_cache:
            self.hit_counter['hot'] += 1
            return self.hot_cache[key]
            
        # Check warm cache  
        if key in self.warm_cache:
            self.hit_counter['warm'] += 1
            value = self.warm_cache[key]
            # Promote to hot cache if frequently accessed
            if self._should_promote_to_hot(key):
                self.hot_cache[key] = value
            return value
            
        # Check cold cache
        if key in self.cold_cache:
            self.hit_counter['cold'] += 1
            value = self.cold_cache[key]
            # Promote to warm cache
            self.warm_cache[key] = value
            return value
            
        # Cache miss
        self.miss_counter[self._determine_cache_level(key)] += 1
        return None
        
    def prefetch_related(self, key: str):
        """Intelligent prefetching of related data"""
        related_keys = self._find_related_keys(key)
        for related_key in related_keys:
            if related_key not in self.hot_cache:
                # Async prefetch
                asyncio.create_task(self._async_prefetch(related_key))
```

#### **2. Resource Pool Management**
```python
class ResourcePoolManager:
    """Manages pools of expensive resources (connections, models, etc.)"""
    
    def __init__(self):
        self.connection_pool = ConnectionPool(
            max_size=Config.MAX_CONNECTIONS,
            timeout=Config.CONNECTION_TIMEOUT
        )
        
        self.model_pool = ModelPool(
            model_instances=Config.MODEL_INSTANCES,
            warmup=True
        )
        
    @contextmanager
    def get_connection(self):
        """Connection pool with automatic cleanup"""
        conn = None
        try:
            conn = self.connection_pool.acquire(timeout=30)
            yield conn
        finally:
            if conn:
                self.connection_pool.release(conn)
    
    @contextmanager  
    def get_model_instance(self):
        """Model instance pool for concurrent processing"""
        model = None
        try:
            model = self.model_pool.acquire()
            yield model
        finally:
            if model:
                self.model_pool.release(model)
```

## Deployment Architecture

### 🚀 Deployment Strategies

#### **Development Environment**
```yaml
# docker-compose.dev.yml
version: '3.8'
services:
  app:
    build: 
      context: .
      dockerfile: Dockerfile.dev
    ports:
      - "8501:8501"
    environment:
      - STREAMLIT_SERVER_HEADLESS=false
      - STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
    volumes:
      - ./:/app
      - ./logs:/app/logs
    depends_on:
      - redis
      
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
      
volumes:
  redis_data:
```

#### **Production Environment**
```yaml
# docker-compose.prod.yml  
version: '3.8'
services:
  app:
    build:
      context: .
      dockerfile: Dockerfile.prod
    ports:
      - "80:8501"
    environment:
      - STREAMLIT_SERVER_HEADLESS=true
      - STREAMLIT_SERVER_PORT=8501
      - STREAMLIT_SERVER_ADDRESS=0.0.0.0
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8501/healthz"]
      interval: 30s
      timeout: 10s
      retries: 3
      
  nginx:
    image: nginx:alpine
    ports:
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/ssl
    depends_on:
      - app
```

#### **Cloud-Native Architecture**
```yaml
# kubernetes/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: customer-support-copilot
spec:
  replicas: 3
  selector:
    matchLabels:
      app: customer-support-copilot
  template:
    metadata:
      labels:
        app: customer-support-copilot
    spec:
      containers:
      - name: app
        image: customer-support-copilot:latest
        ports:
        - containerPort: 8501
        env:
        - name: GEMINI_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: gemini-api-key
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi" 
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /healthz
            port: 8501
          initialDelaySeconds: 30
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /health
            port: 8501
          initialDelaySeconds: 5
          periodSeconds: 5
```

### 📊 Monitoring & Observability

#### **Application Monitoring**
```python
class ApplicationMonitor:
    """Comprehensive application monitoring and alerting"""
    
    def __init__(self):
        self.metrics_collector = MetricsCollector()
        self.logger = get_logger(__name__)
        self.health_checker = HealthChecker()
        
    def monitor_application_health(self):
        """Continuous health monitoring with alerting"""
        health_status = self.health_checker.run_all_checks()
        
        # System metrics
        system_metrics = {
            'cpu_usage': psutil.cpu_percent(),
            'memory_usage': psutil.virtual_memory().percent,
            'disk_usage': psutil.disk_usage('/').percent,
            'network_io': psutil.net_io_counters()
        }
        
        # Application metrics
        app_metrics = {
            'active_sessions': len(st.session_state.get('sessions', [])),
            'cache_hit_rate': self._calculate_cache_hit_rate(),
            'average_response_time': self._get_avg_response_time(),
            'error_rate': self._calculate_error_rate()
        }
        
        # Combined health score
        health_score = self._calculate_health_score(health_status, system_metrics, app_metrics)
        
        # Alerting
        if health_score < Config.HEALTH_THRESHOLD:
            self._send_health_alert(health_score, health_status)
            
        return {
            'health_score': health_score,
            'system_metrics': system_metrics,
            'app_metrics': app_metrics,
            'detailed_status': health_status
        }
```

This architecture documentation provides the complete technical blueprint for understanding, maintaining, and scaling the Customer Support Copilot system. The modular design ensures flexibility while maintaining high performance and reliability standards.