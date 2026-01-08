"""
System Test Script
Verifies all components are working correctly
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import torch
        print("✓ PyTorch installed")
        print(f"  CUDA available: {torch.cuda.is_available()}")
    except ImportError as e:
        print(f"✗ PyTorch import failed: {e}")
        return False
    
    try:
        from pymilvus import connections
        print("✓ Pymilvus installed")
    except ImportError as e:
        print(f"✗ Pymilvus import failed: {e}")
        return False
    
    try:
        from FlagEmbedding import BGEM3FlagModel
        print("✓ FlagEmbedding installed")
    except ImportError as e:
        print(f"✗ FlagEmbedding import failed: {e}")
        return False
    
    try:
        import pdfplumber
        print("✓ pdfplumber installed")
    except ImportError as e:
        print(f"✗ pdfplumber import failed: {e}")
        return False
    
    try:
        import pandas
        print("✓ pandas installed")
    except ImportError as e:
        print(f"✗ pandas import failed: {e}")
        return False
    
    try:
        from flask import Flask
        print("✓ Flask installed")
    except ImportError as e:
        print(f"✗ Flask import failed: {e}")
        return False
    
    try:
        from mcp.server import Server
        print("✓ MCP installed")
    except ImportError as e:
        print(f"✗ MCP import failed: {e}")
        return False
    
    return True


def test_milvus_connection():
    """Test Milvus connection"""
    print("\nTesting Milvus connection...")
    
    try:
        from pymilvus import connections, utility
        
        connections.connect(
            alias="default",
            host="localhost",
            port="19530"
        )
        
        print("✓ Connected to Milvus")
        
        # Test basic operations
        collections = utility.list_collections()
        print(f"  Existing collections: {collections}")
        
        connections.disconnect("default")
        return True
    
    except Exception as e:
        print(f"✗ Milvus connection failed: {e}")
        print("  Make sure Milvus is running:")
        print("  docker run -d --name milvus -p 19530:19530 milvusdb/milvus:latest")
        return False


def test_processors():
    """Test data processors"""
    print("\nTesting processors...")
    
    try:
        from server.processors import (
            PDFProcessor, ExcelProcessor, JSONProcessor,
            WebProcessor, TextProcessor, DocProcessor
        )
        
        processors = {
            'PDF': PDFProcessor(),
            'Excel': ExcelProcessor(),
            'JSON': JSONProcessor(),
            'Web': WebProcessor(),
            'Text': TextProcessor(),
            'Doc': DocProcessor()
        }
        
        for name, processor in processors.items():
            print(f"✓ {name} processor initialized")
        
        return True
    
    except Exception as e:
        print(f"✗ Processor initialization failed: {e}")
        return False


def test_core_components():
    """Test core components"""
    print("\nTesting core components...")
    
    try:
        from core import MarkdownConverter, SemanticChunker, BGEEmbedder, MilvusStore
        
        # Test markdown converter
        converter = MarkdownConverter()
        print("✓ MarkdownConverter initialized")
        
        # Test chunker
        chunker = SemanticChunker()
        print("✓ SemanticChunker initialized")
        
        # Test embedder (don't load model yet)
        embedder = BGEEmbedder()
        print("✓ BGEEmbedder initialized")
        
        # Test vector store
        store = MilvusStore()
        print("✓ MilvusStore initialized")
        
        return True
    
    except Exception as e:
        print(f"✗ Core component initialization failed: {e}")
        return False


def test_embedding_model():
    """Test embedding model (optional - takes time)"""
    print("\nTesting embedding model (this may take a few minutes on first run)...")
    
    try:
        from core import BGEEmbedder
        
        embedder = BGEEmbedder()
        print("Loading BGE-M3 model...")
        embedder.load_model()
        
        # Test embedding generation
        test_text = "This is a test sentence for embedding generation."
        embedding = embedder.embed_single(test_text)
        
        print(f"✓ Generated embedding with shape: {embedding.shape}")
        print(f"  Expected dimension: 1024, Got: {len(embedding)}")
        
        if len(embedding) == 1024:
            print("✓ Embedding dimension correct")
            return True
        else:
            print("✗ Embedding dimension incorrect")
            return False
    
    except Exception as e:
        print(f"✗ Embedding model test failed: {e}")
        return False


def test_directory_structure():
    """Test directory structure"""
    print("\nTesting directory structure...")
    
    required_dirs = [
        'server',
        'server/processors',
        'core',
        'frontend',
        'frontend/templates',
        'frontend/static',
        'frontend/static/css',
        'frontend/static/js',
        'data',
        'data/uploads',
        'data/processed'
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"✓ {dir_path}")
        else:
            print(f"✗ {dir_path} - creating...")
            path.mkdir(parents=True, exist_ok=True)
            all_exist = False
    
    return all_exist


def run_all_tests(skip_model=False):
    """Run all tests"""
    print("="*60)
    print("MCP Data Ingestion Server - System Test")
    print("="*60)
    
    results = []
    
    # Test imports
    results.append(("Imports", test_imports()))
    
    # Test directory structure
    results.append(("Directory Structure", test_directory_structure()))
    
    # Test processors
    results.append(("Processors", test_processors()))
    
    # Test core components
    results.append(("Core Components", test_core_components()))
    
    # Test Milvus connection
    results.append(("Milvus Connection", test_milvus_connection()))
    
    # Test embedding model (optional)
    if not skip_model:
        response = input("\nTest embedding model? This will download ~2GB on first run (y/n): ")
        if response.lower() == 'y':
            results.append(("Embedding Model", test_embedding_model()))
    
    # Print summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "PASSED" if result else "FAILED"
        symbol = "✓" if result else "✗"
        print(f"{symbol} {test_name}: {status}")
        
        if result:
            passed += 1
        else:
            failed += 1
    
    print("="*60)
    print(f"Total: {passed} passed, {failed} failed")
    print("="*60)
    
    if failed == 0:
        print("\n🎉 All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("1. Start Milvus: docker-compose up -d")
        print("2. Start web UI: python frontend/app.py")
        print("3. Open browser: http://localhost:5000")
    else:
        print("\n⚠️ Some tests failed. Please fix the issues above.")
    
    return failed == 0


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Test MCP Data Ingestion Server")
    parser.add_argument("--skip-model", action="store_true", help="Skip embedding model test")
    args = parser.parse_args()
    
    success = run_all_tests(skip_model=args.skip_model)
    sys.exit(0 if success else 1)
