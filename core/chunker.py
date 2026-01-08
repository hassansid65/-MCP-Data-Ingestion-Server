"""
Semantic Chunker
Table-aware and context-preserving chunking
"""
from typing import List, Dict, Any
import re


class SemanticChunker:
    """Intelligent chunking that preserves semantic meaning"""
    
    def __init__(self, chunk_size: int = 1000, overlap: int = 200, min_size: int = 100):
        """
        Initialize chunker
        
        Args:
            chunk_size: Target chunk size in characters
            overlap: Overlap between chunks
            min_size: Minimum chunk size
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.min_size = min_size
    
    def chunk_markdown(self, markdown: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Chunk markdown while preserving structure
        
        Args:
            markdown: Markdown content
            metadata: Metadata for the chunk
            
        Returns:
            List of chunks with metadata
        """
        # Check if content has tables
        has_table = self._has_table(markdown)
        
        if has_table:
            # Don't split tables - return as single chunk
            return [{
                'content': markdown,
                'metadata': {**metadata, 'chunk_index': 0, 'has_table': True}
            }]
        
        # For non-table content, do semantic chunking
        chunks = self._semantic_split(markdown)
        
        result = []
        for idx, chunk in enumerate(chunks):
            result.append({
                'content': chunk,
                'metadata': {**metadata, 'chunk_index': idx, 'has_table': False}
            })
        
        return result
    
    def _has_table(self, text: str) -> bool:
        """Check if text contains markdown table"""
        # Look for markdown table pattern
        lines = text.split('\n')
        for i, line in enumerate(lines):
            if '|' in line and i + 1 < len(lines):
                next_line = lines[i + 1]
                if re.match(r'\|[\s\-:]+\|', next_line):
                    return True
        return False
    
    def _semantic_split(self, text: str) -> List[str]:
        """
        Split text semantically
        
        Args:
            text: Text to split
            
        Returns:
            List of chunks
        """
        # Split by sections first
        sections = re.split(r'\n## ', text)
        
        chunks = []
        current_chunk = ""
        
        for section in sections:
            if not section.strip():
                continue
            
            # Add section marker back
            if not section.startswith('##'):
                section = '## ' + section
            
            # Check if adding this section exceeds chunk size
            if len(current_chunk) + len(section) > self.chunk_size and current_chunk:
                # Save current chunk
                chunks.append(current_chunk.strip())
                
                # Start new chunk with overlap
                overlap_text = self._get_overlap(current_chunk)
                current_chunk = overlap_text + '\n\n' + section
            else:
                current_chunk += '\n\n' + section if current_chunk else section
        
        # Add last chunk
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _get_overlap(self, text: str) -> str:
        """Get overlap text from end of chunk"""
        if len(text) <= self.overlap:
            return text
        
        # Try to find sentence boundary
        overlap_start = len(text) - self.overlap
        sentences = text[overlap_start:].split('. ')
        
        if len(sentences) > 1:
            return '. '.join(sentences[1:])
        
        return text[-self.overlap:]
