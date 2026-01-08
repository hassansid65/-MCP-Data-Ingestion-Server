"""
JSON Processor
Handles JSON files and structured data
"""
import json
from typing import Dict, List, Any
from pathlib import Path
from .base_processor import BaseProcessor


class JSONProcessor(BaseProcessor):
    """Process JSON files"""
    
    def __init__(self):
        super().__init__()
        self.source_type = "json"
    
    def process(self, source: str) -> List[Dict[str, Any]]:
        """
        Process JSON file
        
        Args:
            source: Path to JSON file
            
        Returns:
            List of structured chunks
        """
        chunks = []
        file_path = Path(source)
        
        try:
            with open(source, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Handle different JSON structures
            if isinstance(data, list):
                chunks.extend(self._process_list(data, file_path))
            elif isinstance(data, dict):
                chunks.extend(self._process_dict(data, file_path))
            else:
                # Single value
                chunks.append(self._create_chunk(
                    file_path.name,
                    "root",
                    str(data),
                    "Single value data"
                ))
        
        except Exception as e:
            raise Exception(f"Error processing JSON {source}: {str(e)}")
        
        return chunks
    
    def _process_list(self, data: List, file_path: Path) -> List[Dict[str, Any]]:
        """Process JSON list"""
        chunks = []
        
        # Group similar items
        if data and isinstance(data[0], dict):
            # List of objects - create table
            table_data = self._list_to_table(data)
            context = f"List of {len(data)} structured items"
            
            chunk = self._create_chunk(
                file_path.name,
                "root",
                table_data,
                context
            )
            chunks.append(chunk)
        else:
            # List of primitives
            list_markdown = "\n".join(f"- {item}" for item in data)
            chunk = self._create_chunk(
                file_path.name,
                "root",
                list_markdown,
                f"List of {len(data)} items"
            )
            chunks.append(chunk)
        
        return chunks
    
    def _process_dict(self, data: Dict, file_path: Path, parent_key: str = "root") -> List[Dict[str, Any]]:
        """Process JSON dictionary"""
        chunks = []
        
        for key, value in data.items():
            section_key = f"{parent_key}.{key}" if parent_key != "root" else key
            
            if isinstance(value, dict):
                # Nested dictionary
                if self._is_flat_dict(value):
                    # Convert to markdown
                    markdown = self._dict_to_markdown(value)
                    context = f"Configuration or settings for '{key}'"
                    
                    chunk = self._create_chunk(
                        file_path.name,
                        section_key,
                        markdown,
                        context
                    )
                    chunks.append(chunk)
                else:
                    # Recursively process
                    chunks.extend(self._process_dict(value, file_path, section_key))
            
            elif isinstance(value, list):
                # List value
                if value and isinstance(value[0], dict):
                    table_data = self._list_to_table(value)
                    context = f"Table data for '{key}' with {len(value)} entries"
                    
                    chunk = self._create_chunk(
                        file_path.name,
                        section_key,
                        table_data,
                        context
                    )
                    chunks.append(chunk)
                else:
                    list_markdown = "\n".join(f"- {item}" for item in value)
                    chunk = self._create_chunk(
                        file_path.name,
                        section_key,
                        list_markdown,
                        f"List for '{key}'"
                    )
                    chunks.append(chunk)
            
            else:
                # Primitive value
                chunk = self._create_chunk(
                    file_path.name,
                    section_key,
                    f"**{key}**: {value}",
                    f"Value for '{key}'"
                )
                chunks.append(chunk)
        
        return chunks
    
    def _is_flat_dict(self, d: Dict) -> bool:
        """Check if dictionary has only primitive values"""
        return all(not isinstance(v, (dict, list)) for v in d.values())
    
    def _dict_to_markdown(self, d: Dict) -> str:
        """Convert flat dictionary to markdown"""
        lines = []
        for key, value in d.items():
            lines.append(f"- **{key}**: {value}")
        return "\n".join(lines)
    
    def _list_to_table(self, items: List[Dict]) -> str:
        """Convert list of dictionaries to markdown table"""
        if not items:
            return ""
        
        # Get all unique keys
        all_keys = set()
        for item in items:
            all_keys.update(item.keys())
        
        headers = sorted(all_keys)
        
        # Create table
        table = [headers]
        for item in items:
            row = [str(item.get(key, "")) for key in headers]
            table.append(row)
        
        return self.extract_tables_as_markdown([table])
    
    def _create_chunk(self, source_name: str, section: str, data: str, context: str) -> Dict[str, Any]:
        """Create a chunk with metadata"""
        markdown_chunk = self.create_markdown_chunk(
            source_name=source_name,
            context=context,
            data=data,
            page_section=section
        )
        
        return {
            'content': markdown_chunk,
            'metadata': {
                'source': source_name,
                'source_type': self.source_type,
                'section': section
            }
        }
