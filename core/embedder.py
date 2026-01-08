"""
BGE-M3 Embedder
Generates embeddings using BGE-M3 model
"""
from typing import List
import torch
from FlagEmbedding import BGEM3FlagModel
import numpy as np


class BGEEmbedder:
    """BGE-M3 embedding model wrapper"""
    
    def __init__(self, model_name: str = "BAAI/bge-m3", batch_size: int = 32):
        """
        Initialize embedder
        
        Args:
            model_name: Model name/path
            batch_size: Batch size for encoding
        """
        self.model_name = model_name
        self.batch_size = batch_size
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        print(f"Initializing BGE-M3 embedder on {self.device}...")
    
    def load_model(self):
        """Load the embedding model"""
        if self.model is None:
            try:
                self.model = BGEM3FlagModel(
                    self.model_name,
                    use_fp16=self.device == "cuda"
                )
                print(f"✓ BGE-M3 model loaded successfully")
            except Exception as e:
                print(f"✗ Error loading BGE-M3 model: {e}")
                raise
    
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for texts
        
        Args:
            texts: List of text strings
            
        Returns:
            Numpy array of embeddings
        """
        if self.model is None:
            self.load_model()
        
        try:
            # BGE-M3 returns dense embeddings
            embeddings = self.model.encode(
                texts,
                batch_size=self.batch_size,
                max_length=8192  # BGE-M3 supports up to 8192 tokens
            )['dense_vecs']
            
            return np.array(embeddings)
        
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            raise
    
    def embed_single(self, text: str) -> np.ndarray:
        """
        Generate embedding for single text
        
        Args:
            text: Text string
            
        Returns:
            Numpy array embedding
        """
        return self.embed_texts([text])[0]
    
    def get_embedding_dim(self) -> int:
        """Get embedding dimension"""
        return 1024  # BGE-M3 produces 1024-dimensional embeddings
