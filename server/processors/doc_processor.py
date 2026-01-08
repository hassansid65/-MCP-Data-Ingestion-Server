"""
DOC/DOCX Processor
Handles Microsoft Word documents
"""
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from typing import Dict, List, Any
from pathlib import Path
from .base_processor import BaseProcessor


class DocProcessor(BaseProcessor):
    """Process DOC/DOCX files"""
    
    def __init__(self):
        super().__init__()
        self.source_type = "doc"
    
    def process(self, source: str) -> List[Dict[str, Any]]:
        """
        Process Word document
        
        Args:
            source: Path to DOC/DOCX file
            
        Returns:
            List of structured chunks
        """
        chunks = []
        file_path = Path(source)
        
        try:
            doc = Document(source)
            
            current_section = []
            current_heading = None
            section_idx = 0
            
            for element in doc.element.body:
                # Check if it's a paragraph
                if element.tag.endswith('p'):
                    para = Paragraph(element, doc)
                    text = para.text.strip()
                    
                    if not text:
                        continue
                    
                    # Check if it's a heading
                    if para.style.name.startswith('Heading'):
                        # Save previous section
                        if current_section:
                            chunk = self._create_section_chunk(
                                file_path.name,
                                current_heading or "Introduction",
                                current_section,
                                section_idx
                            )
                            chunks.append(chunk)
                            section_idx += 1
                        
                        # Start new section
                        current_heading = text
                        current_section = []
                    else:
                        current_section.append(text)
                
                # Check if it's a table
                elif element.tag.endswith('tbl'):
                    # Save previous section
                    if current_section:
                        chunk = self._create_section_chunk(
                            file_path.name,
                            current_heading or "Content",
                            current_section,
                            section_idx
                        )
                        chunks.append(chunk)
                        current_section = []
                        section_idx += 1
                    
                    # Process table
                    table = Table(element, doc)
                    table_chunk = self._process_table(table, file_path.name, section_idx)
                    if table_chunk:
                        chunks.append(table_chunk)
                        section_idx += 1
            
            # Save last section
            if current_section:
                chunk = self._create_section_chunk(
                    file_path.name,
                    current_heading or "Content",
                    current_section,
                    section_idx
                )
                chunks.append(chunk)
        
        except Exception as e:
            raise Exception(f"Error processing Word document {source}: {str(e)}")
        
        return chunks
    
    def _create_section_chunk(self, source_name: str, heading: str, content: List[str], idx: int) -> Dict[str, Any]:
        """Create chunk for a section"""
        content_text = "\n\n".join(content)
        
        markdown_chunk = self.create_markdown_chunk(
            source_name=source_name,
            context=f"Section '{heading}'",
            data=content_text,
            page_section=f"Section {idx + 1}: {heading}"
        )
        
        return {
            'content': markdown_chunk,
            'metadata': {
                'source': source_name,
                'source_type': self.source_type,
                'section': heading,
                'section_index': idx
            }
        }
    
    def _process_table(self, table: Table, source_name: str, idx: int) -> Dict[str, Any]:
        """Process Word table"""
        table_data = []
        
        for row in table.rows:
            row_data = [cell.text.strip() for cell in row.cells]
            table_data.append(row_data)
        
        if not table_data:
            return None
        
        table_markdown = self.extract_tables_as_markdown([table_data])
        
        markdown_chunk = self.create_markdown_chunk(
            source_name=source_name,
            context=f"Table from document",
            data=table_markdown,
            page_section=f"Table {idx + 1}"
        )
        
        return {
            'content': markdown_chunk,
            'metadata': {
                'source': source_name,
                'source_type': self.source_type,
                'table_index': idx,
                'has_table': True
            }
        }
