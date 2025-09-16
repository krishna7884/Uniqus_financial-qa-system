"""
Intelligent Agent System for Financial Query Processing
Handles complex financial queries through advanced decomposition and reasoning
"""

import re
import json
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
from datetime import datetime

from config import USE_FREE_MODELS, MAX_TOKENS, TEMPERATURE
from logger_config import setup_logger, log_performance, log_function_call

class QueryType(Enum):
    SIMPLE = "simple"
    COMPARATIVE = "comparative"
    CROSS_COMPANY = "cross_company"
    MULTI_ASPECT = "multi_aspect"

@dataclass
class SubQuery:
    """Represents a decomposed sub-query"""
    query: str
    company: str = None
    year: int = None
    metric: str = None
    query_type: str = "simple"

@dataclass
class QueryResult:
    """Represents the result of a query"""
    query: str
    answer: str
    reasoning: str
    sub_queries: List[str]
    sources: List[Dict[str, Any]]

class QueryAnalyzer:
    """Analyzes queries to determine type and decomposition strategy"""
    
    def __init__(self):
        # Patterns for different query types
        self.comparative_patterns = [
            r'(?i)(how\s+did|how\s+much\s+did|growth|grew|increase|decrease)',
            r'(?i)(from\s+\d{4}\s+to\s+\d{4}|between\s+\d{4}\s+and\s+\d{4})',
            r'(?i)(change|changed|change\s+from)'
        ]
        
        self.cross_company_patterns = [
            r'(?i)(which\s+company|which\s+of\s+the\s+three|compare|comparison)',
            r'(?i)(highest|lowest|best|worst|most|least)',
            r'(?i)(all\s+three|across\s+all|between\s+companies)'
        ]
        
        self.multi_aspect_patterns = [
            r'(?i)(compare.*across.*all|all\s+three\s+companies)',
            r'(?i)(multiple|various|different\s+aspects)',
            r'(?i)(growth\s+rates|trends|over\s+time)'
        ]
        
        # Company names mapping
        self.company_mapping = {
            'google': 'GOOGL',
            'microsoft': 'MSFT', 
            'nvidia': 'NVDA',
            'googl': 'GOOGL',
            'msft': 'MSFT',
            'nvda': 'NVDA'
        }
        
        # Financial metrics mapping
        self.metric_mapping = {
            'revenue': ['revenue', 'net revenue', 'total revenue', 'net sales'],
            'gross_margin': ['gross margin', 'gross profit'],
            'operating_margin': ['operating margin', 'operating income'],
            'net_income': ['net income', 'net earnings'],
            'rd_spending': ['research and development', 'r&d', 'rd'],
            'cloud_revenue': ['cloud revenue', 'azure revenue', 'google cloud'],
            'data_center_revenue': ['data center revenue', 'datacenter revenue'],
            'advertising_revenue': ['advertising revenue', 'search revenue', 'ads revenue']
        }
    
    def analyze_query(self, query: str) -> Tuple[QueryType, List[str]]:
        """Analyze query to determine type and extract entities"""
        query_lower = query.lower()
        
        # Check for comparative queries
        if any(re.search(pattern, query_lower) for pattern in self.comparative_patterns):
            return QueryType.COMPARATIVE, self._extract_entities(query)
        
        # Check for cross-company queries
        if any(re.search(pattern, query_lower) for pattern in self.cross_company_patterns):
            return QueryType.CROSS_COMPANY, self._extract_entities(query)
        
        # Check for multi-aspect queries
        if any(re.search(pattern, query_lower) for pattern in self.multi_aspect_patterns):
            return QueryType.MULTI_ASPECT, self._extract_entities(query)
        
        # Default to simple
        return QueryType.SIMPLE, self._extract_entities(query)
    
    def _extract_entities(self, query: str) -> List[str]:
        """Extract companies, years, and metrics from query"""
        entities = []
        query_lower = query.lower()
        
        # Extract companies
        for company_name, ticker in self.company_mapping.items():
            if company_name in query_lower:
                entities.append(ticker)
        
        # Extract years
        years = re.findall(r'\b(20\d{2})\b', query)
        entities.extend(years)
        
        # Extract metrics
        for metric, variations in self.metric_mapping.items():
            if any(var in query_lower for var in variations):
                entities.append(metric)
        
        return entities

class QueryDecomposer:
    """Decomposes complex queries into sub-queries"""
    
    def __init__(self):
        self.analyzer = QueryAnalyzer()
    
    def decompose_query(self, query: str) -> List[SubQuery]:
        """Decompose a query into sub-queries"""
        query_type, entities = self.analyzer.analyze_query(query)
        
        if query_type == QueryType.SIMPLE:
            return [SubQuery(query=query)]
        
        elif query_type == QueryType.COMPARATIVE:
            return self._decompose_comparative(query, entities)
        
        elif query_type == QueryType.CROSS_COMPANY:
            return self._decompose_cross_company(query, entities)
        
        elif query_type == QueryType.MULTI_ASPECT:
            return self._decompose_multi_aspect(query, entities)
        
        return [SubQuery(query=query)]
    
    def _decompose_comparative(self, query: str, entities: List[str]) -> List[SubQuery]:
        """Decompose comparative queries (e.g., growth from year to year)"""
        sub_queries = []
        
        # Extract years
        years = [int(e) for e in entities if e.isdigit() and len(e) == 4]
        companies = [e for e in entities if e in ['GOOGL', 'MSFT', 'NVDA']]
        metrics = [e for e in entities if e in self.analyzer.metric_mapping.keys()]
        
        if len(years) >= 2 and companies and metrics:
            for company in companies:
                for metric in metrics:
                    for year in years:
                        sub_query = f"{company} {metric} {year}"
                        sub_queries.append(SubQuery(
                            query=sub_query,
                            company=company,
                            year=year,
                            metric=metric
                        ))
        
        return sub_queries if sub_queries else [SubQuery(query=query)]
    
    def _decompose_cross_company(self, query: str, entities: List[str]) -> List[SubQuery]:
        """Decompose cross-company comparison queries"""
        sub_queries = []
        
        years = [int(e) for e in entities if e.isdigit() and len(e) == 4]
        metrics = [e for e in entities if e in self.analyzer.metric_mapping.keys()]
        
        # Default to all companies if not specified
        companies = [e for e in entities if e in ['GOOGL', 'MSFT', 'NVDA']]
        if not companies:
            companies = ['GOOGL', 'MSFT', 'NVDA']
        
        # Default to most recent year if not specified
        if not years:
            years = [2023]  # Most recent year in our dataset
        
        for company in companies:
            for metric in metrics:
                for year in years:
                    sub_query = f"{company} {metric} {year}"
                    sub_queries.append(SubQuery(
                        query=sub_query,
                        company=company,
                        year=year,
                        metric=metric
                    ))
        
        return sub_queries if sub_queries else [SubQuery(query=query)]
    
    def _decompose_multi_aspect(self, query: str, entities: List[str]) -> List[SubQuery]:
        """Decompose multi-aspect queries (e.g., compare across all companies)"""
        sub_queries = []
        
        years = [int(e) for e in entities if e.isdigit() and len(e) == 4]
        metrics = [e for e in entities if e in self.analyzer.metric_mapping.keys()]
        companies = ['GOOGL', 'MSFT', 'NVDA']  # All companies for multi-aspect
        
        if not years:
            years = [2022, 2023]  # Default to recent years for comparison
        
        if not metrics:
            metrics = ['revenue', 'operating_margin']  # Default metrics
        
        for company in companies:
            for metric in metrics:
                for year in years:
                    sub_query = f"{company} {metric} {year}"
                    sub_queries.append(SubQuery(
                        query=sub_query,
                        company=company,
                        year=year,
                        metric=metric
                    ))
        
        return sub_queries if sub_queries else [SubQuery(query=query)]

class ResponseSynthesizer:
    """Synthesizes responses from multiple retrieval results"""
    
    def __init__(self):
        self.llm_client = self._setup_llm()
    
    def _setup_llm(self):
        """Setup LLM client (using free models by default)"""
        if USE_FREE_MODELS:
            # Use a simple template-based approach for free models
            return None
        else:
            # Setup OpenAI client if API key is available
            try:
                return openai.OpenAI()
            except:
                return None
    
    def synthesize_response(self, query: str, sub_queries: List[str], 
                          retrieval_results: Dict[str, List[Dict]]) -> QueryResult:
        """Synthesize a comprehensive response from retrieval results"""
        
        # Extract sources
        sources = []
        for sub_query, results in retrieval_results.items():
            for result in results:
                source = {
                    'company': result['metadata'].get('company', 'unknown'),
                    'year': result['metadata'].get('year', 'unknown'),
                    'excerpt': result['text'][:200] + '...' if len(result['text']) > 200 else result['text'],
                    'section': result['metadata'].get('section', 'unknown')
                }
                sources.append(source)
        
        # Generate answer and reasoning
        if self.llm_client:
            answer, reasoning = self._generate_with_llm(query, sub_queries, retrieval_results)
        else:
            answer, reasoning = self._generate_template_response(query, sub_queries, retrieval_results)
        
        return QueryResult(
            query=query,
            answer=answer,
            reasoning=reasoning,
            sub_queries=sub_queries,
            sources=sources
        )
    
    def _generate_with_llm(self, query: str, sub_queries: List[str], 
                          retrieval_results: Dict[str, List[Dict]]) -> Tuple[str, str]:
        """Generate response using LLM"""
        # Prepare context
        context = ""
        for sub_query, results in retrieval_results.items():
            context += f"\nSub-query: {sub_query}\n"
            for result in results[:2]:  # Top 2 results per sub-query
                context += f"Company: {result['metadata'].get('company')}, "
                context += f"Year: {result['metadata'].get('year')}\n"
                context += f"Content: {result['text'][:300]}...\n\n"
        
        prompt = f"""
        Based on the following financial data from 10-K filings, answer the query: "{query}"
        
        Context:
        {context}
        
        Please provide:
        1. A direct answer to the query
        2. Brief reasoning explaining how you arrived at the answer
        
        Answer:
        """
        
        try:
            response = self.llm_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE
            )
            
            answer = response.choices[0].message.content
            reasoning = "Generated using LLM based on retrieved financial data."
            
        except Exception as e:
            print(f"LLM error: {e}")
            answer, reasoning = self._generate_template_response(query, sub_queries, retrieval_results)
        
        return answer, reasoning
    
    def _generate_template_response(self, query: str, sub_queries: List[str], 
                                  retrieval_results: Dict[str, List[Dict]]) -> Tuple[str, str]:
        """Generate response using template-based approach"""
        
        # Extract key information from results
        company_data = {}
        
        for sub_query, results in retrieval_results.items():
            for result in results:
                company = result['metadata'].get('company', 'unknown')
                year = result['metadata'].get('year', 'unknown')
                text = result['text']
                
                if company not in company_data:
                    company_data[company] = {}
                if year not in company_data[company]:
                    company_data[company][year] = []
                
                company_data[company][year].append(text)
        
        # Generate answer based on query type
        query_lower = query.lower()
        
        if 'which company' in query_lower or 'highest' in query_lower or 'lowest' in query_lower:
            answer = self._generate_comparison_answer(company_data, query)
        elif 'growth' in query_lower or 'change' in query_lower:
            answer = self._generate_growth_answer(company_data, query)
        else:
            answer = self._generate_simple_answer(company_data, query)
        
        reasoning = f"Analyzed {len(sub_queries)} sub-queries across {len(company_data)} companies using retrieved 10-K filing data."
        
        return answer, reasoning
    
    def _generate_comparison_answer(self, company_data: Dict, query: str) -> str:
        """Generate answer for comparison queries"""
        # This is a simplified template - in practice, you'd extract specific metrics
        companies = list(company_data.keys())
        if len(companies) >= 2:
            return f"Based on the 10-K filings, I found relevant data for {', '.join(companies)}. The specific comparison depends on the exact metrics mentioned in the query."
        else:
            return f"Found data for {companies[0] if companies else 'no companies'} in the 10-K filings."
    
    def _generate_growth_answer(self, company_data: Dict, query: str) -> str:
        """Generate answer for growth/change queries"""
        companies = list(company_data.keys())
        return f"Analyzed growth data for {', '.join(companies)} across the specified time periods using their 10-K filings."
    
    def _generate_simple_answer(self, company_data: Dict, query: str) -> str:
        """Generate answer for simple queries"""
        companies = list(company_data.keys())
        return f"Retrieved relevant information for {', '.join(companies)} from their 10-K filings."

class FinancialAgent:
    """
    Intelligent agent for processing financial queries
    
    This agent orchestrates the entire query processing pipeline, from decomposition
    to synthesis, providing comprehensive answers to complex financial questions.
    """
    
    def __init__(self, vector_store):
        """
        Initialize the financial agent
        
        Args:
            vector_store: Vector store instance for document retrieval
        """
        self.vector_store = vector_store
        self.decomposer = QueryDecomposer()
        self.synthesizer = ResponseSynthesizer()
        
        # Setup logging
        self.logger = setup_logger("financial_agent")
        self.logger.info("Financial agent initialized successfully")
    
    @log_function_call
    def process_query(self, query: str) -> QueryResult:
        """
        Process a financial query end-to-end
        
        Args:
            query: The financial question to process
            
        Returns:
            QueryResult containing answer, reasoning, and sources
        """
        self.logger.info(f"Processing query: '{query}'")
        
        with log_performance(f"Query Processing: {query[:50]}..."):
            # Decompose query into sub-queries
            sub_queries = self.decomposer.decompose_query(query)
            self.logger.info(f"Query decomposed into {len(sub_queries)} sub-queries")
            
            # Execute sub-queries and retrieve relevant documents
            retrieval_results = {}
            for sub_query in sub_queries:
                self.logger.debug(f"Executing sub-query: {sub_query.query}")
                results = self.vector_store.search(
                    sub_query.query,
                    company_filter=sub_query.company,
                    year_filter=sub_query.year
                )
                retrieval_results[sub_query.query] = results
                self.logger.debug(f"Retrieved {len(results)} results for sub-query")
            
            # Synthesize comprehensive response
            result = self.synthesizer.synthesize_response(
                query, 
                [sq.query for sq in sub_queries], 
                retrieval_results
            )
            
            self.logger.info(f"Query processed successfully. Found {len(result.sources)} sources")
            return result

def main():
    # This will be called from the main system
    from vector_store import VectorStore
    
    # Initialize vector store
    vector_store = VectorStore()
    
    # Initialize agent
    agent = FinancialAgent(vector_store)
    
    # Test queries
    test_queries = [
        "What was Microsoft's total revenue in 2023?",
        "Which company had the highest operating margin in 2023?",
        "How did NVIDIA's data center revenue grow from 2022 to 2023?"
    ]
    
    for query in test_queries:
        print(f"\n{'='*50}")
        result = agent.process_query(query)
        print(f"Query: {result.query}")
        print(f"Answer: {result.answer}")
        print(f"Reasoning: {result.reasoning}")
        print(f"Sub-queries: {result.sub_queries}")

if __name__ == "__main__":
    main()