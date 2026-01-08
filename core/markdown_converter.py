"""
Markdown Converter
Ensures all content is in proper markdown format
"""
from typing import Dict, List, Any
import re


class MarkdownConverter:
    """Convert and validate markdown structure"""
    
    def __init__(self):
        self.required_sections = ['📄 Source', '🧩 Context', '📊 Data']
    
    def validate_chunk(self, markdown: str) -> bool:
        """
        Validate that markdown chunk has required structure
        
        Args:
            markdown: Markdown string to validate
            
        Returns:
            True if valid, False otherwise
        """
        for section in self.required_sections:
            if f"## {section}" not in markdown:
                return False
        return True
    
    def enhance_markdown(self, markdown: str) -> str:
        """
        Enhance markdown with better formatting
        
        Args:
            markdown: Raw markdown
            
        Returns:
            Enhanced markdown
        """
        # Ensure proper spacing
        markdown = re.sub(r'\n{3,}', '\n\n', markdown)
        
        # Ensure headers have proper spacing
        markdown = re.sub(r'(##[^\n]+)\n([^\n])', r'\1\n\n\2', markdown)
        
        # Clean up list formatting
        markdown = re.sub(r'\n-\s+', '\n- ', markdown)
        
        return markdown.strip()
    
    def extract_metadata_from_markdown(self, markdown: str) -> Dict[str, Any]:
        """
        Extract metadata from markdown chunk
        
        Args:
            markdown: Markdown string
            
        Returns:
            Dictionary of metadata
        """
        metadata = {}
        
        # Extract source type
        type_match = re.search(r'- Type:\s*(\w+)', markdown)
        if type_match:
            metadata['type'] = type_match.group(1)
        
        # Extract file/URL
        file_match = re.search(r'- File / URL:\s*(.+)', markdown)
        if file_match:
            metadata['source'] = file_match.group(1).strip()
        
        # Extract page/section
        section_match = re.search(r'- Page / Section:\s*(.+)', markdown)
        if section_match:
            metadata['section'] = section_match.group(1).strip()
        
        # Check for tables
        metadata['has_table'] = '|' in markdown and '---' in markdown
        
        return metadata
