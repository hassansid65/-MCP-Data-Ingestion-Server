"""
Web Processor
Handles web scraping and HTML content
"""
import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Any
from urllib.parse import urlparse
from .base_processor import BaseProcessor


class WebProcessor(BaseProcessor):
    """Process web pages and HTML content"""
    
    def __init__(self):
        super().__init__()
        self.source_type = "web"
    
    def process(self, source: str) -> List[Dict[str, Any]]:
        """
        Process web URL
        
        Args:
            source: URL to scrape
            
        Returns:
            List of structured chunks
        """
        chunks = []
        
        try:
            # Fetch the page
            response = requests.get(source, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header']):
                element.decompose()
            
            # Extract title
            title = soup.find('title')
            page_title = title.get_text().strip() if title else urlparse(source).netloc
            
            # Extract main content
            main_content = soup.find('main') or soup.find('article') or soup.find('body')
            
            if main_content:
                # Process headings and sections
                sections = self._extract_sections(main_content, page_title, source)
                chunks.extend(sections)
                
                # Extract tables
                tables = main_content.find_all('table')
                for idx, table in enumerate(tables):
                    table_chunk = self._process_table(table, page_title, source, idx)
                    if table_chunk:
                        chunks.append(table_chunk)
        
        except Exception as e:
            raise Exception(f"Error processing web page {source}: {str(e)}")
        
        return chunks
    
    def _extract_sections(self, content, page_title: str, url: str) -> List[Dict[str, Any]]:
        """Extract sections based on headings"""
        chunks = []
        current_heading = None
        current_content = []
        
        for element in content.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'ul', 'ol']):
            if element.name in ['h1', 'h2', 'h3', 'h4']:
                # Save previous section
                if current_content:
                    chunk = self._create_section_chunk(
                        page_title,
                        url,
                        current_heading or "Introduction",
                        current_content
                    )
                    chunks.append(chunk)
                
                # Start new section
                current_heading = element.get_text().strip()
                current_content = []
            
            else:
                # Add content to current section
                text = element.get_text().strip()
                if text:
                    if element.name in ['ul', 'ol']:
                        # Format lists
                        items = element.find_all('li')
                        for item in items:
                            current_content.append(f"- {item.get_text().strip()}")
                    else:
                        current_content.append(text)
        
        # Save last section
        if current_content:
            chunk = self._create_section_chunk(
                page_title,
                url,
                current_heading or "Content",
                current_content
            )
            chunks.append(chunk)
        
        return chunks
    
    def _create_section_chunk(self, page_title: str, url: str, heading: str, content: List[str]) -> Dict[str, Any]:
        """Create a chunk for a section"""
        content_text = "\n\n".join(content)
        
        markdown_chunk = self.create_markdown_chunk(
            source_name=url,
            context=f"Section '{heading}' from page '{page_title}'",
            data=content_text,
            page_section=heading
        )
        
        return {
            'content': markdown_chunk,
            'metadata': {
                'source': url,
                'source_type': self.source_type,
                'page_title': page_title,
                'section': heading
            }
        }
    
    def _process_table(self, table_element, page_title: str, url: str, idx: int) -> Dict[str, Any]:
        """Process HTML table"""
        rows = []
        
        # Extract headers
        headers = []
        thead = table_element.find('thead')
        if thead:
            header_cells = thead.find_all(['th', 'td'])
            headers = [cell.get_text().strip() for cell in header_cells]
        
        # Extract data rows
        tbody = table_element.find('tbody') or table_element
        for row in tbody.find_all('tr'):
            cells = row.find_all(['td', 'th'])
            if cells:
                row_data = [cell.get_text().strip() for cell in cells]
                if not headers and not rows:
                    # First row might be headers
                    headers = row_data
                else:
                    rows.append(row_data)
        
        if not rows:
            return None
        
        # Create table
        table_data = [headers] + rows if headers else rows
        table_markdown = self.extract_tables_as_markdown([table_data])
        
        markdown_chunk = self.create_markdown_chunk(
            source_name=url,
            context=f"Table {idx + 1} from page '{page_title}'",
            data=table_markdown,
            page_section=f"Table {idx + 1}"
        )
        
        return {
            'content': markdown_chunk,
            'metadata': {
                'source': url,
                'source_type': self.source_type,
                'page_title': page_title,
                'table_index': idx,
                'has_table': True
            }
        }
