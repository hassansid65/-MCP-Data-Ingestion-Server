"""
Milvus Vector Store
Handles vector database operations
"""
from typing import List, Dict, Any
import numpy as np
from pymilvus import (
    connections,
    Collection,
    CollectionSchema,
    FieldSchema,
    DataType,
    utility
)
import json


class MilvusStore:
    """Milvus vector database wrapper"""
    
    def __init__(self, host: str = "localhost", port: str = "19530", collection_name: str = "document_embeddings"):
        """
        Initialize Milvus store
        
        Args:
            host: Milvus host
            port: Milvus port
            collection_name: Collection name
        """
        self.host = host
        self.port = port
        self.collection_name = collection_name
        self.collection = None
        self.embedding_dim = 1024  # BGE-M3 dimension
    
    def connect(self):
        """Connect to Milvus"""
        try:
            connections.connect(
                alias="default",
                host=self.host,
                port=self.port
            )
            print(f"✓ Connected to Milvus at {self.host}:{self.port}")
        except Exception as e:
            print(f"✗ Error connecting to Milvus: {e}")
            raise
    
    def create_collection(self):
        """Create collection with schema"""
        # Check if collection exists
        if utility.has_collection(self.collection_name):
            print(f"Collection '{self.collection_name}' already exists")
            self.collection = Collection(self.collection_name)
            return
        
        # Define schema
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=self.embedding_dim),
            FieldSchema(name="content", dtype=DataType.VARCHAR, max_length=65535),
            FieldSchema(name="metadata", dtype=DataType.VARCHAR, max_length=2000),
            FieldSchema(name="source", dtype=DataType.VARCHAR, max_length=500),
            FieldSchema(name="source_type", dtype=DataType.VARCHAR, max_length=50),
        ]
        
        schema = CollectionSchema(
            fields=fields,
            description="Document embeddings with metadata"
        )
        
        # Create collection
        self.collection = Collection(
            name=self.collection_name,
            schema=schema
        )
        
        # Create index
        index_params = {
            "metric_type": "COSINE",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 128}
        }
        
        self.collection.create_index(
            field_name="embedding",
            index_params=index_params
        )
        
        print(f"✓ Collection '{self.collection_name}' created successfully")
    
    def insert_embeddings(self, embeddings: np.ndarray, contents: List[str], metadata_list: List[Dict[str, Any]]):
        """
        Insert embeddings into Milvus
        
        Args:
            embeddings: Numpy array of embeddings
            contents: List of markdown content
            metadata_list: List of metadata dictionaries
        """
        if self.collection is None:
            self.create_collection()
        
        # Prepare data
        data = [
            embeddings.tolist(),
            contents,
            [json.dumps(meta) for meta in metadata_list],
            [meta.get('source', '') for meta in metadata_list],
            [meta.get('source_type', '') for meta in metadata_list]
        ]
        
        # Insert
        try:
            self.collection.insert(data)
            self.collection.flush()
            print(f"✓ Inserted {len(contents)} embeddings")
        except Exception as e:
            print(f"✗ Error inserting embeddings: {e}")
            raise
    
    def search(self, query_embedding: np.ndarray, top_k: int = 5, filter_expr: str = None) -> List[Dict[str, Any]]:
        """
        Search for similar embeddings
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            filter_expr: Optional filter expression
            
        Returns:
            List of search results with content and metadata
        """
        if self.collection is None:
            self.collection = Collection(self.collection_name)
        
        # Load collection
        self.collection.load()
        
        # Search parameters
        search_params = {
            "metric_type": "COSINE",
            "params": {"nprobe": 10}
        }
        
        # Perform search
        results = self.collection.search(
            data=[query_embedding.tolist()],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            expr=filter_expr,
            output_fields=["content", "metadata", "source", "source_type"]
        )
        
        # Format results
        formatted_results = []
        for hits in results:
            for hit in hits:
                formatted_results.append({
                    'id': hit.id,
                    'distance': hit.distance,
                    'content': hit.entity.get('content'),
                    'metadata': json.loads(hit.entity.get('metadata', '{}')),
                    'source': hit.entity.get('source'),
                    'source_type': hit.entity.get('source_type')
                })
        
        return formatted_results
    
    def get_all_documents(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all documents from collection
        
        Args:
            limit: Maximum number of documents to return
            
        Returns:
            List of documents
        """
        if self.collection is None:
            self.collection = Collection(self.collection_name)
        
        self.collection.load()
        
        # Query all
        results = self.collection.query(
            expr="id >= 0",
            output_fields=["id", "content", "metadata", "source", "source_type"],
            limit=limit
        )
        
        formatted_results = []
        for result in results:
            formatted_results.append({
                'id': result.get('id'),
                'content': result.get('content'),
                'metadata': json.loads(result.get('metadata', '{}')),
                'source': result.get('source'),
                'source_type': result.get('source_type')
            })
        
        return formatted_results
    
    def delete_collection(self):
        """Delete the collection"""
        if utility.has_collection(self.collection_name):
            utility.drop_collection(self.collection_name)
            print(f"✓ Collection '{self.collection_name}' deleted")
