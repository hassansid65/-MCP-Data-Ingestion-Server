"""
Excel/CSV Processor
Handles Excel and CSV files with pricing data
"""
import pandas as pd
from typing import Dict, List, Any
from pathlib import Path
from .base_processor import BaseProcessor


class ExcelProcessor(BaseProcessor):
    """Process Excel and CSV files"""
    
    def __init__(self):
        super().__init__()
        self.source_type = "excel"
    
    def process(self, source: str) -> List[Dict[str, Any]]:
        """
        Process Excel/CSV file
        
        Args:
            source: Path to Excel/CSV file
            
        Returns:
            List of structured chunks
        """
        chunks = []
        file_path = Path(source)
        
        try:
            # Determine file type
            if file_path.suffix.lower() == '.csv':
                dfs = {'Sheet1': pd.read_csv(source)}
                self.source_type = "csv"
            else:
                # Read all sheets
                dfs = pd.read_excel(source, sheet_name=None)
                self.source_type = "excel"
            
            # Process each sheet
            for sheet_name, df in dfs.items():
                if df.empty:
                    continue
                
                # Convert DataFrame to markdown table
                table_markdown = self._dataframe_to_markdown(df)
                
                # Detect if this is pricing data
                is_pricing = self._detect_pricing_data(df)
                
                # Generate context
                context = self._generate_sheet_context(sheet_name, df, is_pricing)
                
                # Extract conditions from data
                conditions = self._extract_conditions(df)
                
                markdown_chunk = self.create_markdown_chunk(
                    source_name=file_path.name,
                    context=context,
                    data=table_markdown,
                    conditions=conditions,
                    page_section=f"Sheet: {sheet_name}"
                )
                
                chunks.append({
                    'content': markdown_chunk,
                    'metadata': {
                        'source': str(file_path),
                        'source_type': self.source_type,
                        'sheet_name': sheet_name,
                        'is_pricing': is_pricing,
                        'row_count': len(df),
                        'column_count': len(df.columns)
                    }
                })
        
        except Exception as e:
            raise Exception(f"Error processing {self.source_type.upper()} {source}: {str(e)}")
        
        return chunks
    
    def _dataframe_to_markdown(self, df: pd.DataFrame) -> str:
        """Convert pandas DataFrame to markdown table"""
        # Clean column names
        df.columns = [str(col).strip() for col in df.columns]
        
        # Convert to markdown
        markdown = df.to_markdown(index=False)
        return markdown if markdown else ""
    
    def _detect_pricing_data(self, df: pd.DataFrame) -> bool:
        """Detect if DataFrame contains pricing information"""
        pricing_keywords = [
            'price', 'cost', 'rate', 'fee', 'amount', 'charge',
            'plan', 'package', 'tier', 'subscription', 'payment'
        ]
        
        # Check column names
        columns_str = ' '.join(str(col).lower() for col in df.columns)
        
        return any(keyword in columns_str for keyword in pricing_keywords)
    
    def _generate_sheet_context(self, sheet_name: str, df: pd.DataFrame, is_pricing: bool) -> str:
        """Generate context description for sheet"""
        if is_pricing:
            return f"Pricing data from sheet '{sheet_name}' with {len(df)} entries"
        else:
            return f"Data table from sheet '{sheet_name}' containing {len(df)} rows and {len(df.columns)} columns"
    
    def _extract_conditions(self, df: pd.DataFrame) -> List[str]:
        """Extract conditions or notes from DataFrame"""
        conditions = []
        
        # Look for columns that might contain conditions
        condition_keywords = ['note', 'condition', 'remark', 'comment', 'validity', 'terms']
        
        for col in df.columns:
            col_lower = str(col).lower()
            if any(keyword in col_lower for keyword in condition_keywords):
                # Extract unique non-null values
                unique_values = df[col].dropna().unique()
                for value in unique_values[:5]:  # Limit to 5 conditions
                    if str(value).strip():
                        conditions.append(str(value).strip())
        
        return conditions
