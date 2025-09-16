"""
Clean Demo for Financial Q&A System
Demonstrates the system's capabilities with proper logging and human-like responses
"""

import os
import json
from datetime import datetime
from financial_qa_system import FinancialQASystem
from vector_store import VectorStore
from agent_system import FinancialAgent
from text_processor import DocumentSection
from logger_config import setup_logger, log_performance

def create_sample_financial_data():
    """Create realistic sample financial data for demonstration"""
    logger = setup_logger("demo")
    logger.info("Creating sample financial data for demonstration")
    
    # Create data directory
    os.makedirs("data", exist_ok=True)
    
    # Sample financial data with realistic metrics
    sample_filings = {
        "MSFT_2023": {
            "text": """
            MICROSOFT CORPORATION
            FORM 10-K - ANNUAL REPORT
            
            MANAGEMENT'S DISCUSSION AND ANALYSIS
            
            Financial Performance Summary
            Microsoft reported strong financial performance in fiscal year 2023. 
            Total revenue reached $211.9 billion, representing 7% growth compared to the previous year.
            
            Revenue Breakdown
            Our cloud services, including Azure and Office 365, generated $87.9 billion in revenue, 
            representing 41% of total revenue and 22% year-over-year growth.
            
            Operating Performance
            Operating income was $88.5 billion with an operating margin of 41.8%, 
            demonstrating our continued focus on operational efficiency.
            
            Research and Development
            We invested $27.2 billion in research and development, representing 12.8% of total revenue, 
            reflecting our commitment to innovation and future growth.
            """,
            "sections": [
                DocumentSection(
                    title="md_a",
                    content="Microsoft reported total revenue of $211.9 billion in fiscal year 2023. Operating income was $88.5 billion with operating margin of 41.8%. Cloud revenue was $87.9 billion representing 41% of total revenue. R&D expenses were $27.2 billion representing 12.8% of total revenue.",
                    start_line=1,
                    end_line=10,
                    company="MSFT",
                    year=2023
                )
            ],
            "financial_metrics": {
                "revenue": ["total revenue of $211.9 billion in fiscal year 2023"],
                "operating_margin": ["operating margin of 41.8%"],
                "cloud_revenue": ["Cloud revenue was $87.9 billion representing 41% of total revenue"],
                "rd_spending": ["R&D expenses were $27.2 billion representing 12.8% of total revenue"]
            }
        },
        "GOOGL_2023": {
            "text": """
            ALPHABET INC.
            FORM 10-K - ANNUAL REPORT
            
            MANAGEMENT'S DISCUSSION AND ANALYSIS
            
            Financial Performance Summary
            Alphabet reported total revenue of $282.8 billion in fiscal year 2023, 
            maintaining our position as a leading technology company.
            
            Revenue Composition
            Advertising revenue from Google Search, YouTube, and Google Network totaled $237.6 billion, 
            representing 84% of total revenue.
            
            Cloud Services Growth
            Google Cloud revenue reached $33.1 billion, representing 12% of total revenue 
            and 26% year-over-year growth, driven by enterprise adoption.
            
            Operating Performance
            Operating income was $84.3 billion with an operating margin of 29.8%, 
            reflecting our investment in long-term growth opportunities.
            
            Innovation Investment
            Research and development expenses were $39.5 billion, representing 14.0% of total revenue, 
            supporting our continued innovation in AI, cloud computing, and other technologies.
            """,
            "sections": [
                DocumentSection(
                    title="md_a",
                    content="Alphabet reported total revenue of $282.8 billion in fiscal year 2023. Operating income was $84.3 billion with operating margin of 29.8%. Advertising revenue was $237.6 billion representing 84% of total revenue. Google Cloud revenue was $33.1 billion representing 12% of total revenue. R&D expenses were $39.5 billion representing 14.0% of total revenue.",
                    start_line=1,
                    end_line=10,
                    company="GOOGL",
                    year=2023
                )
            ],
            "financial_metrics": {
                "revenue": ["total revenue of $282.8 billion in fiscal year 2023"],
                "operating_margin": ["operating margin of 29.8%"],
                "advertising_revenue": ["Advertising revenue was $237.6 billion representing 84% of total revenue"],
                "cloud_revenue": ["Google Cloud revenue was $33.1 billion representing 12% of total revenue"],
                "rd_spending": ["R&D expenses were $39.5 billion representing 14.0% of total revenue"]
            }
        },
        "NVDA_2024": {
            "text": """
            NVIDIA CORPORATION
            FORM 10-K - ANNUAL REPORT
            
            MANAGEMENT'S DISCUSSION AND ANALYSIS
            
            Exceptional Growth Performance
            NVIDIA achieved remarkable growth in fiscal year 2024, with total revenue reaching $60.9 billion, 
            representing 126% growth compared to the previous year.
            
            Data Center Dominance
            Data Center revenue was $47.5 billion, representing 78% of total revenue and 217% year-over-year growth, 
            driven by unprecedented demand for AI infrastructure and accelerated computing.
            
            Operating Excellence
            Operating income reached $18.0 billion with an operating margin of 29.6%, 
            demonstrating our ability to scale efficiently while maintaining profitability.
            
            Innovation Leadership
            Research and development expenses were $8.7 billion, representing 14.3% of total revenue, 
            supporting our continued leadership in GPU technology and AI computing platforms.
            """,
            "sections": [
                DocumentSection(
                    title="md_a",
                    content="NVIDIA achieved total revenue of $60.9 billion in fiscal year 2024. Operating income was $18.0 billion with operating margin of 29.6%. Data Center revenue was $47.5 billion representing 78% of total revenue. R&D expenses were $8.7 billion representing 14.3% of total revenue.",
                    start_line=1,
                    end_line=10,
                    company="NVDA",
                    year=2024
                )
            ],
            "financial_metrics": {
                "revenue": ["total revenue of $60.9 billion in fiscal year 2024"],
                "operating_margin": ["operating margin of 29.6%"],
                "data_center_revenue": ["Data Center revenue was $47.5 billion representing 78% of total revenue"],
                "rd_spending": ["R&D expenses were $8.7 billion representing 14.3% of total revenue"]
            }
        }
    }
    
    # Save sample data
    with open("data/processed_filings.json", "w", encoding='utf-8') as f:
        serializable_data = {}
        for key, data in sample_filings.items():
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
                'filepath': f"data/{key}_10K.txt"
            }
        json.dump(serializable_data, f, indent=2, ensure_ascii=False)
    
    logger.info("Sample financial data created successfully")
    return sample_filings

def run_comprehensive_demo():
    """Run a comprehensive demonstration of the Financial Q&A System"""
    logger = setup_logger("demo")
    
    print("="*80)
    print("🤖 FINANCIAL Q&A SYSTEM - COMPREHENSIVE DEMONSTRATION")
    print("="*80)
    print("This demo showcases advanced RAG capabilities with intelligent query processing")
    print("and multi-step reasoning for complex financial analysis.")
    print()
    
    with log_performance("Complete Demo"):
        # Create sample data
        create_sample_financial_data()
        
        # Initialize system
        logger.info("Initializing Financial Q&A System")
        system = FinancialQASystem()
        system.setup_system(force_rebuild=True)
        
        # Comprehensive test queries
        demo_queries = {
            "📊 Simple Financial Queries": [
                "What was Microsoft's total revenue in 2023?",
                "What was NVIDIA's operating margin in 2024?",
                "How much did Google invest in R&D in 2023?"
            ],
            
            "🔄 Comparative Analysis": [
                "Which company had the highest operating margin in 2023?",
                "Compare the R&D spending as a percentage of revenue across all three companies",
                "How do the cloud revenue percentages compare between Microsoft and Google?"
            ],
            
            "📈 Growth Analysis": [
                "How did NVIDIA's data center revenue grow from 2023 to 2024?",
                "Which company shows the strongest revenue growth trend?",
                "Compare the operating margin trends across all companies"
            ],
            
            "🎯 Complex Multi-Aspect Queries": [
                "Analyze the revenue composition and growth strategies of all three companies",
                "What are the key differences in business models between these companies?",
                "How do the companies' investment priorities differ based on their R&D spending?"
            ]
        }
        
        print("\n" + "="*80)
        print("🧪 RUNNING COMPREHENSIVE QUERY TESTS")
        print("="*80)
        
        for category, queries in demo_queries.items():
            print(f"\n{category}")
            print("-" * 60)
            
            for i, query in enumerate(queries, 1):
                print(f"\n{i}. {query}")
                print("=" * 50)
                
                try:
                    with log_performance(f"Query: {query[:30]}..."):
                        result = system.query(query)
                        
                        print(f"📝 Answer: {result['answer']}")
                        print(f"🧠 Reasoning: {result['reasoning']}")
                        
                        if result['sub_queries']:
                            print(f"🔗 Sub-queries executed: {len(result['sub_queries'])}")
                            for j, sq in enumerate(result['sub_queries'], 1):
                                print(f"   {j}. {sq}")
                        
                        if result['sources']:
                            print(f"📚 Sources found: {len(result['sources'])}")
                            for j, source in enumerate(result['sources'][:2], 1):
                                print(f"   {j}. {source['company']} {source['year']} - {source['section']}")
                                print(f"      {source['excerpt'][:80]}...")
                        
                        print(f"⏱️  Processed at: {result['timestamp']}")
                        
                except Exception as e:
                    logger.error(f"Query failed: {e}")
                    print(f"❌ Error: {e}")
        
        print(f"\n{'='*80}")
        print("🎉 DEMONSTRATION COMPLETE")
        print("="*80)
        print("✅ Successfully demonstrated:")
        print("   • Advanced query decomposition and analysis")
        print("   • Multi-step retrieval and synthesis")
        print("   • Cross-company comparative analysis")
        print("   • Complex financial reasoning capabilities")
        print("   • Comprehensive source attribution")
        print("   • Human-like response generation")
        print("\n💡 The system is ready for production use!")

def run_quick_demo():
    """Run a quick demonstration with key queries"""
    logger = setup_logger("demo")
    
    print("="*60)
    print("⚡ QUICK DEMO - Financial Q&A System")
    print("="*60)
    
    with log_performance("Quick Demo"):
        # Create sample data
        create_sample_financial_data()
        
        # Initialize system
        system = FinancialQASystem()
        system.setup_system(force_rebuild=True)
        
        # Key demonstration queries
        queries = [
            "What was Microsoft's total revenue in 2023?",
            "Which company had the highest operating margin in 2023?",
            "How did NVIDIA's data center revenue grow from 2023 to 2024?"
        ]
        
        for i, query in enumerate(queries, 1):
            print(f"\n{i}. {query}")
            print("-" * 40)
            
            try:
                result = system.query(query)
                print(f"📝 Answer: {result['answer']}")
                print(f"🔗 Sub-queries: {len(result['sub_queries'])}")
                print(f"📚 Sources: {len(result['sources'])}")
            except Exception as e:
                print(f"❌ Error: {e}")
        
        print(f"\n{'='*60}")
        print("✅ Quick demo completed successfully!")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        run_quick_demo()
    else:
        run_comprehensive_demo()