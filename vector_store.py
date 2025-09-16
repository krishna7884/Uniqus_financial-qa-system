"""
Vector Store and Embeddings System
Handles text chunking, embeddings generation, and vector storage for RAG
"""

import numpy as np
import re
from typing import List, Dict, Tuple, Any, Optional
from dataclasses import dataclass
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import json
import os
import pickle
from datetime import datetime

from config import CHUNK_SIZE, CHUNK_OVERLAP, TOP_K_RESULTS
from logger_config import setup_logger, log_performance, log_function_call

@dataclass
class Chunk:
    """Represents a text chunk with metadata"""
    text: str
    company: str
    year: int
    section: str
    chunk_id: str
    metadata: Dict[str, Any]

class TextChunker:
    def __init__(self, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def split_text_by_sentences(self, text: str) -> List[str]:
        """Split text into sentences for better semantic chunking"""
        # Split by sentence endings, but preserve context
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def create_chunks(self, text: str, company: str, year: int, section: str) -> List[Chunk]:
        """Create semantic chunks from text"""
        sentences = self.split_text_by_sentences(text)
        chunks = []
        current_chunk = []
        current_length = 0
        chunk_id = 0
        
        for sentence in sentences:
            sentence_length = len(sentence.split())
            
            # If adding this sentence would exceed chunk size, create a chunk
            if current_length + sentence_length > self.chunk_size and current_chunk:
                chunk_text = ' '.join(current_chunk)
                chunk = Chunk(
                    text=chunk_text,
                    company=company,
                    year=year,
                    section=section,
                    chunk_id=f"{company}_{year}_{section}_{chunk_id}",
                    metadata={
                        'company': company,
                        'year': year,
                        'section': section,
                        'chunk_id': chunk_id,
                        'length': len(chunk_text.split())
                    }
                )
                chunks.append(chunk)
                chunk_id += 1
                
                # Start new chunk with overlap
                overlap_sentences = current_chunk[-self.chunk_overlap:] if self.chunk_overlap > 0 else []
                current_chunk = overlap_sentences + [sentence]
                current_length = sum(len(s.split()) for s in current_chunk)
            else:
                current_chunk.append(sentence)
                current_length += sentence_length
        
        # Add the last chunk if it has content
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunk = Chunk(
                text=chunk_text,
                company=company,
                year=year,
                section=section,
                chunk_id=f"{company}_{year}_{section}_{chunk_id}",
                metadata={
                    'company': company,
                    'year': year,
                    'section': section,
                    'chunk_id': chunk_id,
                    'length': len(chunk_text.split())
                }
            )
            chunks.append(chunk)
        
        return chunks

class VectorStore:
    """
    Advanced vector store for financial document retrieval
    
    This class manages the vector database for semantic search over financial documents.
    It uses TF-IDF vectorization for efficient and accurate document retrieval.
    """
    
    def __init__(self, persist_directory: str = "vector_db"):
        """
        Initialize the vector store
        
        Args:
            persist_directory: Directory to store vector database files
        """
        self.chunker = TextChunker()
        self.persist_directory = persist_directory
        
        # Setup logging
        self.logger = setup_logger("vector_store")
        
        # Initialize TF-IDF vectorizer with optimized parameters
        self.vectorizer = TfidfVectorizer(
            max_features=10000,      # Limit vocabulary size for efficiency
            stop_words='english',    # Remove common English words
            ngram_range=(1, 2),      # Use unigrams and bigrams
            min_df=2,               # Ignore terms that appear in less than 2 documents
            max_df=0.95,            # Ignore terms that appear in more than 95% of documents
            lowercase=True,         # Convert to lowercase
            strip_accents='unicode'  # Remove accents for better matching
        )
        
        # Storage for documents and vectors
        self.documents: List[str] = []
        self.metadatas: List[Dict[str, Any]] = []
        self.ids: List[str] = []
        self.tfidf_matrix: Optional[np.ndarray] = None
        
        # Create directory if it doesn't exist
        os.makedirs(persist_directory, exist_ok=True)
        
        # Try to load existing data
        self._load_existing_data()
        
        self.logger.info(f"Vector store initialized with {len(self.documents)} documents")
    
    def _load_existing_data(self) -> None:
        """Load existing vector data if available"""
        vector_file = os.path.join(self.persist_directory, "vectors.pkl")
        metadata_file = os.path.join(self.persist_directory, "metadata.json")
        
        if os.path.exists(vector_file) and os.path.exists(metadata_file):
            try:
                self.logger.info("Loading existing vector database...")
                
                with open(vector_file, 'rb') as f:
                    data = pickle.load(f)
                    self.tfidf_matrix = data['tfidf_matrix']
                    self.documents = data['documents']
                    self.ids = data['ids']
                
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    self.metadatas = json.load(f)
                
                # Re-fit the vectorizer with existing documents
                if len(self.documents) > 0:
                    self.vectorizer.fit(self.documents)
                    self.logger.info(f"Loaded existing vector data: {len(self.documents)} documents")
                else:
                    self.logger.warning("No documents found in existing data")
                    
            except Exception as e:
                self.logger.error(f"Failed to load existing data: {e}")
                # Reset to empty state
                self.documents = []
                self.metadatas = []
                self.ids = []
                self.tfidf_matrix = None
        else:
            self.logger.info("No existing vector database found, starting fresh")
    
    def _save_data(self) -> None:
        """Save vector data to disk with proper error handling"""
        try:
            vector_file = os.path.join(self.persist_directory, "vectors.pkl")
            metadata_file = os.path.join(self.persist_directory, "metadata.json")
            
            # Save vectors
            with open(vector_file, 'wb') as f:
                pickle.dump({
                    'tfidf_matrix': self.tfidf_matrix,
                    'documents': self.documents,
                    'ids': self.ids,
                    'timestamp': datetime.now().isoformat()
                }, f)
            
            # Save metadata
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.metadatas, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Vector data saved successfully to {self.persist_directory}")
            
        except Exception as e:
            self.logger.error(f"Failed to save vector data: {e}")
            raise
    
    @log_function_call
    def add_documents(self, processed_filings: Dict[str, Dict]) -> None:
        """
        Add processed filings to the vector store
        
        Args:
            processed_filings: Dictionary containing processed filing data
        """
        self.logger.info("Starting document addition to vector store")
        
        with log_performance("Document Addition"):
            all_chunks = []
            all_texts = []
            all_metadatas = []
            all_ids = []
            
            # Process each filing
            for filing_key, filing_data in processed_filings.items():
                self.logger.info(f"Processing filing: {filing_key}")
                
                # Create chunks from sections
                for section in filing_data['sections']:
                    chunks = self.chunker.create_chunks(
                        section.content,
                        section.company,
                        section.year,
                        section.title
                    )
                    
                    for chunk in chunks:
                        all_chunks.append(chunk)
                        all_texts.append(chunk.text)
                        all_metadatas.append(chunk.metadata)
                        all_ids.append(chunk.chunk_id)
            
            # Validate and filter documents
            if len(all_texts) == 0:
                self.logger.warning("No documents to process. Please ensure data is available.")
                return
            
            # Filter out empty or very short texts
            filtered_texts = []
            filtered_metadatas = []
            filtered_ids = []
            
            for i, text in enumerate(all_texts):
                if len(text.strip()) > 50:  # Only include texts with substantial content
                    filtered_texts.append(text)
                    filtered_metadatas.append(all_metadatas[i])
                    filtered_ids.append(all_ids[i])
            
            if len(filtered_texts) == 0:
                self.logger.warning("No substantial documents found after filtering.")
                return
            
            self.logger.info(f"Processing {len(filtered_texts)} substantial documents...")
            
            # Generate TF-IDF vectors
            self.tfidf_matrix = self.vectorizer.fit_transform(filtered_texts)
            
            # Store data
            self.documents = filtered_texts
            self.metadatas = filtered_metadatas
            self.ids = filtered_ids
            
            # Save to disk
            self._save_data()
            
            self.logger.info(f"Successfully added {len(filtered_texts)} document chunks to vector store")
    
    @log_function_call
    def search(self, query: str, top_k: int = TOP_K_RESULTS, 
               company_filter: Optional[str] = None, year_filter: Optional[int] = None) -> List[Dict]:
        """
        Search for relevant document chunks using semantic similarity
        
        Args:
            query: Search query string
            top_k: Maximum number of results to return
            company_filter: Optional company filter (GOOGL, MSFT, NVDA)
            year_filter: Optional year filter
            
        Returns:
            List of relevant document chunks with metadata
        """
        if self.tfidf_matrix is None or len(self.documents) == 0:
            self.logger.warning("No documents available for search")
            return []
        
        self.logger.debug(f"Searching for: '{query}' (top_k={top_k}, company={company_filter}, year={year_filter})")
        
        try:
            # Generate query vector
            query_vector = self.vectorizer.transform([query])
            
            # Calculate similarities using cosine similarity
            similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
            
            # Get top results
            top_indices = similarities.argsort()[-top_k:][::-1]
            
            # Format results with filtering
            formatted_results = []
            for idx in top_indices:
                metadata = self.metadatas[idx]
                
                # Apply filters
                if company_filter and metadata.get('company') != company_filter:
                    continue
                if year_filter and metadata.get('year') != year_filter:
                    continue
                
                result = {
                    'text': self.documents[idx],
                    'metadata': metadata,
                    'distance': 1 - similarities[idx],  # Convert similarity to distance
                    'id': self.ids[idx],
                    'similarity_score': similarities[idx]
                }
                formatted_results.append(result)
            
            self.logger.debug(f"Found {len(formatted_results)} relevant results")
            return formatted_results[:top_k]
            
        except Exception as e:
            self.logger.error(f"Search failed: {e}")
            return []
    
    def search_multiple_queries(self, queries: List[str], top_k: int = TOP_K_RESULTS) -> Dict[str, List[Dict]]:
        """Search for multiple queries and return combined results"""
        all_results = {}
        
        for query in queries:
            results = self.search(query, top_k)
            all_results[query] = results
        
        return all_results
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store"""
        count = len(self.documents)
        
        companies = set()
        years = set()
        sections = set()
        
        for metadata in self.metadatas:
            companies.add(metadata.get('company', 'unknown'))
            years.add(metadata.get('year', 'unknown'))
            sections.add(metadata.get('section', 'unknown'))
        
        return {
            'total_chunks': count,
            'companies': list(companies),
            'years': list(years),
            'sections': list(sections)
        }

def main():
    # This will be called from the main system
    from text_processor import TextProcessor
    
    # Process filings
    processor = TextProcessor()
    processed_filings = processor.process_all_filings()
    
    if not processed_filings:
        print("No filings found. Please run the downloader first.")
        return
    
    # Create vector store
    vector_store = VectorStore()
    
    # Add documents
    vector_store.add_documents(processed_filings)
    
    # Print stats
    stats = vector_store.get_stats()
    print(f"\nVector Store Statistics:")
    print(f"  Total chunks: {stats['total_chunks']}")
    print(f"  Companies: {stats['companies']}")
    print(f"  Years: {stats['years']}")
    print(f"  Sections: {len(stats['sections'])}")

if __name__ == "__main__":
    main()