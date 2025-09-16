# Financial Q&A System - Design Document

## Overview

This document outlines the design decisions and architecture of the Financial Q&A System, a RAG-based system that answers financial questions about Google, Microsoft, and NVIDIA using their 10-K filings.

## System Architecture

### High-Level Design

The system follows a modular architecture with clear separation of concerns:

1. **Data Acquisition Layer**: Downloads 10-K filings from SEC EDGAR
2. **Text Processing Layer**: Extracts and parses document content
3. **Vector Storage Layer**: Creates embeddings and manages vector search
4. **Agent Orchestration Layer**: Handles query decomposition and synthesis
5. **Interface Layer**: Provides user interaction and response formatting

### Component Details

#### 1. Data Acquisition (`data_downloader.py`)

**Design Decisions:**
- **SEC EDGAR API**: Direct integration with SEC's public API for automated downloads
- **Respectful Scraping**: Implements rate limiting and proper headers
- **Error Handling**: Graceful handling of network issues and missing filings

**Key Features:**
- Automated CIK-based company identification
- Year-based filtering for relevant filings
- HTML parsing for document link extraction
- Local storage with organized file naming

#### 2. Text Processing (`text_processor.py`)

**Chunking Strategy:**
- **Sentence-based chunking**: Preserves semantic meaning better than fixed-size chunks
- **Overlap handling**: 100-token overlap ensures context continuity
- **Section-aware processing**: Maintains section metadata for better filtering

**Section Extraction:**
- **Regex-based patterns**: Identifies key 10-K sections (MD&A, Financial Statements, etc.)
- **Context preservation**: Maintains section boundaries and relationships
- **Financial metric extraction**: Pattern-based identification of key financial data

**Rationale:**
- Sentence boundaries provide natural semantic breaks
- Overlap prevents loss of context across chunk boundaries
- Section metadata enables targeted retrieval

#### 3. Vector Storage (`vector_store.py`)

**Embedding Model Choice:**
- **Model**: `all-MiniLM-L6-v2` from sentence-transformers
- **Rationale**: 
  - Fast and efficient for financial text
  - No API costs (runs locally)
  - Good performance on similarity tasks
  - Small model size (80MB)

**Vector Database:**
- **ChromaDB**: Persistent vector storage with metadata support
- **Benefits**:
  - Easy to use and deploy
  - Good performance for medium-scale data
  - Built-in metadata filtering
  - Persistent storage across sessions

**Chunking Parameters:**
- **Chunk Size**: 800 tokens (optimal for financial documents)
- **Overlap**: 100 tokens (12.5% overlap for context preservation)
- **Metadata**: Company, year, section, chunk_id for precise filtering

#### 4. Agent System (`agent_system.py`)

**Query Analysis:**
- **Pattern-based classification**: Identifies query types using regex patterns
- **Entity extraction**: Extracts companies, years, and financial metrics
- **Query type detection**: Simple, Comparative, Cross-company, Multi-aspect

**Decomposition Strategy:**
- **Rule-based approach**: Simple but effective for financial queries
- **Entity-driven**: Uses extracted entities to generate sub-queries
- **Context preservation**: Maintains original query intent

**Synthesis Approach:**
- **Template-based**: Works without expensive LLM calls
- **LLM fallback**: Uses OpenAI API when available for enhanced responses
- **Source attribution**: Provides detailed source information

**Query Types Supported:**
1. **Simple**: Direct questions about specific metrics
2. **Comparative**: Year-over-year or period comparisons
3. **Cross-company**: Comparisons across multiple companies
4. **Multi-aspect**: Complex queries requiring multiple sub-queries

## Technical Implementation

### Data Flow

```
User Query → Query Analysis → Decomposition → Multi-step Retrieval → Synthesis → Response
```

### Key Algorithms

#### Query Decomposition Algorithm
```python
def decompose_query(query):
    entities = extract_entities(query)
    query_type = classify_query_type(query)
    
    if query_type == COMPARATIVE:
        return generate_comparative_subqueries(entities)
    elif query_type == CROSS_COMPANY:
        return generate_cross_company_subqueries(entities)
    # ... other types
```

#### Retrieval Algorithm
```python
def retrieve_relevant_chunks(query, filters):
    embedding = generate_embedding(query)
    results = vector_store.search(
        embedding=embedding,
        filters=filters,
        top_k=5
    )
    return results
```

### Performance Optimizations

1. **Batch Processing**: Embeddings generated in batches of 100
2. **Persistent Storage**: Vector database persists across sessions
3. **Metadata Filtering**: Reduces search space for targeted queries
4. **Caching**: Processed filings cached to avoid reprocessing

## Design Trade-offs

### Chunking Strategy
- **Trade-off**: Sentence-based vs. fixed-size chunks
- **Decision**: Sentence-based for better semantic preservation
- **Rationale**: Financial documents have complex sentence structures that benefit from natural boundaries

### Embedding Model
- **Trade-off**: Local model vs. API-based embeddings
- **Decision**: Local sentence-transformers model
- **Rationale**: No API costs, works offline, sufficient performance for financial text

### Agent Architecture
- **Trade-off**: Rule-based vs. LLM-based decomposition
- **Decision**: Rule-based with LLM fallback
- **Rationale**: More reliable, faster, and works without API keys

### Vector Database
- **Trade-off**: In-memory vs. persistent storage
- **Decision**: ChromaDB with persistent storage
- **Rationale**: Balances performance with data persistence

## Challenges and Solutions

### Challenge 1: SEC Filing Format Variability
- **Problem**: 10-K filings have inconsistent formatting across companies
- **Solution**: Robust text cleaning and multiple regex patterns for section detection
- **Implementation**: Flexible section detection with fallback patterns

### Challenge 2: Financial Metric Extraction
- **Problem**: Financial data appears in various formats and contexts
- **Solution**: Pattern-based extraction with context preservation
- **Implementation**: Comprehensive regex patterns for common financial metrics

### Challenge 3: Query Complexity
- **Problem**: Users ask complex comparative questions
- **Solution**: Multi-step query decomposition and synthesis
- **Implementation**: Agent system with rule-based decomposition

### Challenge 4: Response Quality
- **Problem**: Combining multiple retrieval results into coherent answers
- **Solution**: Template-based synthesis with source attribution
- **Implementation**: Structured response format with reasoning

## Scalability Considerations

### Current Limitations
- **Data Size**: Optimized for ~9 documents (3 companies × 3 years)
- **Query Complexity**: Limited to financial domain queries
- **Response Time**: ~2-5 seconds per query

### Future Scalability
- **Horizontal Scaling**: Vector database can be distributed
- **Model Upgrades**: Can easily swap embedding models
- **Data Expansion**: Architecture supports additional companies/years
- **Performance**: Can implement caching and query optimization

## Security and Privacy

### Data Handling
- **Public Data**: All data is publicly available SEC filings
- **Local Processing**: No data sent to external services (except optional LLM)
- **Storage**: Local file system storage only

### API Usage
- **Optional**: LLM integration is optional and clearly marked
- **Rate Limiting**: Respectful API usage with proper headers
- **Error Handling**: Graceful degradation when APIs are unavailable

## Testing Strategy

### Unit Tests
- **Component Testing**: Each module tested independently
- **Mock Data**: Uses sample data for testing without full downloads
- **Error Handling**: Tests various failure scenarios

### Integration Tests
- **End-to-End**: Full pipeline testing with real data
- **Query Testing**: Validates different query types
- **Performance Testing**: Measures response times and accuracy

### Validation
- **Sample Queries**: Pre-defined test queries for validation
- **Source Attribution**: Verifies source information accuracy
- **Response Quality**: Manual review of response coherence

## Future Enhancements

### Short-term Improvements
1. **Better Financial Parsing**: Extract structured data from tables
2. **Enhanced Synthesis**: More sophisticated response generation
3. **Query Expansion**: Handle more complex query patterns

### Long-term Vision
1. **Real-time Updates**: Automatic fetching of new filings
2. **Advanced Analytics**: Trend analysis and forecasting
3. **Multi-modal**: Support for charts and tables
4. **Conversational**: Multi-turn dialogue support

## Conclusion

The Financial Q&A System demonstrates a practical implementation of RAG with agent capabilities. The design prioritizes:

- **Simplicity**: Easy to understand and modify
- **Reliability**: Works without external dependencies
- **Performance**: Fast response times for financial queries
- **Extensibility**: Easy to add new companies, years, or features

The system successfully handles the core requirements while providing a solid foundation for future enhancements.