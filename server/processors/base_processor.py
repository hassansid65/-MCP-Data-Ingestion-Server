"""
Base Processor Class
All data processors inherit from this class
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Any
from pathlib import Path


class BaseProcessor(ABC):
    """Base class for all data processors"""
    
    def __init__(self):
        self.source_type = "unknown"
    
    @abstractmethod
    def process(self, source: str) -> List[Dict[str, Any]]:
        """
        Process the data source and return structured chunks
        
        Args:
            source: File path or URL
            
        Returns:
            List of structured data chunks with metadata
        """
        pass
    
    def create_markdown_chunk(
        self,
        source_name: str,
        context: str,
        data: str,
        conditions: List[str] = None,
        page_section: str = None
    ) -> str:
        """
        Create a standardized markdown chunk
        
        Args:
            source_name: Name of the source file/URL
            context: Brief explanation of the section
            data: Main content (tables, text, etc.)
            conditions: List of conditions/notes
            page_section: Page number or section identifier
            
        Returns:
            Formatted markdown string
        """
        conditions = conditions or []
        
        markdown = f"""## 📄 Source
- Type: {self.source_type}
- File / URL: {source_name}
"""
        
        if page_section:
            markdown += f"- Page / Section: {page_section}\n"
        
        markdown += f"""
## 🧩 Context
{context}

## 📊 Data
{data}
"""
        
        if conditions:
            markdown += "\n## ⚠️ Conditions / Notes\n"
            for condition in conditions:
                markdown += f"- {condition}\n"
        
        markdown += "\n> ⚠️ If information is NOT explicitly present above, it MUST be treated as unavailable.\n"
        
        return markdown
    
    def extract_tables_as_markdown(self, tables: List[List[str]]) -> str:
        """
        Convert table data to markdown format
        
        Args:
            tables: List of tables, each table is a list of rows
            
        Returns:
            Markdown formatted table
        """
        if not tables:
            return ""
        
        markdown_tables = []
        
        for table in tables:
            if not table or len(table) < 2:
                continue
            
            # Header row
            header = table[0]
            markdown_table = "| " + " | ".join(str(cell) for cell in header) + " |\n"
            markdown_table += "| " + " | ".join(["---"] * len(header)) + " |\n"
            
            # Data rows
            for row in table[1:]:
                # Pad row if needed
                padded_row = row + [""] * (len(header) - len(row))
                markdown_table += "| " + " | ".join(str(cell) for cell in padded_row[:len(header)]) + " |\n"
            
            markdown_tables.append(markdown_table)
        
        return "\n\n".join(markdown_tables)
