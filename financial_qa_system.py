"""
Financial Q&A System - Main Orchestrator
A sophisticated system for answering financial questions using 10-K filings
"""

import os
import json
import argparse
from typing import Dict, Any, Optional
from datetime import datetime

from logger_config import setup_logger, log_performance, log_function_call
from data_downloader import SECFilingDownloader
from text_processor import TextProcessor
from vector_store import VectorStore
from agent_system import FinancialAgent

class FinancialQASystem:
    """
    Main orchestrator for the Financial Q&A System
    
    This system processes SEC 10-K filings to answer complex financial questions
    using advanced RAG (Retrieval-Augmented Generation) techniques with agent capabilities.
    """
    
    def __init__(self, data_dir: str = "data", vector_db_dir: str = "vector_db"):
        """
        Initialize the Financial Q&A System
        
        Args:
            data_dir: Directory to store downloaded filings
            vector_db_dir: Directory to store vector database
        """
        self.data_dir = data_dir
        self.vector_db_dir = vector_db_dir
        self.vector_store: Optional[VectorStore] = None
        self.agent: Optional[FinancialAgent] = None
        
        # Setup logging
        self.logger = setup_logger("financial_qa_system")
        self.logger.info("Financial Q&A System initialized")
    
    @log_function_call
    def setup_system(self, force_rebuild: bool = False) -> None:
        """
        Setup the entire system pipeline
        
        This method orchestrates the complete setup process:
        1. Downloads SEC filings if needed
        2. Processes and extracts text from documents
        3. Builds vector database for semantic search
        4. Initializes the agent system
        
        Args:
            force_rebuild: If True, rebuilds all components from scratch
        """
        self.logger.info("Starting system setup process")
        
        with log_performance("System Setup"):
            # Ensure data directory exists
            os.makedirs(self.data_dir, exist_ok=True)
            
            # Step 1: Handle data acquisition
            self._setup_data_acquisition(force_rebuild)
            
            # Step 2: Process documents
            processed_filings = self._setup_document_processing(force_rebuild)
            
            # Step 3: Build vector store
            self._setup_vector_store(processed_filings, force_rebuild)
            
            # Step 4: Initialize agent
            self._setup_agent_system()
            
            # Print system statistics
            self._print_system_stats()
        
        self.logger.info("System setup completed successfully")
    
    def _setup_data_acquisition(self, force_rebuild: bool) -> None:
        """Handle data acquisition from SEC EDGAR"""
        processed_filings_file = os.path.join(self.data_dir, "processed_filings.json")
        
        if not os.path.exists(processed_filings_file) or force_rebuild:
            self.logger.info("Downloading SEC filings from EDGAR database")
            with log_performance("SEC Filing Download"):
                downloader = SECFilingDownloader(self.data_dir)
                downloader.download_all_filings()
        else:
            self.logger.info("Using existing data directory")
    
    def _setup_document_processing(self, force_rebuild: bool) -> Dict[str, Any]:
        """Process and extract text from 10-K filings"""
        processed_filings_file = os.path.join(self.data_dir, "processed_filings.json")
        
        if not os.path.exists(processed_filings_file) or force_rebuild:
            self.logger.info("Processing 10-K filings and extracting text")
            with log_performance("Document Processing"):
                processor = TextProcessor()
                processed_filings = processor.process_all_filings(self.data_dir)
                
                # Save processed data for future use
                self._save_processed_filings(processed_filings, processed_filings_file)
                return processed_filings
        else:
            self.logger.info("Loading previously processed filings")
            return self._load_processed_filings(processed_filings_file)
    
    def _save_processed_filings(self, processed_filings: Dict[str, Any], filepath: str) -> None:
        """Save processed filings to disk"""
        try:
            serializable_data = {}
            for key, data in processed_filings.items():
                serializable_data[key] = {
                    'text': data['text'],
                    'sections': [
                        {
                            'title': s.title,
                            'content': s.content,
                            'start_line': s.start_line,
                            'end_line': s.end_line,
                            'company': s.company,
                            'year': s.year
                        } for s in data['sections']
                    ],
                    'financial_metrics': data['financial_metrics'],
                    'filepath': data['filepath']
                }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(serializable_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Saved processed filings to {filepath}")
        except Exception as e:
            self.logger.error(f"Failed to save processed filings: {e}")
            raise
    
    def _load_processed_filings(self, filepath: str) -> Dict[str, Any]:
        """Load processed filings from disk"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                serializable_data = json.load(f)
            
            # Convert back to original format
            processed_filings = {}
            for key, data in serializable_data.items():
                from text_processor import DocumentSection
                sections = [
                    DocumentSection(
                        title=s['title'],
                        content=s['content'],
                        start_line=s['start_line'],
                        end_line=s['end_line'],
                        company=s['company'],
                        year=s['year']
                    ) for s in data['sections']
                ]
                processed_filings[key] = {
                    'text': data['text'],
                    'sections': sections,
                    'financial_metrics': data['financial_metrics'],
                    'filepath': data['filepath']
                }
            
            self.logger.info(f"Loaded processed filings from {filepath}")
            return processed_filings
        except Exception as e:
            self.logger.error(f"Failed to load processed filings: {e}")
            raise
    
    def _setup_vector_store(self, processed_filings: Dict[str, Any], force_rebuild: bool) -> None:
        """Build and initialize the vector store"""
        if not os.path.exists(self.vector_db_dir) or force_rebuild:
            self.logger.info("Building vector database for semantic search")
            with log_performance("Vector Store Creation"):
                self.vector_store = VectorStore(persist_directory=self.vector_db_dir)
                self.vector_store.add_documents(processed_filings)
        else:
            self.logger.info("Loading existing vector database")
            self.vector_store = VectorStore(persist_directory=self.vector_db_dir)
    
    def _setup_agent_system(self) -> None:
        """Initialize the agent system for query processing"""
        self.logger.info("Initializing intelligent agent system")
        self.agent = FinancialAgent(self.vector_store)
        self.logger.info("Agent system ready for query processing")
    
    def _print_system_stats(self) -> None:
        """Print system statistics"""
        if self.vector_store:
            stats = self.vector_store.get_stats()
            self.logger.info("System Statistics:")
            self.logger.info(f"  📊 Total document chunks: {stats['total_chunks']}")
            self.logger.info(f"  🏢 Companies: {', '.join(stats['companies'])}")
            self.logger.info(f"  📅 Years: {', '.join(map(str, sorted(stats['years'])))}")
            self.logger.info(f"  📋 Document sections: {len(stats['sections'])}")
    
    @log_function_call
    def query(self, question: str) -> Dict[str, Any]:
        """
        Process a financial question and return a comprehensive answer
        
        Args:
            question: The financial question to answer
            
        Returns:
            Dictionary containing answer, reasoning, sub-queries, and sources
            
        Raises:
            RuntimeError: If system is not properly initialized
        """
        if not self.agent:
            raise RuntimeError("System not initialized. Please call setup_system() first.")
        
        self.logger.info(f"Processing query: '{question}'")
        
        with log_performance(f"Query Processing: {question[:50]}..."):
            result = self.agent.process_query(question)
            
            # Convert to JSON-serializable format
            response = {
                "query": result.query,
                "answer": result.answer,
                "reasoning": result.reasoning,
                "sub_queries": result.sub_queries,
                "sources": result.sources,
                "timestamp": datetime.now().isoformat()
            }
            
            self.logger.info(f"Query processed successfully. Found {len(result.sources)} sources")
            return response
    
    def interactive_mode(self) -> None:
        """Run the system in interactive mode for user queries"""
        self.logger.info("Starting interactive mode")
        print("\n" + "="*70)
        print("🤖 Financial Q&A System - Interactive Mode")
        print("="*70)
        print("Ask questions about Google, Microsoft, and NVIDIA's financial data")
        print("Type 'quit', 'exit', or 'q' to exit")
        print("="*70)
        
        while True:
            try:
                question = input("\n💬 Your question: ").strip()
                
                if question.lower() in ['quit', 'exit', 'q']:
                    self.logger.info("User requested exit from interactive mode")
                    print("👋 Thank you for using the Financial Q&A System!")
                    break
                
                if not question:
                    continue
                
                print("\n🔍 Processing your question...")
                result = self.query(question)
                
                print(f"\n📝 Answer: {result['answer']}")
                print(f"\n🧠 Reasoning: {result['reasoning']}")
                
                if result['sub_queries']:
                    print(f"\n🔗 Sub-queries executed ({len(result['sub_queries'])}):")
                    for i, sq in enumerate(result['sub_queries'], 1):
                        print(f"  {i}. {sq}")
                
                if result['sources']:
                    print(f"\n📚 Sources found ({len(result['sources'])}):")
                    for i, source in enumerate(result['sources'][:3], 1):
                        print(f"  {i}. {source['company']} {source['year']} - {source['section']}")
                        print(f"     {source['excerpt'][:100]}...")
                
            except KeyboardInterrupt:
                self.logger.info("User interrupted interactive mode")
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                self.logger.error(f"Error in interactive mode: {e}")
                print(f"❌ Error: {e}")

def run_sample_queries(system: FinancialQASystem) -> None:
    """Run sample queries to demonstrate system capabilities"""
    sample_queries = [
        "What was NVIDIA's total revenue in fiscal year 2024?",
        "What percentage of Google's 2023 revenue came from advertising?",
        "How much did Microsoft's cloud revenue grow from 2022 to 2023?",
        "Which of the three companies had the highest gross margin in 2023?",
        "Compare the R&D spending as a percentage of revenue across all three companies in 2023",
        "How did each company's operating margin change from 2022 to 2024?",
        "What are the main AI risks mentioned by each company and how do they differ?"
    ]
    
    print("\n" + "="*70)
    print("🧪 Running Sample Queries")
    print("="*70)
    
    for i, query in enumerate(sample_queries, 1):
        print(f"\n{i}. {query}")
        print("-" * 60)
        
        try:
            result = system.query(query)
            print(f"📝 Answer: {result['answer']}")
            print(f"🧠 Reasoning: {result['reasoning']}")
            
            if result['sub_queries']:
                print(f"🔗 Sub-queries: {len(result['sub_queries'])} executed")
            
            if result['sources']:
                print(f"📚 Sources: {len(result['sources'])} found")
                
        except Exception as e:
            print(f"❌ Error: {e}")

def main():
    """Main entry point for the Financial Q&A System"""
    parser = argparse.ArgumentParser(
        description="Financial Q&A System - Answer questions about company financials using 10-K filings",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python financial_qa_system.py --demo          # Run sample queries
  python financial_qa_system.py --interactive   # Interactive mode
  python financial_qa_system.py                 # Quick test
  python financial_qa_system.py --rebuild       # Force rebuild all data
        """
    )
    
    parser.add_argument("--rebuild", action="store_true", 
                       help="Force rebuild of data and vector store")
    parser.add_argument("--demo", action="store_true", 
                       help="Run sample queries demonstration")
    parser.add_argument("--interactive", action="store_true", 
                       help="Run in interactive mode")
    parser.add_argument("--log-level", default="INFO", 
                       choices=["DEBUG", "INFO", "WARNING", "ERROR"],
                       help="Set logging level")
    
    args = parser.parse_args()
    
    # Setup logging
    logger = setup_logger("main", level=args.log_level)
    logger.info("Starting Financial Q&A System")
    
    # Initialize system
    system = FinancialQASystem()
    
    try:
        # Setup system
        system.setup_system(force_rebuild=args.rebuild)
        
        if args.demo:
            # Run sample queries
            run_sample_queries(system)
        elif args.interactive:
            # Run interactive mode
            system.interactive_mode()
        else:
            # Default: run a few sample queries
            logger.info("Running quick demonstration")
            sample_queries = [
                "What was Microsoft's total revenue in 2023?",
                "Which company had the highest operating margin in 2023?"
            ]
            
            for query in sample_queries:
                print(f"\n💬 Query: {query}")
                result = system.query(query)
                print(f"📝 Answer: {result['answer']}")
                print(f"🧠 Reasoning: {result['reasoning']}")
                print()
            
            print("\n💡 To run more queries, use --interactive or --demo")
    
    except Exception as e:
        logger.error(f"System error: {e}")
        return 1
    
    logger.info("Financial Q&A System completed successfully")
    return 0

if __name__ == "__main__":
    exit(main())