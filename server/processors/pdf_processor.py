"""
PDF Processor
Handles PDF files with table extraction
"""
import pdfplumber
from typing import Dict, List, Any
from pathlib import Path
from .base_processor import BaseProcessor


class PDFProcessor(BaseProcessor):
    """Process PDF files with table-aware extraction"""
    
    def __init__(self):
        super().__init__()
        self.source_type = "pdf"
    
    def process(self, source: str) -> List[Dict[str, Any]]:
        """
        Process PDF file and extract structured content
        
        Args:
            source: Path to PDF file
            
        Returns:
            List of structured chunks
        """
        chunks = []
        file_path = Path(source)
        
        try:
            with pdfplumber.open(source) as pdf:
                for page_num, page in enumerate(pdf.pages, start=1):
                    # Extract text
                    text = page.extract_text() or ""
                    
                    # Extract tables
                    tables = page.extract_tables()
                    
                    if tables:
                        # Process each table separately
                        for table_idx, table in enumerate(tables):
                            table_markdown = self.extract_tables_as_markdown([table])
                            
                            # Determine context from surrounding text
                            context = self._extract_table_context(text, table_idx)
                            
                            markdown_chunk = self.create_markdown_chunk(
                                source_name=file_path.name,
                                context=context,
                                data=table_markdown,
                                page_section=f"Page {page_num}, Table {table_idx + 1}"
                            )
                            
                            chunks.append({
                                'content': markdown_chunk,
                                'metadata': {
                                    'source': str(file_path),
                                    'source_type': self.source_type,
                                    'page': page_num,
                                    'table_index': table_idx,
                                    'has_table': True
                                }
                            })
                    
                    # Process text content (non-table)
                    if text.strip():
                        # Split into paragraphs
                        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
                        
                        for para_idx, paragraph in enumerate(paragraphs):
                            if len(paragraph) > 50:  # Skip very short paragraphs
                                context = self._generate_context(paragraph)
                                
                                markdown_chunk = self.create_markdown_chunk(
                                    source_name=file_path.name,
                                    context=context,
                                    data=paragraph,
                                    page_section=f"Page {page_num}"
                                )
                                
                                chunks.append({
                                    'content': markdown_chunk,
                                    'metadata': {
                                        'source': str(file_path),
                                        'source_type': self.source_type,
                                        'page': page_num,
                                        'paragraph_index': para_idx,
                                        'has_table': False
                                    }
                                })
        
        except Exception as e:
            raise Exception(f"Error processing PDF {source}: {str(e)}")
        
        return chunks
    
    def _extract_table_context(self, text: str, table_idx: int) -> str:
        """Extract context for a table from surrounding text"""
        lines = text.split('\n')
        
        # Look for headers or titles near the table
        keywords = ['price', 'pricing', 'plan', 'rate', 'cost', 'fee', 'package', 'offer']
        
        for line in lines[:10]:  # Check first 10 lines
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in keywords):
                return f"Table containing {line.strip()}"
        
        return f"Data table from document"
    
    def _generate_context(self, text: str) -> str:
        """Generate context description from text content"""
        # Take first sentence or first 100 characters
        first_sentence = text.split('.')[0] if '.' in text else text[:100]
        return f"Content section: {first_sentence.strip()}..."
