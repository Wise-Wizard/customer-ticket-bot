# 🤖 Customer Support Copilot

An AI-powered customer support application that automatically classifies tickets and generates intelligent responses using Google's Gemini API and RAG (Retrieval-Augmented Generation) techniques.

## 🎯 Overview

This application demonstrates automated ticket classification and response generation for Atlan customer support. It features:

- **Bulk Ticket Classification Dashboard**: Process and classify multiple tickets with AI-generated topic tags, sentiment analysis, and priority levels
- **Interactive AI Agent**: Real-time ticket processing with both internal analysis and customer-facing responses
- **RAG-Powered Responses**: Knowledge-based answers using Atlan's documentation for specific topics
- **Intelligent Routing**: Automatic routing messages for specialized support topics

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[Streamlit Web Interface]
        Dashboard[Bulk Classification Dashboard]
        Interactive[Interactive AI Agent]
    end
    
    subgraph "Business Logic Layer"
        ClassificationService[Classification Service]
        RAGService[RAG Service]
        TicketProcessor[Ticket Processor]
    end
    
    subgraph "AI/ML Layer"
        GeminiAPI[Google Gemini API]
        EmbeddingService[Embedding Service]
        VectorStore[Vector Database]
    end
    
    subgraph "Data Layer"
        TicketData[Sample Tickets JSON]
        KnowledgeBase[Web Scraped Knowledge Base]
        Cache[Response Cache]
    end
    
    UI --> Dashboard
    UI --> Interactive
    Dashboard --> TicketProcessor
    Interactive --> ClassificationService
    Interactive --> RAGService
    ClassificationService --> GeminiAPI
    RAGService --> GeminiAPI
    RAGService --> VectorStore
    TicketProcessor --> ClassificationService
    VectorStore --> EmbeddingService
    EmbeddingService --> GeminiAPI
    KnowledgeBase --> VectorStore
    TicketData --> TicketProcessor
```

## 🚀 Features

### Core Features

1. **Automated Ticket Classification**
   - **Topic Tags**: How-to, Product, Connector, Lineage, API/SDK, SSO, Glossary, Best practices, Sensitive data
   - **Sentiment Analysis**: Frustrated, Curious, Angry, Neutral
   - **Priority Detection**: P0 (High), P1 (Medium), P2 (Low)

2. **RAG-Powered Responses**
   - Knowledge base built from Atlan documentation (docs.atlan.com) and Developer Hub (developer.atlan.com)
   - Context-aware responses with source citations
   - Fallback handling for insufficient information

3. **Intelligent Routing**
   - RAG responses for: How-to, Product, Best practices, API/SDK, SSO topics
   - Routing messages for: Connector, Lineage, Glossary, Sensitive data topics

### Technical Features

- **Performance Optimization**: Caching, async processing, progress tracking
- **Error Handling**: Graceful degradation, retry logic, user-friendly error messages
- **Monitoring**: Performance metrics, cache statistics, API health checks
- **Testing**: Comprehensive unit and integration tests

## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **Backend**: Python 3.9+
- **AI/ML**: Google Gemini API
- **Vector Database**: FAISS
- **Web Scraping**: BeautifulSoup4, Requests
- **Testing**: pytest
- **Deployment**: Streamlit Community Cloud / Railway

## 📦 Installation

### Prerequisites

- Python 3.9 or higher
- Google Gemini API key

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd customer-support-copilot
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

## 🚀 Running the Application

### Local Development

```bash
streamlit run app.py
```

The application will be available at `http://localhost:8501`

### Using the Application

1. **Bulk Classification Dashboard**:
   - Click "Process All Tickets" to classify all 30 sample tickets
   - View classifications, filters, and detailed analysis
   - Each ticket shows topic tags, sentiment, priority, and AI-generated responses

2. **Interactive AI Agent**:
   - Submit new tickets or questions in real-time
   - View both internal analysis (backend) and final response (frontend)
   - RAG-powered answers for supported topics

3. **Analytics & Statistics**:
   - View processing metrics and distributions
   - Monitor performance and cache statistics

## 🧪 Testing

### Run Unit Tests

```bash
python -m pytest tests/ -v
```

### Run Integration Tests

```bash
python -m pytest tests/test_integration.py -v
```

### Test Coverage

```bash
python -m pytest tests/ --cov=. --cov-report=html
```

## 📊 Performance Characteristics

- **Classification Time**: < 10 seconds per ticket
- **RAG Response Time**: < 15 seconds per query  
- **Bulk Processing**: < 30 seconds for 30 tickets
- **Knowledge Base**: Covers major Atlan documentation sections
- **Cache Hit Rate**: > 70% for repeated queries

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | Required |

### Application Settings

Key settings in `config.py`:

- **Topic Tags**: Predefined classification categories
- **RAG Topics**: Topics that trigger knowledge-based responses
- **Performance Limits**: Timeout and processing limits
- **Knowledge Base URLs**: Documentation sources

## 🏥 Health Checks

The application includes built-in health monitoring:

- **API Status**: Check Gemini API connectivity
- **Knowledge Base**: Monitor RAG system status
- **Performance**: Track response times and cache performance
- **Error Tracking**: Comprehensive error logging and handling

## 🚀 Deployment

### Streamlit Community Cloud

1. Push code to GitHub repository
2. Connect repository to Streamlit Cloud
3. Set environment variables in Streamlit Cloud settings
4. Deploy application

### Railway / Other Platforms

1. Create `Procfile`:
   ```
   web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
   ```

2. Set environment variables on platform
3. Deploy from repository

## 🎛️ Major Design Decisions

### 1. **Architecture Choice: Layered Design**
- **Decision**: Implemented clean separation between UI, business logic, and data layers
- **Rationale**: Enables maintainability, testability, and future scalability
- **Trade-off**: Slightly more complex than monolithic approach, but much more maintainable

### 2. **AI Model: Google Gemini**
- **Decision**: Used Gemini Pro for both classification and response generation
- **Rationale**: Strong performance, good API reliability, cost-effective
- **Trade-off**: Single-vendor dependency, but balanced by fallback mechanisms

### 3. **Vector Database: FAISS**
- **Decision**: FAISS for similarity search over cloud vector databases
- **Rationale**: Faster setup, no external dependencies, sufficient for demo scale
- **Trade-off**: Limited scalability vs. ease of deployment

### 4. **Web Framework: Streamlit**
- **Decision**: Streamlit over React/Flask for the demo interface
- **Rationale**: Rapid development, built-in caching, perfect for AI demos
- **Trade-off**: Less customization vs. development speed

### 5. **Knowledge Base: Web Scraping**
- **Decision**: Real-time scraping vs. pre-built knowledge base
- **Rationale**: Always current information, demonstrates end-to-end pipeline
- **Trade-off**: Slower startup vs. data freshness

### 6. **Caching Strategy: Multi-Level**
- **Decision**: Streamlit caching + custom cache manager
- **Rationale**: Optimizes both user experience and API costs
- **Trade-off**: Memory usage vs. performance gains

## 🔍 Accuracy & Quality Measures

### Classification Accuracy
- **Confidence Scoring**: Each classification includes confidence metrics
- **Fallback Logic**: Keyword-based classification when AI fails
- **Validation**: Consistent validation against predefined schemas

### RAG Quality
- **Source Citation**: All responses include source URLs
- **Relevance Scoring**: Similarity search with confidence thresholds
- **Fallback Responses**: Graceful handling when knowledge base is insufficient
- **Context Length**: Optimized chunk size for relevance vs. completeness

### Error Handling
- **Graceful Degradation**: Application continues functioning during partial failures
- **User Feedback**: Clear error messages with suggested actions
- **Monitoring**: Comprehensive logging and performance tracking

## 📈 Future Enhancements

1. **Advanced Analytics**: User behavior tracking, topic trending
2. **Multi-Model Support**: A/B testing different AI models  
3. **Real-time Updates**: WebSocket integration for live updates
4. **Advanced RAG**: Query expansion, re-ranking, hybrid search
5. **Integration APIs**: RESTful API for external system integration
6. **Feedback Loop**: Learning from user interactions

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Run tests (`python -m pytest`)
4. Commit changes (`git commit -m 'Add amazing feature'`)
5. Push to branch (`git push origin feature/amazing-feature`)
6. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For questions or support:
1. Check the application's built-in help and status indicators
2. Review logs for error details  
3. Verify environment configuration
4. Test API connectivity using health check

---

**Built with ❤️ for Atlan's Customer Support Team**