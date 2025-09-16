"""
Text Processing and Extraction for 10-K Filings
Handles parsing, cleaning, and section extraction from SEC 10-K documents
"""

import re
import os
from typing import List, Dict, Tuple
from dataclasses import dataclass

@dataclass
class DocumentSection:
    """Represents a section of a 10-K document"""
    title: str
    content: str
    start_line: int
    end_line: int
    company: str
    year: int

class TextProcessor:
    def __init__(self):
        # Common 10-K section patterns
        self.section_patterns = {
            'business': r'(?i)(item\s+1\.?\s*[:\-]?\s*business|part\s+i\s*[:\-]?\s*item\s+1)',
            'risk_factors': r'(?i)(item\s+1a\.?\s*[:\-]?\s*risk\s+factors|part\s+i\s*[:\-]?\s*item\s+1a)',
            'md_a': r'(?i)(item\s+7\.?\s*[:\-]?\s*management\'?s?\s+discussion|md&a)',
            'financial_statements': r'(?i)(item\s+8\.?\s*[:\-]?\s*financial\s+statements|part\s+ii\s*[:\-]?\s*item\s+8)',
            'controls': r'(?i)(item\s+9a\.?\s*[:\-]?\s*controls\s+and\s+procedures)',
            'executive_compensation': r'(?i)(item\s+11\.?\s*[:\-]?\s*executive\s+compensation)',
            'security_ownership': r'(?i)(item\s+12\.?\s*[:\-]?\s*security\s+ownership)',
            'related_party': r'(?i)(item\s+13\.?\s*[:\-]?\s*related\s+party)',
            'principal_accounting': r'(?i)(item\s+14\.?\s*[:\-]?\s*principal\s+accounting)',
            'exhibits': r'(?i)(item\s+15\.?\s*[:\-]?\s*exhibits)'
        }
        
        # Financial metrics patterns
        self.financial_patterns = {
            'revenue': r'(?i)(revenue|net\s+revenue|total\s+revenue|net\s+sales)',
            'gross_margin': r'(?i)(gross\s+margin|gross\s+profit)',
            'operating_margin': r'(?i)(operating\s+margin|operating\s+income)',
            'net_income': r'(?i)(net\s+income|net\s+earnings)',
            'rd_spending': r'(?i)(research\s+and\s+development|r&d|research\s+and\s+development\s+expenses)',
            'cloud_revenue': r'(?i)(cloud\s+revenue|azure\s+revenue|google\s+cloud|aws\s+revenue)',
            'data_center_revenue': r'(?i)(data\s+center\s+revenue|datacenter\s+revenue)',
            'advertising_revenue': r'(?i)(advertising\s+revenue|search\s+revenue|ads\s+revenue)'
        }
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text content"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove HTML tags if any
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove excessive newlines
        text = re.sub(r'\n+', '\n', text)
        
        # Remove page numbers and headers
        text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
        
        return text.strip()
    
    def extract_sections(self, text: str, company: str, year: int) -> List[DocumentSection]:
        """Extract key sections from 10-K text"""
        sections = []
        lines = text.split('\n')
        
        for section_name, pattern in self.section_patterns.items():
            for i, line in enumerate(lines):
                if re.search(pattern, line):
                    # Find the end of this section
                    end_line = self._find_section_end(lines, i, section_name)
                    
                    # Extract content
                    content_lines = lines[i:end_line]
                    content = '\n'.join(content_lines)
                    content = self.clean_text(content)
                    
                    if len(content) > 100:  # Only include substantial sections
                        section = DocumentSection(
                            title=section_name,
                            content=content,
                            start_line=i,
                            end_line=end_line,
                            company=company,
                            year=year
                        )
                        sections.append(section)
                    break
        
        return sections
    
    def _find_section_end(self, lines: List[str], start_idx: int, section_name: str) -> int:
        """Find the end of a section by looking for the next section header"""
        # Look for next item pattern
        next_item_pattern = r'(?i)item\s+\d+[a-z]?\.?\s*[:\-]'
        
        for i in range(start_idx + 1, len(lines)):
            if re.search(next_item_pattern, lines[i]):
                return i
        
        # If no next item found, look for other section indicators
        section_end_patterns = [
            r'(?i)signature',
            r'(?i)exhibit',
            r'(?i)table\s+of\s+contents'
        ]
        
        for i in range(start_idx + 1, len(lines)):
            for pattern in section_end_patterns:
                if re.search(pattern, lines[i]):
                    return i
        
        # Default: return end of document
        return len(lines)
    
    def extract_financial_metrics(self, text: str) -> Dict[str, List[str]]:
        """Extract financial metrics and their context"""
        metrics = {}
        
        for metric_name, pattern in self.financial_patterns.items():
            matches = []
            for match in re.finditer(pattern, text, re.IGNORECASE):
                # Extract context around the match
                start = max(0, match.start() - 200)
                end = min(len(text), match.end() + 200)
                context = text[start:end]
                matches.append(context.strip())
            
            if matches:
                metrics[metric_name] = matches
        
        return metrics
    
    def process_filing(self, filepath: str) -> Tuple[str, List[DocumentSection], Dict[str, List[str]]]:
        """Process a single 10-K filing file"""
        # Extract company and year from filename
        filename = os.path.basename(filepath)
        parts = filename.replace('_10K.txt', '').split('_')
        company = parts[0]
        year = int(parts[1])
        
        # Read file
        with open(filepath, 'r', encoding='utf-8') as f:
            text = f.read()
        
        # Clean text
        cleaned_text = self.clean_text(text)
        
        # Extract sections
        sections = self.extract_sections(cleaned_text, company, year)
        
        # Extract financial metrics
        financial_metrics = self.extract_financial_metrics(cleaned_text)
        
        return cleaned_text, sections, financial_metrics
    
    def process_all_filings(self, data_dir: str = "data") -> Dict[str, Dict]:
        """Process all 10-K filings in the data directory"""
        results = {}
        
        if not os.path.exists(data_dir):
            print(f"Data directory {data_dir} not found. Please run the downloader first.")
            return results
        
        for filename in os.listdir(data_dir):
            if filename.endswith('_10K.txt'):
                filepath = os.path.join(data_dir, filename)
                print(f"Processing {filename}...")
                
                try:
                    text, sections, metrics = self.process_filing(filepath)
                    
                    # Store results
                    key = filename.replace('_10K.txt', '')
                    results[key] = {
                        'text': text,
                        'sections': sections,
                        'financial_metrics': metrics,
                        'filepath': filepath
                    }
                    
                    print(f"  ✓ Extracted {len(sections)} sections and {len(metrics)} metric types")
                    
                except Exception as e:
                    print(f"  ✗ Error processing {filename}: {e}")
        
        return results

def main():
    processor = TextProcessor()
    results = processor.process_all_filings()
    
    print(f"\nProcessed {len(results)} filings:")
    for key, data in results.items():
        print(f"  {key}: {len(data['sections'])} sections, {len(data['financial_metrics'])} metric types")

if __name__ == "__main__":
    main()