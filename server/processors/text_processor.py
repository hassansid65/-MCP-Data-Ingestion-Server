"""
Text Processor
Handles plain text files
"""
from typing import Dict, List, Any
from pathlib import Path
from .base_processor import BaseProcessor


class TextProcessor(BaseProcessor):
    """Process plain text files"""
    
    def __init__(self):
        super().__init__()
        self.source_type = "txt"
    
    def process(self, source: str) -> List[Dict[str, Any]]:
        """
        Process text file
        
        Args:
            source: Path to text file
            
        Returns:
            List of structured chunks
        """
        chunks = []
        file_path = Path(source)
        
        try:
            with open(source, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Split by double newlines (paragraphs)
            paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
            
            for idx, paragraph in enumerate(paragraphs):
                if len(paragraph) < 50:  # Skip very short paragraphs
                    continue
                
                # Generate context from first line or sentence
                context = self._generate_context(paragraph)
                
                markdown_chunk = self.create_markdown_chunk(
                    source_name=file_path.name,
                    context=context,
                    data=paragraph,
                    page_section=f"Paragraph {idx + 1}"
                )
                
                chunks.append({
                    'content': markdown_chunk,
                    'metadata': {
                        'source': str(file_path),
                        'source_type': self.source_type,
                        'paragraph_index': idx
                    }
                })
        
        except Exception as e:
            raise Exception(f"Error processing text file {source}: {str(e)}")
        
        return chunks
    
    def _generate_context(self, text: str) -> str:
        """Generate context from text"""
        # Take first sentence or first 100 characters
        first_line = text.split('\n')[0] if '\n' in text else text
        first_sentence = first_line.split('.')[0] if '.' in first_line else first_line[:100]
        return f"Text content: {first_sentence.strip()}..."
