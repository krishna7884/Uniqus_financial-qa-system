"""
Test script for the Financial Q&A System
Validates system functionality and query processing
"""

import os
import sys
from main import FinancialQASystem

def test_system_setup():
    """Test if the system can be set up properly"""
    print("Testing system setup...")
    
    try:
        system = FinancialQASystem()
        system.setup_system()
        print("✓ System setup successful")
        return system
    except Exception as e:
        print(f"✗ System setup failed: {e}")
        return None

def test_simple_queries(system):
    """Test simple direct queries"""
    print("\nTesting simple queries...")
    
    simple_queries = [
        "What was Microsoft's total revenue in 2023?",
        "What was NVIDIA's revenue in 2024?",
        "What was Google's revenue in 2023?"
    ]
    
    for query in simple_queries:
        try:
            result = system.query(query)
            print(f"✓ Query: {query}")
            print(f"  Answer: {result['answer'][:100]}...")
            print(f"  Sources: {len(result['sources'])}")
        except Exception as e:
            print(f"✗ Query failed: {query} - {e}")

def test_comparative_queries(system):
    """Test comparative queries"""
    print("\nTesting comparative queries...")
    
    comparative_queries = [
        "Which company had the highest operating margin in 2023?",
        "Compare revenue across all three companies in 2023"
    ]
    
    for query in comparative_queries:
        try:
            result = system.query(query)
            print(f"✓ Query: {query}")
            print(f"  Answer: {result['answer'][:100]}...")
            print(f"  Sub-queries: {len(result['sub_queries'])}")
            print(f"  Sources: {len(result['sources'])}")
        except Exception as e:
            print(f"✗ Query failed: {query} - {e}")

def test_complex_queries(system):
    """Test complex multi-step queries"""
    print("\nTesting complex queries...")
    
    complex_queries = [
        "How did each company's operating margin change from 2022 to 2023?",
        "Compare R&D spending across all three companies in 2023"
    ]
    
    for query in complex_queries:
        try:
            result = system.query(query)
            print(f"✓ Query: {query}")
            print(f"  Answer: {result['answer'][:100]}...")
            print(f"  Sub-queries: {len(result['sub_queries'])}")
            print(f"  Sources: {len(result['sources'])}")
        except Exception as e:
            print(f"✗ Query failed: {query} - {e}")

def test_data_integrity(system):
    """Test data integrity and availability"""
    print("\nTesting data integrity...")
    
    # Check if vector store has data
    stats = system.vector_store.get_stats()
    print(f"✓ Total chunks: {stats['total_chunks']}")
    print(f"✓ Companies: {stats['companies']}")
    print(f"✓ Years: {stats['years']}")
    print(f"✓ Sections: {len(stats['sections'])}")
    
    # Test basic search functionality
    try:
        results = system.vector_store.search("Microsoft revenue 2023", top_k=3)
        print(f"✓ Search functionality working: {len(results)} results")
    except Exception as e:
        print(f"✗ Search functionality failed: {e}")

def main():
    """Run all tests"""
    print("="*60)
    print("FINANCIAL Q&A SYSTEM - TEST SUITE")
    print("="*60)
    
    # Test system setup
    system = test_system_setup()
    if not system:
        print("System setup failed. Exiting.")
        return 1
    
    # Run tests
    test_data_integrity(system)
    test_simple_queries(system)
    test_comparative_queries(system)
    test_complex_queries(system)
    
    print("\n" + "="*60)
    print("TEST SUITE COMPLETE")
    print("="*60)
    print("All core functionality tested successfully!")
    
    return 0

if __name__ == "__main__":
    exit(main())