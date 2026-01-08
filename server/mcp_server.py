"""
MCP Data Ingestion Server
Main server implementation
"""
import asyncio
from typing import Any, Dict, List
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp.server import Server
from mcp.types import Resource, Tool, TextContent
from pydantic import AnyUrl

from server.config import *
from server.processors import (
    PDFProcessor, ExcelProcessor, JSONProcessor,
    WebProcessor, TextProcessor, DocProcessor
)
from core import MarkdownConverter, SemanticChunker, BGEEmbedder, MilvusStore


class DataIngestionServer:
    """MCP Server for data ingestion and embedding"""
    
    def __init__(self):
        self.server = Server(MCP_SERVER_NAME)
        self.processors = {
            'pdf': PDFProcessor(),
            'excel': ExcelProcessor(),
            'csv': ExcelProcessor(),
            'json': JSONProcessor(),
            'web': WebProcessor(),
            'txt': TextProcessor(),
            'doc': DocProcessor(),
            'docx': DocProcessor()
        }
        
        self.markdown_converter = MarkdownConverter()
        self.chunker = SemanticChunker(CHUNK_SIZE, CHUNK_OVERLAP, MIN_CHUNK_SIZE)
        self.embedder = BGEEmbedder(EMBEDDING_MODEL, BATCH_SIZE)
        self.vector_store = MilvusStore(MILVUS_HOST, MILVUS_PORT, MILVUS_COLLECTION)
        
        # Storage for processed chunks (in-memory for demo)
        self.processed_chunks = []
        
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup MCP handlers"""
        
        @self.server.list_resources()
        async def list_resources() -> List[Resource]:
            """List available resources (processed chunks)"""
            resources = []
            
            for idx, chunk in enumerate(self.processed_chunks):
                resources.append(Resource(
                    uri=AnyUrl(f"chunk://{idx}"),
                    name=f"Chunk {idx}: {chunk['metadata'].get('source', 'unknown')}",
                    mimeType="text/markdown",
                    description=f"Processed chunk from {chunk['metadata'].get('source_type', 'unknown')} source"
                ))
            
            return resources
        
        @self.server.read_resource()
        async def read_resource(uri: AnyUrl) -> str:
            """Read a specific resource"""
            # Extract chunk index from URI
            chunk_id = int(str(uri).split('/')[-1])
            
            if 0 <= chunk_id < len(self.processed_chunks):
                return self.processed_chunks[chunk_id]['content']
            
            raise ValueError(f"Chunk {chunk_id} not found")
        
        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """List available tools"""
            return [
                Tool(
                    name="ingest_file",
                    description="Ingest a file (PDF, Excel, CSV, JSON, TXT, DOC/DOCX) and store embeddings",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "Path to the file to ingest"
                            }
                        },
                        "required": ["file_path"]
                    }
                ),
                Tool(
                    name="ingest_url",
                    description="Ingest content from a URL and store embeddings",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "URL to scrape and ingest"
                            }
                        },
                        "required": ["url"]
                    }
                ),
                Tool(
                    name="search",
                    description="Search for similar content using semantic search",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query"
                            },
                            "top_k": {
                                "type": "integer",
                                "description": "Number of results to return",
                                "default": 5
                            },
                            "source_type": {
                                "type": "string",
                                "description": "Filter by source type (pdf, excel, json, web, txt, doc)",
                                "default": None
                            }
                        },
                        "required": ["query"]
                    }
                ),
                Tool(
                    name="list_documents",
                    description="List all ingested documents",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of documents to return",
                                "default": 100
                            }
                        }
                    }
                )
            ]
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Any) -> List[TextContent]:
            """Handle tool calls"""
            
            if name == "ingest_file":
                return await self._ingest_file(arguments["file_path"])
            
            elif name == "ingest_url":
                return await self._ingest_url(arguments["url"])
            
            elif name == "search":
                query = arguments["query"]
                top_k = arguments.get("top_k", 5)
                source_type = arguments.get("source_type")
                return await self._search(query, top_k, source_type)
            
            elif name == "list_documents":
                limit = arguments.get("limit", 100)
                return await self._list_documents(limit)
            
            raise ValueError(f"Unknown tool: {name}")
    
    async def _ingest_file(self, file_path: str) -> List[TextContent]:
        """Ingest a file"""
        try:
            path = Path(file_path)
            
            if not path.exists():
                return [TextContent(
                    type="text",
                    text=f"Error: File not found: {file_path}"
                )]
            
            # Determine processor
            ext = path.suffix.lower().lstrip('.')
            processor = self.processors.get(ext)
            
            if not processor:
                return [TextContent(
                    type="text",
                    text=f"Error: Unsupported file type: {ext}"
                )]
            
            # Process file
            chunks = processor.process(str(path))
            
            # Generate embeddings and store
            await self._process_and_store_chunks(chunks)
            
            return [TextContent(
                type="text",
                text=f"✓ Successfully ingested {len(chunks)} chunks from {path.name}"
            )]
        
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error ingesting file: {str(e)}"
            )]
    
    async def _ingest_url(self, url: str) -> List[TextContent]:
        """Ingest content from URL"""
        try:
            processor = self.processors['web']
            chunks = processor.process(url)
            
            await self._process_and_store_chunks(chunks)
            
            return [TextContent(
                type="text",
                text=f"✓ Successfully ingested {len(chunks)} chunks from {url}"
            )]
        
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error ingesting URL: {str(e)}"
            )]
    
    async def _process_and_store_chunks(self, chunks: List[Dict[str, Any]]):
        """Process chunks and store embeddings"""
        # Store chunks
        self.processed_chunks.extend(chunks)
        
        # Extract content for embedding
        contents = [chunk['content'] for chunk in chunks]
        
        # Generate embeddings
        embeddings = self.embedder.embed_texts(contents)
        
        # Store in Milvus
        metadata_list = [chunk['metadata'] for chunk in chunks]
        self.vector_store.insert_embeddings(embeddings, contents, metadata_list)
    
    async def _search(self, query: str, top_k: int, source_type: str = None) -> List[TextContent]:
        """Search for similar content"""
        try:
            # Generate query embedding
            query_embedding = self.embedder.embed_single(query)
            
            # Build filter
            filter_expr = None
            if source_type:
                filter_expr = f'source_type == "{source_type}"'
            
            # Search
            results = self.vector_store.search(query_embedding, top_k, filter_expr)
            
            # Format results
            response = f"Found {len(results)} results:\n\n"
            
            for idx, result in enumerate(results, 1):
                response += f"--- Result {idx} (similarity: {result['distance']:.4f}) ---\n"
                response += f"Source: {result['source']}\n"
                response += f"Type: {result['source_type']}\n\n"
                response += result['content'][:500] + "...\n\n"
            
            return [TextContent(type="text", text=response)]
        
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error searching: {str(e)}"
            )]
    
    async def _list_documents(self, limit: int) -> List[TextContent]:
        """List all documents"""
        try:
            documents = self.vector_store.get_all_documents(limit)
            
            response = f"Total documents: {len(documents)}\n\n"
            
            for doc in documents:
                response += f"ID: {doc['id']}\n"
                response += f"Source: {doc['source']}\n"
                response += f"Type: {doc['source_type']}\n"
                response += f"Preview: {doc['content'][:200]}...\n\n"
            
            return [TextContent(type="text", text=response)]
        
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error listing documents: {str(e)}"
            )]
    
    async def run(self):
        """Run the server"""
        # Initialize components
        print("Initializing MCP Data Ingestion Server...")
        
        # Connect to Milvus
        self.vector_store.connect()
        self.vector_store.create_collection()
        
        # Load embedding model
        self.embedder.load_model()
        
        print(f"✓ Server ready: {MCP_SERVER_NAME} v{MCP_SERVER_VERSION}")
        
        # Run server
        from mcp.server.stdio import stdio_server
        
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


def main():
    """Main entry point"""
    server = DataIngestionServer()
    asyncio.run(server.run())


if __name__ == "__main__":
    main()
