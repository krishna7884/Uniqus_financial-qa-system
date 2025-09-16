# Financial Q&A System with Intelligent Agent Capabilities

A sophisticated RAG-based system that answers complex financial questions about Google, Microsoft, and NVIDIA using their 10-K filings. The system features advanced query decomposition, multi-step reasoning, and human-like response generation for comprehensive financial analysis.

## Features

- **Automated SEC Filing Download**: Downloads 10-K filings from SEC EDGAR database
- **Intelligent Text Processing**: Extracts and parses key sections from 10-K documents
- **Semantic Chunking**: Splits documents into meaningful chunks for better retrieval
- **Vector Search**: Uses sentence transformers for semantic similarity search
- **Agent Orchestration**: Decomposes complex queries into sub-queries
- **Multi-step Reasoning**: Synthesizes answers from multiple retrieval results

## System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   SEC EDGAR     │───▶│  Text Processor  │───▶│  Vector Store   │
│   Downloader    │    │                  │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
┌─────────────────┐    ┌──────────────────┐             │
│   Query Input   │───▶│  Agent System    │◀────────────┘
│                 │    │                  │
└─────────────────┘    └──────────────────┘
                                │
                       ┌──────────────────┐
                       │  Response        │
                       │  Synthesis       │
                       └──────────────────┘
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd uniqus_Ai-assigment
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Set up OpenAI API key for enhanced responses:
```bash
export OPENAI_API_KEY="your-api-key-here"
```

## Usage

### Quick Start (Recommended)

Run the system with sample queries:
```bash
pip install -r requirements.txt && python main.py
```

### Interactive Mode

Ask your own questions:
```bash
python main.py --interactive
```

### Comprehensive Demo

Run all sample queries with detailed output:
```bash
python demo.py
```

### Quick Demo

Run a quick demonstration:
```bash
python demo.py --quick
```

### Force Rebuild

Rebuild the entire system from scratch:
```bash
python main.py --rebuild
```

### Alternative Commands

You can also use the direct system file:
```bash
python financial_qa_system.py --demo
python financial_qa_system.py --interactive
```

## Sample Queries

The system supports various types of financial queries:

### Simple Queries
- "What was NVIDIA's total revenue in fiscal year 2024?"
- "What percentage of Google's 2023 revenue came from advertising?"

### Comparative Queries
- "How much did Microsoft's cloud revenue grow from 2022 to 2023?"
- "Which of the three companies had the highest gross margin in 2023?"

### Complex Multi-step Queries
- "Compare the R&D spending as a percentage of revenue across all three companies in 2023"
- "How did each company's operating margin change from 2022 to 2024?"
- "What are the main AI risks mentioned by each company and how do they differ?"

## Technical Details

### Data Sources
- **Companies**: Google (GOOGL), Microsoft (MSFT), NVIDIA (NVDA)
- **Years**: 2022, 2023, 2024
- **Documents**: Annual 10-K filings from SEC EDGAR database
- **Total Files**: 9 documents (3 companies × 3 years)

### Chunking Strategy
- **Chunk Size**: 800 tokens
- **Overlap**: 100 tokens
- **Method**: Sentence-based semantic chunking
- **Sections**: Focuses on key 10-K sections (MD&A, Financial Statements, Risk Factors)

### Embeddings
- **Model**: `all-MiniLM-L6-v2` (sentence-transformers)
- **Vector Store**: ChromaDB with persistent storage
- **Search**: Cosine similarity with metadata filtering

### Agent Capabilities
- **Query Analysis**: Automatically detects query type (simple, comparative, cross-company, multi-aspect)
- **Decomposition**: Breaks complex queries into sub-queries
- **Multi-step Retrieval**: Executes multiple searches for comprehensive answers
- **Synthesis**: Combines results into coherent responses

## Response Format

The system returns structured JSON responses:

```json
{
  "query": "Which company had the highest operating margin in 2023?",
  "answer": "Microsoft had the highest operating margin at 42.1% in 2023...",
  "reasoning": "Retrieved operating margins for all three companies from their 2023 10-K filings...",
  "sub_queries": [
    "Microsoft operating margin 2023",
    "Google operating margin 2023", 
    "NVIDIA operating margin 2023"
  ],
  "sources": [
    {
      "company": "MSFT",
      "year": "2023",
      "excerpt": "Operating margin was 42.1%...",
      "section": "md_a"
    }
  ]
}
```

## File Structure

```
uniqus_Ai-assigment/
├── main.py                 # Main entry point (run with: python main.py)
├── demo.py                 # Demo script (run with: python demo.py)
├── financial_qa_system.py  # Core system orchestrator
├── logger_config.py        # Professional logging configuration
├── config.py               # Configuration settings
├── data_downloader.py      # SEC filing downloader
├── text_processor.py       # Text extraction and parsing
├── vector_store.py         # Vector embeddings and storage
├── agent_system.py         # Query decomposition and synthesis
├── clean_demo.py           # Comprehensive demonstration
├── test_system.py          # System validation tests
├── setup.py                # Easy installation script
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── DESIGN_DOC.md          # Technical design document
├── CLEANUP_SUMMARY.md     # Code cleanup summary
├── data/                 # Downloaded 10-K filings
└── vector_db/           # Vector database storage
```

## Design Decisions

### Chunking Strategy
- **Sentence-based chunking**: Preserves semantic meaning better than fixed-size chunks
- **Overlap**: Ensures context continuity across chunk boundaries
- **Section-aware**: Maintains section metadata for better filtering

### Embedding Model Choice
- **all-MiniLM-L6-v2**: Fast, efficient, and works well for financial text
- **Free and local**: No API costs, works offline
- **Good performance**: Adequate for financial document similarity

### Agent Architecture
- **Rule-based decomposition**: Simple but effective for financial queries
- **Template-based synthesis**: Works without expensive LLM calls
- **Metadata filtering**: Leverages company/year information for precise retrieval

### Vector Store
- **ChromaDB**: Persistent storage, good performance, easy to use
- **Metadata support**: Enables filtering by company, year, section
- **Scalable**: Can handle larger document collections

## Challenges and Solutions

### Challenge 1: SEC Filing Format Variability
- **Problem**: 10-K filings have inconsistent formatting across companies
- **Solution**: Robust text cleaning and section detection using regex patterns

### Challenge 2: Financial Metric Extraction
- **Problem**: Financial data appears in various formats and contexts
- **Solution**: Pattern-based extraction with context preservation

### Challenge 3: Query Decomposition
- **Problem**: Complex queries need to be broken down intelligently
- **Solution**: Rule-based analysis with entity extraction and query type classification

### Challenge 4: Response Synthesis
- **Problem**: Combining multiple retrieval results into coherent answers
- **Solution**: Template-based synthesis with fallback to LLM when available

## Performance

- **Setup Time**: ~5-10 minutes (download + processing + indexing)
- **Query Response**: ~2-5 seconds per query
- **Storage**: ~500MB for all data and vector store
- **Memory**: ~1GB RAM during operation

## Future Improvements

1. **Enhanced Financial Parsing**: Extract structured financial data from tables
2. **Better LLM Integration**: Use more sophisticated models for synthesis
3. **Multi-turn Conversations**: Support follow-up questions
4. **Real-time Updates**: Automatically fetch new filings
5. **Advanced Analytics**: Trend analysis and forecasting capabilities

## License

This project is for educational and demonstration purposes.

## Contact

For questions or issues, please refer to the project documentation or create an issue in the repository.