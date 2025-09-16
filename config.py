"""
Configuration settings for the Financial Q&A System
"""

# Company CIK codes for SEC EDGAR database
COMPANY_CIKS = {
    "GOOGL": "1652044",
    "MSFT": "789019", 
    "NVDA": "1045810"
}

# Years to fetch 10-K filings for
YEARS = [2022, 2023, 2024]

# SEC EDGAR base URL
SEC_BASE_URL = "https://www.sec.gov"

# Chunking parameters
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100

# Retrieval parameters
TOP_K_RESULTS = 5

# Vectorization method (using TF-IDF)
VECTORIZATION_METHOD = "tfidf"

# LLM settings
USE_FREE_MODELS = True
MAX_TOKENS = 1000
TEMPERATURE = 0.1